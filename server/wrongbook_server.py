# -*- coding: utf-8 -*-
"""错题本/学习进度 存储服务（单文件，仅 Python 标准库）

用法：
    python3 wrongbook_server.py --port 8000            # 前台运行
    nohup python3 wrongbook_server.py --port 8000 &    # 后台运行
    # 生产建议用 systemd 或 Caddy 反代 + 自动 HTTPS

接口：
    GET  /api/wb?uid=<ID>   -> {"data": {...}}     拉取
    PUT  /api/wb?uid=<ID>   body {"data": {...}}   保存（整包覆盖，后写胜出）
    GET  /api/ping          -> {"ok": true}
    POST /api/run           判题：{code, files, cases} -> {outputs, compile_err}
                            需要服务器装有 g++（CentOS: yum install gcc-c++）

数据：SQLite 单文件 wrongbook.db（脚本同目录），按 uid 一行。
CORS：全放开（GitHub Pages 域名可直连）。
"""
import argparse, json, os, shutil, sqlite3, subprocess, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wrongbook.db")
_lock = threading.Lock()
_judge_lock = threading.Lock()   # 编译/运行串行，防拖垮小服务器
MAX_BODY = 2 * 1024 * 1024
MAX_OUT = 64 * 1024

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS kv (
        uid TEXT PRIMARY KEY, data TEXT NOT NULL, ts REAL NOT NULL)""")
    return conn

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
            code, files, cases = body.get("code", ""), body.get("files", {}), body.get("cases", [])
            if not code or len(code) > 200_000 or not isinstance(cases, list) or not cases or len(cases) > 10:
                return self._json(400, {"error": "bad body"})
        except Exception:
            return self._json(400, {"error": "bad body"})
        if shutil.which("g++") is None:
            return self._json(501, {"error": "g++ not installed on server"})
        with _judge_lock:
            out = self._run(code, files, cases)
        if "error" in out:
            return self._json(400, out)
        self._json(200, out)

    @staticmethod
    def _run(code, files, cases):
        work = tempfile.mkdtemp(prefix="judge_")
        try:
            src = os.path.join(work, "main.cpp")
            with open(src, "w", encoding="utf-8", newline="") as f:
                f.write(code)
            for name, content in (files or {}).items():
                if ".." in name or name.startswith("/"):
                    return {"error": "bad file name"}
                p = os.path.join(work, name)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8", newline="") as f:
                    f.write(content)
            try:
                cp = subprocess.run(
                    ["g++", "-O1", "-std=c++17", "-w", "main.cpp", "-o", "prog"],
                    cwd=work, capture_output=True, text=True, timeout=30)
            except subprocess.TimeoutExpired:
                return {"error": "编译超时"}
            if cp.returncode != 0:
                return {"compile_err": (cp.stderr or "compile failed")[-8000:]}
            exe = os.path.join(work, "prog")
            outputs = []
            for case in cases:
                with open(os.path.join(work, "input.txt"), "w", encoding="utf-8", newline="") as f:
                    f.write(case if isinstance(case, str) else "")
                try:
                    subprocess.run([exe], cwd=work, capture_output=True,
                                   timeout=5)  # AC/学生代码写 result.txt，stdout 忽略
                except subprocess.TimeoutExpired:
                    outputs.append("[运行超时]")
                    continue
                rp = os.path.join(work, "result.txt")
                if os.path.exists(rp):
                    with open(rp, "r", encoding="utf-8", errors="replace") as f:
                        outputs.append(f.read()[:MAX_OUT])
                    os.remove(rp)
                else:
                    outputs.append("[无输出]")
            return {"outputs": outputs}
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def log_message(self, fmt, *args):
        pass  # 静默；需要日志可 print

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="0.0.0.0")
    a = ap.parse_args()
    print(f"wrongbook server on {a.host}:{a.port}, db={DB_PATH}")
    ThreadingHTTPServer((a.host, a.port), H).serve_forever()
