# -*- coding: utf-8 -*-
"""错题本/学习进度 存储 + 课程设计判题服务（单文件，仅 Python 标准库）

接口：
    GET  /api/wb?uid=<ID>   -> {"data": {...}}     拉取
    PUT  /api/wb?uid=<ID>   body {"data": {...}}   保存（整包覆盖，后写胜出）
    GET  /api/ping          -> {"ok": true}
    POST /api/run           body {"pid":"2063","code":"..."}
                            -> {compile_err} 或 {outputs, expects, oks, params}
                            服务端自带官方数据集 data/ 与官方用例 cases/<pid>.json
    （兼容旧版 body {code, files, cases} -> {outputs}）

数据：SQLite wrongbook.db（脚本同目录）；判题：g++ -O1 -std=c++17 编译，逐用例运行。
"""
import argparse, json, os, re, resource, shutil, sqlite3, subprocess, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "wrongbook.db")
DATA_DIR = os.path.join(BASE, "data")
CASES_DIR = os.path.join(BASE, "cases")
_lock = threading.Lock()
JUDGE_PARALLEL = 2               # 2 核机器：同时跑 2 份提交
MAX_JUDGE_WAITING = 48           # 排队上限，超出直接 503，避免无限堆积
_judge_slots = threading.BoundedSemaphore(JUDGE_PARALLEL)
_wait_lock = threading.Lock()
_judge_waiting = 0
MAX_BODY = 4 * 1024 * 1024
MAX_OUT = 1600 * 1024            # 官方案例期望输出最大约 700KB
MAX_CODE = 200_000
_cases_cache = {}

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS kv (
        uid TEXT PRIMARY KEY, data TEXT NOT NULL, ts REAL NOT NULL)""")
    return conn

def norm(s):
    """与前端 normOut 一致：去 CR，去每行行尾空格/Tab，去整体行尾空白。"""
    s = s.replace("\r", "")
    lines = [re.sub(r"[ \t]+$", "", x) for x in s.split("\n")]
    return "\n".join(lines).strip(" \t\n")

def load_cases(pid):
    with _lock:
        if pid in _cases_cache:
            return _cases_cache[pid]
    with open(os.path.join(CASES_DIR, pid + ".json"), "r", encoding="utf-8") as f:
        obj = json.load(f)
    _cases_cache[pid] = obj
    return obj

def _child_limits():
    """限制被测程序：CPU 6s、单文件 8MB，避免拖垮主机。"""
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (6, 6))
        resource.setrlimit(resource.RLIMIT_FSIZE, (8 * 1024 * 1024, 8 * 1024 * 1024))
    except Exception:
        pass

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
    try:
        subprocess.run([exe], cwd=work, capture_output=True, timeout=5, preexec_fn=_child_limits)
    except subprocess.TimeoutExpired:
        return "[运行超时]", None
    rp = os.path.join(work, "result.txt")
    if not os.path.exists(rp):
        return "[无输出]", None
    with open(rp, "r", encoding="utf-8", errors="replace") as f:
        out = f.read(MAX_OUT)
    expect = case.get("expect") or ""
    ok = norm(out) == norm(expect)
    return out, ok

class H(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, PUT, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/api/ping":
            return self._json(200, {"ok": True, "ts": time.time()})
        if u.path == "/api/wb":
            uid = (parse_qs(u.query).get("uid") or [""])[0].strip()
            if not uid or len(uid) > 64:
                return self._json(400, {"error": "bad uid"})
            with _lock:
                conn = db()
                row = conn.execute("SELECT data FROM kv WHERE uid=?", (uid,)).fetchone()
                conn.close()
            return self._json(200, {"data": json.loads(row[0]) if row else {}})
        self._json(404, {"error": "not found"})

    def do_PUT(self):
        u = urlparse(self.path)
        if u.path != "/api/wb":
            return self._json(404, {"error": "not found"})
        uid = (parse_qs(u.query).get("uid") or [""])[0].strip()
        if not uid or len(uid) > 64:
            return self._json(400, {"error": "bad uid"})
        try:
            n = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(n).decode("utf-8"))
            data = body.get("data")
            if not isinstance(data, dict):
                raise ValueError
            if len(json.dumps(data)) > 512 * 1024:
                return self._json(413, {"error": "too large"})
        except Exception:
            return self._json(400, {"error": "bad body"})
        with _lock:
            conn = db()
            conn.execute("""INSERT INTO kv(uid,data,ts) VALUES(?,?,?)
                ON CONFLICT(uid) DO UPDATE SET data=excluded.data, ts=excluded.ts""",
                (uid, json.dumps(data, ensure_ascii=False), time.time()))
            conn.commit(); conn.close()
        self._json(200, {"ok": True})

    def do_POST(self):
        u = urlparse(self.path)
        if u.path != "/api/run":
            return self._json(404, {"error": "not found"})
        try:
            n = int(self.headers.get("Content-Length", 0))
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
        if re.fullmatch(r"\d{4,5}", pid) and os.path.exists(os.path.join(CASES_DIR, pid + ".json")) and not legacy:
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

    @staticmethod
    def _judge_guarded(fn):
        """全局最多 JUDGE_PARALLEL 份同时编译/运行；排队超限立刻拒绝。"""
        global _judge_waiting
        with _wait_lock:
            if _judge_waiting >= MAX_JUDGE_WAITING:
                return {"error": "当前判题人数过多，请稍后重试", "busy": True}
            _judge_waiting += 1
        try:
            if not _judge_slots.acquire(timeout=150):
                return {"error": "判题排队超时，请稍后重试", "busy": True}
            try:
                return fn()
            except Exception as e:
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
        try:
            cp = subprocess.run(
                ["g++", "-O1", "-std=c++17", "-w", "main.cpp", "-o", "prog"],
                cwd=work, capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired:
            return {"error": "编译超时"}
        if cp.returncode != 0:
            return {"compile_err": (cp.stderr or "compile failed")[-8000:]}
        return {"exe": os.path.join(work, "prog")}

    @staticmethod
    def _run_pid(pid, code):
        if not os.path.isdir(DATA_DIR):
            return {"error": "服务端题库数据未部署"}
        prob = load_cases(pid)
        cases = prob.get("cases") or []
        work = tempfile.mkdtemp(prefix="judge_")
        try:
            shutil.copytree(DATA_DIR, work, dirs_exist_ok=True)
            c = H._compile(work, code)
            if "compile_err" in c or "error" in c:
                return c
            base_stocks = open(os.path.join(DATA_DIR, "stocks.txt"), "rb").read()
            outputs, expects, oks = [], [], []
            for case in cases:
                out, ok = run_one(c["exe"], work, case, base_stocks, True)
                outputs.append(out)
                oks.append(bool(ok))
                expects.append("" if ok else (case.get("expect") or ""))
            return {"outputs": outputs, "expects": expects, "oks": oks,
                    "params": [x.get("param", "") for x in cases]}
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
    print(f"wrongbook server on {a.host}:{a.port}, db={DB_PATH}")
    ThreadingHTTPServer((a.host, a.port), H).serve_forever()
