# -*- coding: utf-8 -*-
"""错题本/学习进度 存储 + 账号鉴权 + 课程设计判题服务（单文件，仅 Python 标准库）

接口：
    POST /api/auth/register  {name, password} -> {ok, token, name, uid}
    POST /api/auth/login     {name, password} -> {ok, token, name, uid}
    POST /api/auth/logout    (Bearer)
    GET  /api/auth/me        (Bearer) -> {ok, name, uid}
    GET  /api/wb             (Bearer) -> {"data": {...}}   拉取（账号数据）
    PUT  /api/wb             (Bearer) body {"data": {v:3,data,ts}} -> {ok, v, data, ts}
                             按 section/key 时间戳 LWW 合并（null 值为删除墓碑）
    GET  /api/wb?uid=<旧同步ID>   兼容旧同步ID（只读通道，u:/c: 前缀被拒绝）
    PUT  /api/wb?uid=<旧同步ID>   兼容旧同步ID
    GET/PUT /api/cloud       (Bearer) 主站六科进度整包（LWW by updated）
    GET  /api/ping           -> {"ok": true}
    POST /api/run            body {"pid":"2063","code":"..."}
                            -> {compile_err} 或 {outputs, expects, oks, params}

判题：g++ -O1 -std=c++17 编译，逐用例运行；编译与运行子进程降权到 nobody，
      并限制 CPU / 地址空间 / 文件大小 / 进程数；答卷程序读不到 cases 与用户库。
数据：SQLite wrongbook.db（users / sessions / kv）。
"""
import argparse, hashlib, json, os, re, resource, secrets, shutil, signal, sqlite3, subprocess, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "wrongbook.db")
DATA_DIR = os.path.join(BASE, "data")
CASES_DIR = os.path.join(BASE, "cases")

JUDGE_PARALLEL = 4               # 2 核机器：同时跑 4 份提交（编译/运行子进程均受限）
MAX_JUDGE_WAITING = 96           # 排队上限，超出直接 503
JUDGE_WAIT_TIMEOUT = 120         # 排队最长等待秒数
MAX_BODY = 4 * 1024 * 1024
MAX_OUT = 1600 * 1024            # 官方案例期望输出最大约 700KB
MAX_CODE = 200_000
MAX_WB = 512 * 1024
MAX_CLOUD = 1024 * 1024
SESSION_TTL = 30 * 86400

SECS = ("wrong", "done", "codes", "cw", "hw")

_judge_slots = threading.BoundedSemaphore(JUDGE_PARALLEL)
_wait_lock = threading.Lock()
_judge_waiting = 0
_db_lock = threading.Lock()
_cases_cache = {}
_cases_lock = threading.Lock()
_rl_lock = threading.Lock()
_rl = {}


def _nobody_ids():
    try:
        import pwd
        p = pwd.getpwnam("nobody")
        return p.pw_uid, p.pw_gid
    except Exception:
        return None, None

NOBODY_UID, NOBODY_GID = _nobody_ids()
DROP_IDS = None
if NOBODY_UID is not None and hasattr(os, "geteuid") and os.geteuid() == 0:
    DROP_IDS = (NOBODY_UID, NOBODY_GID)   # 仅 root 主进程可以降权；非 root 时保持原用户


# ---------------- 数据库 ----------------
def db():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    with _db_lock:
        conn = db()
        conn.execute("""CREATE TABLE IF NOT EXISTS kv (
            uid TEXT PRIMARY KEY, data TEXT NOT NULL, ts REAL NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE COLLATE NOCASE,
            pw TEXT NOT NULL,
            created REAL NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS sessions (
            th TEXT PRIMARY KEY, uid INTEGER NOT NULL, created REAL NOT NULL, exp REAL NOT NULL)""")
        conn.commit()
        conn.close()


def kv_get(conn, uid):
    row = conn.execute("SELECT data FROM kv WHERE uid=?", (uid,)).fetchone()
    if not row:
        return None
    try:
        return json.loads(row[0])
    except Exception:
        return None


