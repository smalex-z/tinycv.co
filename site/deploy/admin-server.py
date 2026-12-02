#!/usr/bin/env python3
"""Tiny resume uploader. PUT /admin/resume with X-Password header and a raw PDF body.
Password check: scrypt hash in env TINYCV_PW_HASH ("salt_hex$hash_hex").
Generate one:  python3 admin-server.py hash 'your password'"""
import hashlib, hmac, os, sys, time, tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer

DEST = os.environ.get("TINYCV_RESUME", "/srv/tinycv-data/resume.pdf")
MAX = 5 * 1024 * 1024
P = dict(n=2**14, r=8, p=1)

def h(pw, salt): return hashlib.scrypt(pw.encode(), salt=salt, **P).hex()

if len(sys.argv) == 3 and sys.argv[1] == "hash":
    s = os.urandom(16); print(s.hex() + "$" + h(sys.argv[2], s)); sys.exit()

SALT, HASH = os.environ["TINYCV_PW_HASH"].split("$")
SALT = bytes.fromhex(SALT)

class H(BaseHTTPRequestHandler):
    def reply(self, code, msg=""):
        b = msg.encode(); self.send_response(code)
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_PUT(self):
        if self.path != "/admin/resume": return self.reply(404, "not found")
        if not hmac.compare_digest(h(self.headers.get("X-Password", ""), SALT), HASH):
            time.sleep(2); print("bad password from", self.headers.get("X-Forwarded-For", self.client_address[0]), flush=True)
            return self.reply(403, "wrong password")
        n = int(self.headers.get("Content-Length", 0))
        if not 0 < n <= MAX: return self.reply(413, "file must be under 5 MB")
        data = self.rfile.read(n)
        if not data.startswith(b"%PDF-"): return self.reply(400, "not a PDF")
        d = os.path.dirname(DEST)
        with tempfile.NamedTemporaryFile(dir=d, delete=False) as t: t.write(data)
        os.chmod(t.name, 0o644); os.replace(t.name, DEST)
        print("resume updated,", n, "bytes", flush=True); self.reply(200, "ok")
    def log_message(self, *a): pass

HTTPServer(("127.0.0.1", 8099), H).serve_forever()
