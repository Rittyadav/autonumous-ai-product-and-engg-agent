"""Run with python3 app.py. The single workspace is shared by authenticated members."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
import json
import mimetypes
import os
from pathlib import Path
import secrets
import threading
import time
from urllib.parse import urlsplit

from relay.store import Store, Stale, wf

PUBLIC = Path(__file__).parent / "public"
KEYS = json.loads(os.getenv("RELAY_KEYS","{}"))
SESSIONS = {}
WRITE = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def send(self, code, obj, mime="application/json", cookie=None):
        raw = obj if isinstance(obj,bytes) else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime+"; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Length",str(len(raw)))
        if cookie:
            self.send_header("Set-Cookie",cookie)
        self.end_headers()
        self.wfile.write(raw)

    def identity(self):
        token = SimpleCookie(self.headers.get("Cookie","")).get("relay")
        person, expiry = SESSIONS.get(token.value if token else "",(None,0))
        return person if expiry > time.time() else None

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/state":
            user = self.identity()
            state = store.state(user) if user else {"people":wf.PEOPLE}
            return self.send(200,dict(state,demo=not KEYS, model=bool(os.getenv("RELAY_MODEL_URL"))))
        if path in ("/","/app.js","/style.css"):
            file = PUBLIC / (path[1:] or "index.html")
            return self.send(200,file.read_bytes(),mimetypes.guess_type(file)[0])
        self.send(404,{})

    def do_POST(self):
        if self.path != "/api" or self.headers.get("Content-Type") != "application/json":
            return self.send(400,{"error":"Use the JSON API."})
        try:
            length = int(self.headers.get("Content-Length","0"))
            if not 0 < length <= 32000:
                raise ValueError("Invalid request size.")
            body = json.loads(self.rfile.read(length))
            if not isinstance(body,dict):
                raise TypeError
            if body["action"] == "login":
                who = body["user"]
                if who not in wf.PEOPLE or (KEYS and (who not in KEYS or not secrets.compare_digest(KEYS[who],body.get("key","")))):
                    raise wf.Denied("Invalid credentials.")
                token = secrets.token_urlsafe(32)
                SESSIONS[token] = who,time.time()+43200
                secure = "; Secure" if os.getenv("RELAY_SECURE") else ""
                return self.send(200,{},cookie=f"relay={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age=43200{secure}")
            user = self.identity()
            if not user:
                raise wf.Denied("Sign in again.")
            with WRITE:
                c = store.run(user,body)
            self.send(200,{"id":c.get("id")})
        except wf.Denied as e:
            self.send(403,{"error":str(e)})
        except Stale as e:
            self.send(409,{"error":str(e)})
        except (TypeError,ValueError,KeyError,AttributeError) as e:
            self.send(400,{"error":str(e) or "Invalid request."})
        except Exception:
            import traceback
            traceback.print_exc()
            self.send(500,{"error":"Service error. Refresh and retry."})


def worker():
    while True:
        time.sleep(min(60,store.reminder))
        try:
            with WRITE:
                store.tick()
        except Exception:
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    host = os.getenv("HOST","127.0.0.1")
    if not KEYS and host not in ("localhost","127.0.0.1") and os.getenv("RELAY_DEMO")!="1":
        raise SystemExit("Configure RELAY_KEYS for shared access or explicitly set RELAY_DEMO=1 for isolated demos.")
    if KEYS and (not isinstance(KEYS,dict) or any(k not in wf.PEOPLE or not isinstance(v,str) or len(v)<12 for k,v in KEYS.items())):
        raise SystemExit("RELAY_KEYS must map known users to individual keys of at least 12 characters.")
    store = Store(os.getenv("RELAY_DATA","data"),max(1,int(os.getenv("RELAY_REMINDER","86400"))))
    if not KEYS and not os.getenv("RELAY_EMPTY"):
        store.seed()
    httpd = ThreadingHTTPServer((host,int(os.getenv("PORT","8080"))), Handler)
    threading.Thread(target=worker,daemon=True).start()
    print(f"Relay running at http://{host}:{httpd.server_port}",flush=True)
    httpd.serve_forever()
