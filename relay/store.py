"""SQLite snapshot store with compare-and-swap updates and in-app notifications."""
from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3
import subprocess
import time
from . import workflow as wf


class Stale(Exception):
    pass


def audience(c):
    status = c["status"]
    if status in ("Approval","Conflict"):
        return ["alex","nina"]
    if status in ("Needs input","Verify"):
        return [c["owner"]]
    if status in ("Review PR","In progress","Escalated","Blocked"):
        return ["sam"]
    return []


class Store:
    def __init__(self, folder, reminder=86400):
        self.dir = Path(folder)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.root = self.dir / "reviews"
        self.reminder = reminder
        with self.db() as db:
            db.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS cases(id INTEGER PRIMARY KEY, rev INTEGER, body TEXT);
            CREATE TABLE IF NOT EXISTS notices(id INTEGER PRIMARY KEY, person TEXT, request INTEGER,
            message TEXT, created REAL, seen INTEGER DEFAULT 0);
            """)

    @contextmanager
    def db(self):
        db = sqlite3.connect(self.dir / "relay.db", timeout=10)
        try:
            with db:
                yield db
        finally:
            db.close()

    def all(self):
        with self.db() as db:
            return [json.loads(row[0]) for row in db.execute("SELECT body FROM cases ORDER BY id DESC")]

    def persist(self, c, user, reminder=False):
        now = time.time()
        with self.db() as db:
            if "id" not in c:
                c["id"] = db.execute("INSERT INTO cases VALUES(NULL,0,'{}')").lastrowid
                c["rev"] = 0
                c["created"] = now
            c["rev"] += 1
            c.update(updated=now, due=now+self.reminder)
            row = db.execute("UPDATE cases SET rev=?,body=? WHERE id=? AND rev=?",
                             (c["rev"], json.dumps(c), c["id"], c["rev"]-1))
            if not row.rowcount:
                raise Stale("This request changed. Refresh and review the latest version.")
            recipients = set(audience(c)) | {c["owner"]}
            if c["status"] == "Conflict":
                recipients.add(c["conflict"]["by"])
            # Notify the owners of duplicate reports without copying their decisions.
            for body, in db.execute("SELECT body FROM cases WHERE json_extract(body,'$.linked')=?", (c["id"],)):
                recipients.add(json.loads(body)["owner"])
            title = ("Reminder · " if reminder else "") + c["status"] + " · " + c["title"]
            for who in recipients - {user}:
                db.execute("INSERT INTO notices(person,request,message,created) VALUES(?,?,?,?)",
                           (who,c["id"],title,now))
        return c

    def tick(self):
        for c in self.all():
            if c["due"] <= time.time() and audience(c):
                wf.event(c,"reminder",f"Follow-up sent to {', '.join(wf.PEOPLE[u][0] for u in audience(c))} · {c['status']}")
                try:
                    self.persist(c,"relay",True)
                except Stale:
                    pass

    def run(self, user, body):
        cmd = body["action"]
        if cmd == "read":
            with self.db() as db:
                db.execute("UPDATE notices SET seen=1 WHERE person=?", (user,))
            return {}
        others = self.all()
        text = body.get("text","")
        if not isinstance(text,str) or len(text)>4000:
            raise ValueError("Use up to 4,000 characters.")
        if cmd == "create":
            if not text.strip():
                raise ValueError("Describe the request first.")
            c = wf.create(text.strip(),user)
        else:
            c = next((o for o in others if o["id"]==body.get("id")),None)
            if not c or body.get("rev") != c["rev"]:
                raise Stale("The request changed. Review the latest version before continuing.")
            others.remove(c)
        start = time.monotonic()
        try:
            if cmd == "create":
                wf.respond(c,user,text.strip(),others,self.root,fresh=body.get("scenario") is True)
            else:
                wf.act(c,user,cmd,body,others,self.root)
        except (OSError,subprocess.SubprocessError) as error:
            wf.event(c,"tool",f"Tool unavailable · {type(error).__name__}")
            wf.say(c,"Escalated","The sandbox could not finish safely. Engineering can inspect tool availability and retry.")
        c["last_ms"] = round((time.monotonic()-start)*1000)
        return self.persist(c,user)

    def state(self,user):
        cases = self.all()
        for c in cases:
            c["actions"] = wf.actions(c,user)
            c["waiting"] = audience(c)
        with self.db() as db:
            notices = [dict(id=i, request=r, text=m, at=t, seen=s) for i,r,m,t,s in db.execute(
                "SELECT id,request,message,created,seen FROM notices WHERE person=? ORDER BY id DESC LIMIT 50",(user,))]
        return dict(cases=sorted(cases,key=lambda c:-c["updated"]), notices=notices, user=user,
                    people=wf.PEOPLE, docs=wf.reason.DOCS, scenarios=wf.SCENARIOS)

    def seed(self):
        if self.all():
            return
        examples = [
            ("alex","Grant access to the reporting workspace for supervisors"),
            ("nina","Improve search in the existing customer directory"),
            ("maya","WhatsApp messages are not reaching customers"),
            ("alex",wf.SCENARIOS[3][1]),
            ("maya",wf.SCENARIOS[1][1]),
            ("maya",wf.SCENARIOS[0][1])]
        for user,text in examples:
            c = self.run(user,dict(action="create",text=text))
            if user=="alex" and c["status"]=="Needs input":
                for answer in ["In the West branch when I sign in, I see an error.","Supervisors should have read access.","All supervisors are blocked."]:
                    if c["status"]=="Needs input":
                        c=self.run(user,dict(action="reply",id=c["id"],rev=c["rev"],text=answer))
                if c["status"]=="Escalated":
                    self.run("sam",dict(action="done",id=c["id"],rev=c["rev"],text="Restored the sample role mapping and checked access."))