def kv_put(conn, uid, obj):
    conn.execute("""INSERT INTO kv(uid,data,ts) VALUES(?,?,?)
        ON CONFLICT(uid) DO UPDATE SET data=excluded.data, ts=excluded.ts""",
        (uid, json.dumps(obj, ensure_ascii=False, separators=(",", ":")), time.time()))


# ---------------- 密码 / 会话 ----------------
def hash_pw(pw, it=120000):
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, it)
    return "pbkdf2$%d$%s$%s" % (it, salt.hex(), dk.hex())


def check_pw(pw, stored):
    try:
        _, it, salt, dk = stored.split("$")
        got = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), bytes.fromhex(salt), int(it)).hex()
        return secrets.compare_digest(got, dk)
    except Exception:
        return False


def tok_hash(tok):
    return hashlib.sha256(tok.encode("utf-8")).hexdigest()


def make_session(conn, uid):
    tok = secrets.token_urlsafe(32)
    now = time.time()
    conn.execute("INSERT INTO sessions(th,uid,created,exp) VALUES(?,?,?,?)",
                 (tok_hash(tok), uid, now, now + SESSION_TTL))
    conn.execute("DELETE FROM sessions WHERE exp<?", (now,))
    return tok


def rate_ok(bucket, limit, window):
    now = time.time()
    with _rl_lock:
        arr = _rl.get(bucket)
        if arr is None:
            arr = _rl[bucket] = []
        arr[:] = [t for t in arr if now - t < window]
        if len(arr) >= limit:
            return False
        arr.append(now)
        if len(_rl) > 4000:
            for k in list(_rl)[:1000]:
                _rl.pop(k, None)
        return True


def rate_clear(bucket):
    with _rl_lock:
        _rl.pop(bucket, None)


# ---------------- 同步数据规范化与 LWW 合并 ----------------
def normalize_wb(obj):
    """把 v1/v2/v3 数据统一成 (data, ts)。未知/旧数据 ts 为 0。"""
    data = {s: {} for s in SECS}
    ts = {s: {} for s in SECS}
    if not isinstance(obj, dict):
        return data, ts
    if obj.get("v") == 3:
        d = obj.get("data") if isinstance(obj.get("data"), dict) else {}
        t = obj.get("ts") if isinstance(obj.get("ts"), dict) else {}
        for s in SECS:
            if isinstance(d.get(s), dict):
                data[s] = {str(k): v for k, v in d[s].items()}
            if isinstance(t.get(s), dict):
                for k, v in t[s].items():
                    try:
                        ts[s][str(k)] = float(v or 0)
                    except Exception:
                        pass
    elif isinstance(obj.get("wrong"), dict) or obj.get("v") == 2:
        for s in SECS:
            if isinstance(obj.get(s), dict):
                data[s] = dict(obj[s])
    else:
        # v1: 纯错题表 id -> {w, s}
        data["wrong"] = {str(k): v for k, v in obj.items() if k != "v"}
    return data, ts


def merge_sync(cur, new):
    od, ot = normalize_wb(cur)
    nd, nt = normalize_wb(new)
    for s in SECS:
        keys = set(nd[s]) | set(nt[s])
        for k in keys:
            nts = nt[s].get(k) or 0
            ots = ot[s].get(k) or 0
            if nts > ots:
                od[s][k] = nd[s].get(k) if k in nd[s] else None
                ot[s][k] = nts
            elif nts == 0 and ots == 0 and k in nd[s] and k not in od[s]:
                # 旧版客户端（无时间戳）只补空缺，不覆盖任何已有记录
                od[s][k] = nd[s].get(k)
    return {"v": 3, "data": od, "ts": ot}


# ---------------- 判题子进程 ----------------
def _set_limits(cpu, as_mb, fsize_mb):
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
    except Exception:
        pass
    try:
        resource.setrlimit(resource.RLIMIT_AS, (as_mb * 1024 * 1024,) * 2)
    except Exception:
        pass
    try:
        resource.setrlimit(resource.RLIMIT_FSIZE, (fsize_mb * 1024 * 1024,) * 2)
    except Exception:
        pass
    try:
        resource.setrlimit(resource.RLIMIT_NPROC, (64, 64))
    except Exception:
        pass
    try:
        resource.setrlimit(resource.RLIMIT_NOFILE, (128, 128))
    except Exception:
        pass
    try:
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    except Exception:
        pass


