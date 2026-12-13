"""Exercise the actual HTTP handler without a listening socket."""
import io
import json
import tempfile
import unittest
from unittest.mock import patch

import app
from relay.store import Store


class Socket:
    def __init__(self, data):
        self.data = io.BytesIO(data)
        self.out = io.BytesIO()

    def makefile(self, *args, **kwargs):
        return self.data

    def sendall(self, data):
        self.out.write(data)


class Auth(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.keys = {"maya":"sample-private-key","alex":"different-private-key"}
        for change in [patch.object(app,"store",Store(temp.name),create=True),
                       patch.object(app,"KEYS",self.keys),patch.object(app,"SESSIONS",{}),
                       patch.object(app.Handler,"log_message"),patch.dict(app.os.environ,{"RELAY_MODEL_URL":""})]:
            change.start()
            self.addCleanup(change.stop)

    def call(self,body=None,cookie=""):
        raw = json.dumps(body).encode() if body else b""
        path = "POST /api" if body else "GET /api/state"
        sock = Socket((f"{path} HTTP/1.0\r\nContent-Type: application/json\r\nCookie: {cookie}\r\n"
                       f"Content-Length: {len(raw)}\r\n\r\n").encode()+raw)
        app.Handler(sock,("127.0.0.1",123),None)
        header,data = sock.out.getvalue().split(b"\r\n\r\n",1)
        self.code = int(header.split()[1])
        if b"Set-Cookie" in header:
            self.cookie=header.split(b"Set-Cookie: ")[1].split(b";")[0].decode()
        return json.loads(data)

    def test_auth_and_server_owned_role(self):
        self.assertNotIn("cases",self.call())
        self.call(dict(action="create",text="test"))
        self.assertEqual(self.code,403)
        self.call(dict(action="login",user="alex",key="incorrect"))
        self.assertEqual(self.code,403)
        self.call(dict(action="login",user="maya",key=self.keys["maya"]))
        self.call(dict(action="create",text=app.wf.SCENARIOS[3][1]),self.cookie)
        case=self.call(cookie=self.cookie)["cases"][0]
        self.call(dict(action="approve",user="alex",id=case["id"],rev=case["rev"]),self.cookie)
        self.assertEqual(self.code,403)
        self.call(dict(action="login",user="alex",key=self.keys["alex"]))
        self.call(dict(action="approve",id=case["id"],rev=case["rev"]),self.cookie)
        self.assertEqual(self.code,200)
        self.call(dict(action="approve",id=case["id"],rev=case["rev"]),self.cookie)
        self.assertEqual(self.code,409)