def _child_env(work):
    return {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": work, "TMPDIR": work,
            "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}


def _spawn(argv, work, timeout, cpu, as_mb, fsize_mb, capture_err=True):
    """以低权限用户启动编译/运行子进程，超时杀整个进程组。返回 (rc, stderr_bytes)。"""
    kw = dict(cwd=work, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
              stderr=subprocess.PIPE if capture_err else subprocess.DEVNULL,
              env=_child_env(work), preexec_fn=lambda: _set_limits(cpu, as_mb, fsize_mb))
    if hasattr(os, "geteuid"):
        kw["process_group"] = 0
    if DROP_IDS is not None:
        kw["user"] = DROP_IDS[0]
        kw["group"] = DROP_IDS[1]
        kw["extra_groups"] = []
    p = subprocess.Popen(argv, **kw)
    try:
        _, err = p.communicate(timeout=timeout)
        return p.returncode, (err or b"")
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
        try:
            p.communicate(timeout=2)
        except Exception:
            pass
        return None, b""


def _own_work(work):
    """work 目录及内容交给 nobody（可写 work、可读数据），主进程仍为 root 可操作。"""
    if DROP_IDS is None:
        return
    uid, gid = DROP_IDS
    try:
        os.chown(work, uid, gid)
        os.chmod(work, 0o700)
    except Exception:
        return
    for root, dirs, files in os.walk(work):
        for d in dirs:
            p = os.path.join(root, d)
            try:
                os.chown(p, uid, gid)
            except Exception:
                pass
        for f in files:
            p = os.path.join(root, f)
            try:
                os.chown(p, uid, gid)
            except Exception:
                pass


def load_cases(pid):
    with _cases_lock:
        if pid in _cases_cache:
            return _cases_cache[pid]
    with open(os.path.join(CASES_DIR, pid + ".json"), "r", encoding="utf-8") as f:
        obj = json.load(f)
    with _cases_lock:
        _cases_cache[pid] = obj
    return obj


def norm(s):
    """与前端 normOut 一致：去 CR，去每行行尾空格/Tab，去整体行尾空白。"""
    s = s.replace("\r", "")
    lines = [re.sub(r"[ \t]+$", "", x) for x in s.split("\n")]
    return "\n".join(lines).strip(" \t\n")


def run_one(exe, work, case, base_stocks, has_data):
    if has_data:
        with open(os.path.join(work, "stocks.txt"), "wb") as f:
            f.write(base_stocks)
    for junk in ("result.txt", "new_stocks.txt"):
        p = os.path.join(work, junk)
        if os.path.exists(p):
            os.remove(p)
    with open(os.path.join(work, "input.txt"), "w", encoding="utf-8", newline="") as f:
        f.write(case.get("input") or "")
    rc, _ = _spawn([exe], work, 5, 6, 512, 64, capture_err=False)
    if rc is None:
        return "[运行超时]", None
    rp = os.path.join(work, "result.txt")
    if not os.path.exists(rp):
        return "[无输出]", None
    try:
        with open(rp, "r", encoding="utf-8", errors="replace") as f:
            out = f.read(MAX_OUT)
    except Exception:
        return "[无输出]", None
    expect = case.get("expect") or ""
    ok = norm(out) == norm(expect)
    return out, ok


def run_acm(exe, work, case):
    """ACM 模式（公开题库）：stdin 喂入输入，捕获 stdout 与期望输出比较。"""
    data = (case.get("input") or "").encode("utf-8")
    kw = dict(cwd=work, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
              env=_child_env(work), preexec_fn=lambda: _set_limits(6, 512, 8))
    if hasattr(os, "geteuid"):
        kw["process_group"] = 0
    if DROP_IDS is not None:
        kw["user"] = DROP_IDS[0]
        kw["group"] = DROP_IDS[1]
        kw["extra_groups"] = []
    p = subprocess.Popen([exe], **kw)
    try:
        out, _ = p.communicate(input=data, timeout=5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
        try:
            p.communicate(timeout=2)
        except Exception:
            pass
        return "[运行超时]", False
    s = (out or b"")[:MAX_OUT * 2].decode("utf-8", "replace")
    ok = norm(s) == norm(case.get("expect") or "")
    return s, ok


def _clip(s, n=600):
    s = s or ""
    return s if len(s) <= n else s[:n] + "\n…（已截断）"


def _acm_param(case):
    """ACM 用例的预览：输入首行（截到 40 字）。"""
    first = (case.get("input") or "").split("\n", 1)[0].strip()
    return (first[:40] + ("…" if len(first) > 40 else "")) or "(空)"


class H(BaseHTTPRequestHandler):

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, PUT, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self, limit=MAX_BODY):
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except Exception:
            raise ValueError("bad length")
        if n <= 0 or n > limit:
            raise ValueError("too large")
        try:
            body = json.loads(self.rfile.read(n).decode("utf-8"))
        except Exception:
            raise ValueError("bad json")
        if not isinstance(body, dict):
            raise ValueError("bad body")
        return body

    def _ip(self):
        x = (self.headers.get("X-Real-IP") or "").strip()
        return x or self.client_address[0]

    def _bearer(self):
        h = (self.headers.get("Authorization") or "").strip()
        if h[:7].lower() == "bearer ":
            return h[7:].strip()
        return ""

    def _user(self, conn):
        tok = self._bearer()
        if not tok or len(tok) > 200:
            return None
        row = conn.execute(
            "SELECT u.id, u.name FROM sessions s JOIN users u ON u.id=s.uid WHERE s.th=? AND s.exp>?",
            (tok_hash(tok), time.time())).fetchone()
        if not row:
            return None
        return int(row[0]), row[1]

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    # ---------------- GET ----------------
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/api/ping":
            return self._json(200, {"ok": True, "ts": time.time()})
        if u.path == "/api/auth/me":
            with _db_lock:
                conn = db()
                try:
                    me = self._user(conn)
                finally:
                    conn.close()
            if not me:
                return self._json(401, {"error": "未登录或登录已过期"})
            return self._json(200, {"ok": True, "name": me[1], "uid": "u:%d" % me[0]})
        if u.path == "/api/wb":
            tok = self._bearer()
            if tok:
                return self._get_wb_user()
            q = parse_qs(u.query)
            if "uid" not in q:
                return self._json(401, {"error": "未登录或登录已过期"})
            uid = (q.get("uid") or [""])[0].strip()
            if not uid or len(uid) > 64 or uid.startswith("u:") or uid.startswith("c:"):
                return self._json(400, {"error": "bad uid"})
            with _db_lock:
                conn = db()
                try:
                    obj = kv_get(conn, uid)
                finally:
                    conn.close()
            return self._json(200, {"data": obj if obj is not None else {}})
        if u.path == "/api/cloud":
            return self._cloud_get()
        self._json(404, {"error": "not found"})

    def _get_wb_user(self):
        with _db_lock:
            conn = db()
            try:
                me = self._user(conn)
                if not me:
                    return self._json(401, {"error": "未登录或登录已过期"})
                obj = kv_get(conn, "u:%d" % me[0])
            finally:
                conn.close()
        return self._json(200, {"data": obj if obj is not None else {}})

    def _cloud_get(self):
        with _db_lock:
            conn = db()
            try:
                me = self._user(conn)
                if not me:
                    return self._json(401, {"error": "未登录或登录已过期"})
                obj = kv_get(conn, "c:%d" % me[0]) or {}
            finally:
                conn.close()
        return self._json(200, {"data": obj.get("data"), "updated": obj.get("updated") or 0})

    # ---------------- PUT ----------------
    def do_PUT(self):
        u = urlparse(self.path)
        if u.path == "/api/wb":
            if self._bearer():
                return self._put_wb_user()
            return self._put_wb_legacy()
        if u.path == "/api/cloud":
            return self._cloud_put()
        self._json(404, {"error": "not found"})

    def _put_wb_user(self):
        try:
            body = self._read_json(MAX_WB)
        except ValueError as e:
            return self._json(413 if str(e) == "too large" else 400, {"error": str(e)})
        raw = body.get("data")
        if not isinstance(raw, dict):
            return self._json(400, {"error": "bad data"})
        if len(json.dumps(raw, ensure_ascii=False)) > MAX_WB:
            return self._json(413, {"error": "数据过大"})
        with _db_lock:
            conn = db()
            try:
                me = self._user(conn)
                if not me:
                    return self._json(401, {"error": "未登录或登录已过期"})
                key = "u:%d" % me[0]
                merged = merge_sync(kv_get(conn, key), raw)
                encoded = json.dumps(merged, ensure_ascii=False, separators=(",", ":"))
                if len(encoded.encode("utf-8")) > MAX_WB:
                    return self._json(413, {"error": "数据过大"})
                kv_put(conn, key, merged)
                conn.commit()
            finally:
                conn.close()
        if raw.get("v") == 3:
            return self._json(200, {"ok": True, "v": 3, "data": merged["data"], "ts": merged["ts"]})
        return self._json(200, {"ok": True})

    def _put_wb_legacy(self):
        u = urlparse(self.path)
        uid = (parse_qs(u.query).get("uid") or [""])[0].strip()
        if not uid or len(uid) > 64 or uid.startswith("u:") or uid.startswith("c:"):
            return self._json(400, {"error": "bad uid"})
        try:
            body = self._read_json(MAX_WB)
        except ValueError as e:
            return self._json(413 if str(e) == "too large" else 400, {"error": str(e)})
        raw = body.get("data")
        if not isinstance(raw, dict):
            return self._json(400, {"error": "bad data"})
        if len(json.dumps(raw, ensure_ascii=False)) > MAX_WB:
            return self._json(413, {"error": "数据过大"})
        with _db_lock:
            conn = db()
            try:
                merged = merge_sync(kv_get(conn, uid), raw)
                kv_put(conn, uid, merged)
                conn.commit()
            finally:
                conn.close()
        return self._json(200, {"ok": True})

    def _cloud_put(self):
        try:
            body = self._read_json(MAX_CLOUD)
        except ValueError as e:
            return self._json(413 if str(e) == "too large" else 400, {"error": str(e)})
        data = body.get("data")
        try:
            updated = float(body.get("updated") or 0)
        except Exception:
            updated = 0.0
        if not isinstance(data, dict):
            return self._json(400, {"error": "bad data"})
        if len(json.dumps(data, ensure_ascii=False)) > MAX_CLOUD:
            return self._json(413, {"error": "数据过大"})
        with _db_lock:
            conn = db()
            try:
                me = self._user(conn)
                if not me:
                    return self._json(401, {"error": "未登录或登录已过期"})
                key = "c:%d" % me[0]
                cur = kv_get(conn, key) or {}
                cu = float(cur.get("updated") or 0)
                if updated >= cu:
                    kv_put(conn, key, {"data": data, "updated": updated})
                    conn.commit()
                    return self._json(200, {"ok": True, "stored": True, "updated": updated})
                return self._json(200, {"ok": True, "stored": False, "data": cur.get("data"), "updated": cu})
            finally:
                conn.close()

    # ---------------- POST ----------------
    def do_POST(self):
        u = urlparse(self.path)
        if u.path == "/api/auth/register":
            return self._register()
        if u.path == "/api/auth/login":
            return self._login()
        if u.path == "/api/auth/logout":
            return self._logout()
        if u.path != "/api/run":
            return self._json(404, {"error": "not found"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > MAX_BODY:
                return self._json(413, {"error": "too large"})
            body = json.loads(self.rfile.read(n).decode("utf-8"))
        except Exception:
            return self._json(400, {"error": "bad body"})
        if shutil.which("g++") is None:
            return self._json(501, {"error": "g++ not installed on server"})
        code = body.get("code", "")
        if not isinstance(code, str) or not code or len(code) > MAX_CODE:
            return self._json(400, {"error": "bad code"})
        pid = str(body.get("pid") or "")
        legacy = "files" in body or "cases" in body
        if re.fullmatch(r"(?:w\d{1,5}|\d{4,5})", pid) and os.path.exists(os.path.join(CASES_DIR, pid + ".json")) and not legacy:
            out = self._judge_guarded(lambda: self._run_pid(pid, code))
            if out.get("busy"):
                return self._json(503, out)
            if "error" in out:
                return self._json(400, out)
            return self._json(200, out)
        # 兼容旧版 {code, files, cases}
        files, cases = body.get("files", {}), body.get("cases", [])
        if not isinstance(cases, list) or not cases or len(cases) > 10:
            return self._json(400, {"error": "bad body"})
        out = self._judge_guarded(lambda: self._run_legacy(code, files, cases))
        if out.get("busy"):
            return self._json(503, out)
        if "error" in out:
            return self._json(400, out)
        return self._json(200, out)

    def _register(self):
        try:
            body = self._read_json(64 * 1024)
        except ValueError as e:
            return self._json(400, {"error": str(e)})
        ip = self._ip()
        if not rate_ok("reg:" + ip, 20, 3600):
            return self._json(429, {"error": "注册过于频繁，请稍后再试"})
        name = str(body.get("name") or "").strip()
        pw = str(body.get("password") or "")
        if not re.fullmatch(r"[A-Za-z0-9_\u4e00-\u9fff]{2,20}", name):
            return self._json(400, {"error": "用户名需为 2-20 位字母/数字/下划线/中文"})
        if len(pw) < 6 or len(pw) > 72:
            return self._json(400, {"error": "密码需为 6-72 位"})
        with _db_lock:
            conn = db()
            try:
                try:
                    cur = conn.execute("INSERT INTO users(name,pw,created) VALUES(?,?,?)",
                                       (name, hash_pw(pw), time.time()))
                except sqlite3.IntegrityError:
                    return self._json(409, {"error": "用户名已被注册"})
                uid = int(cur.lastrowid)
                row = conn.execute("SELECT name FROM users WHERE id=?", (uid,)).fetchone()
                tok = make_session(conn, uid)
                conn.commit()
            finally:
                conn.close()
        return self._json(200, {"ok": True, "token": tok, "name": row[0], "uid": "u:%d" % uid})

    def _login(self):
        try:
            body = self._read_json(64 * 1024)
        except ValueError as e:
            return self._json(400, {"error": str(e)})
        ip = self._ip()
        name = str(body.get("name") or "").strip()
        pw = str(body.get("password") or "")
        if not name or not pw or len(name) > 64 or len(pw) > 72:
            return self._json(400, {"error": "请输入用户名和密码"})
        if not rate_ok("login:" + ip, 60, 600):
            return self._json(429, {"error": "尝试过于频繁，请稍后再试"})
        fail_bucket = "loginfail:" + ip + ":" + name.lower()
        with _db_lock:
            conn = db()
            try:
                row = conn.execute("SELECT id,name,pw FROM users WHERE name=?", (name,)).fetchone()
                ok = bool(row) and check_pw(pw, row[2])
                if ok:
                    uid = int(row[0])
                    rname = row[1]
                    tok = make_session(conn, uid)
                    conn.commit()
            finally:
                conn.close()
        if not ok:
            if not rate_ok(fail_bucket, 10, 600):
                return self._json(429, {"error": "密码错误次数过多，请 10 分钟后再试"})
            return self._json(401, {"error": "用户名或密码错误"})
        rate_clear(fail_bucket)
        return self._json(200, {"ok": True, "token": tok, "name": rname, "uid": "u:%d" % uid})

    def _logout(self):
        tok = self._bearer()
        if tok:
            with _db_lock:
                conn = db()
                try:
                    conn.execute("DELETE FROM sessions WHERE th=?", (tok_hash(tok),))
                    conn.commit()
                finally:
                    conn.close()
        return self._json(200, {"ok": True})

    # ---------------- 判题 ----------------
    @staticmethod
    def _judge_guarded(fn):
        """全局最多 JUDGE_PARALLEL 份同时编译/运行；排队超限立刻拒绝。"""
        global _judge_waiting
        with _wait_lock:
            if _judge_waiting >= MAX_JUDGE_WAITING:
                return {"error": "当前判题人数过多，请稍后重试", "busy": True}
            _judge_waiting += 1
        try:
            if not _judge_slots.acquire(timeout=JUDGE_WAIT_TIMEOUT):
                return {"error": "判题排队超时，请稍后重试", "busy": True}
            try:
                return fn()
            except Exception:
                return {"error": "判题服务内部错误"}
            finally:
                _judge_slots.release()
        finally:
            with _wait_lock:
                _judge_waiting -= 1

    @staticmethod
    def _compile(work, code):
        src = os.path.join(work, "main.cpp")
        with open(src, "w", encoding="utf-8", newline="") as f:
            f.write(code)
        os.chmod(src, 0o644)
        rc, err = _spawn(["g++", "-O1", "-std=c++17", "-w", "main.cpp", "-o", "prog"],
                         work, 30, 20, 1536, 64)
        if rc is None:
            return {"error": "编译超时"}
        if rc != 0:
            return {"compile_err": (err.decode("utf-8", "replace") or "compile failed")[-8000:]}
        return {"exe": os.path.join(work, "prog")}

    @staticmethod
    def _run_pid(pid, code):
        if not os.path.isdir(DATA_DIR):
            return {"error": "服务端题库数据未部署"}
        prob = load_cases(pid)
        acm = prob.get("mode") == "acm"
        cases = prob.get("cases") or []
        work = tempfile.mkdtemp(prefix="judge_")
        try:
            if acm:
                _own_work(work)
            else:
                shutil.copytree(DATA_DIR, work, dirs_exist_ok=True)
                _own_work(work)
            c = H._compile(work, code)
            if "compile_err" in c or "error" in c:
                return c
            base_stocks = b"" if acm else open(os.path.join(DATA_DIR, "stocks.txt"), "rb").read()
            outputs, expects, oks, params = [], [], [], []
            timed_out = False
            for case in cases:
                if timed_out:
                    # 同一程序前面用例已死循环超时，后续不再重复等超时
                    outputs.append("[运行超时]")
                    oks.append(False)
                    expects.append(_clip(case.get("expect") or "") if acm else (case.get("expect") or ""))
                    params.append(_acm_param(case) if acm else case.get("param", ""))
                    continue
                if acm:
                    out, ok = run_acm(c["exe"], work, case)
                else:
                    out, ok = run_one(c["exe"], work, case, base_stocks, True)
                if out == "[运行超时]":
                    timed_out = True
                outputs.append(_clip(out) if acm else out)
                oks.append(bool(ok))
                expects.append("" if ok else (_clip(case.get("expect") or "") if acm else (case.get("expect") or "")))
                params.append(_acm_param(case) if acm else case.get("param", ""))
            return {"outputs": outputs, "expects": expects, "oks": oks, "params": params}
        finally:
            shutil.rmtree(work, ignore_errors=True)

    @staticmethod
    def _run_legacy(code, files, cases):
        work = tempfile.mkdtemp(prefix="judge_")
        try:
            for name, content in (files or {}).items():
                if ".." in name or name.startswith("/"):
                    return {"error": "bad file name"}
                p = os.path.join(work, name)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8", newline="") as f:
                    f.write(content)
            _own_work(work)
            c = H._compile(work, code)
            if "compile_err" in c or "error" in c:
                return c
            outputs = []
            for case in cases:
                out, _ = run_one(c["exe"], work, {"input": case if isinstance(case, str) else ""}, b"", False)
                outputs.append(out)
            return {"outputs": outputs}
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="0.0.0.0")
    a = ap.parse_args()
    init_db()
    print(f"wrongbook server on {a.host}:{a.port}, db={DB_PATH}, drop={DROP_IDS}, parallel={JUDGE_PARALLEL}")
    ThreadingHTTPServer((a.host, a.port), H).serve_forever()
