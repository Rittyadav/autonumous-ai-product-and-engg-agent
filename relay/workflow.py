"""Case decisions. Only this layer can authorize transitions and sandbox tools."""
import re
import time
from . import reason, sandbox

PEOPLE = {"maya": ("Maya Patel", "Requester"), "alex": ("Alex Chen", "Stakeholder"),
          "nina": ("Nina Shah", "Stakeholder"), "sam": ("Sam Taylor", "Engineer")}
PRODUCT = ("Feature", "Enhancement")
SCENARIOS = [
    ("Dashboard discrepancy", "The collection dashboard is showing incorrect numbers."),
    ("Agent productivity", "We need AI to improve agent productivity."),
    ("Calling window", "The system is not allowing agents to call customers after 7 PM. Please fix this."),
    ("Conflicting requirements", "Add scheduled exports to existing reports for supervisors. Supervisors spend two hours preparing files. Cut preparation to 15 minutes. Send daily CSV reports to all managers."),
    ("Failed patch", "Mumbai collection dashboard shows 13000 on July 12. Expected net after refunds is 9400 per the ledger. All agents are affected.")
]


def event(c, kind, text, actor="relay", **extra):
    c["events"].append(dict(type=kind, text=text, actor=actor, at=time.time(), **extra))


def create(text, user):
    return dict(title=text.split(". ")[0][:110].rstrip("."), owner=user, status="Needs input",
                kind="Unclear", reason="", facts={}, knowledge=[], events=[], versions=[], tickets=[],
                conflict=None, asked=None, related=[], reminders=[], blocker="", patch=None, evidence=None)


def say(c, status, message):
    c["status"] = status
    event(c, "reply", message)


def label(c, kind, why):
    if c["kind"] != kind or not c["reason"]:
        event(c, "decision", f"{c['kind']} → {kind}. {why}")
    c.update(kind=kind, reason=why)


def ask(c, key, custom=None, proposal=None):
    question = custom or reason.FIELDS[key]
    if not custom and proposal and proposal.get("missing") == key and proposal.get("question"):
        question = proposal["question"]
    if any(e["text"] == question for e in c["events"]):
        question = f"I still need a concrete example for {key}. {question}"
    c["asked"] = key
    say(c, "Needs input", question)


def investigate(c, root):
    evidence = c.get("evidence")
    if not evidence or "route" not in evidence or evidence["expected"] == evidence["actual"]:
        return say(c, "Escalated", "I couldn’t reproduce this with the available connectors. Engineering has the conversation and evidence. Reproduce in the affected environment and compare the request trace with the expected behavior.")
    event(c, "tool", "Source inspection found pending payments in the total. Testing a settled-only filter in an isolated Git branch.")
    patch = c["patch"] = sandbox.attempt(root, evidence)
    event(c, "tool", patch["tests"])
    if not patch["passed"]:
        patch["state"] = "Rejected"
        return say(c, "Escalated", "The settled-only fix failed verification. The net route also ignores refunds. I stopped the merge and retained the diff and failing assertion. Engineering should reconcile refund rules with the ledger and rerun the net contract.")
    patch["state"] = "Open"
    say(c, "Review PR", f"Reproduced {evidence['actual']:,} against {evidence['expected']:,}. Pending payments inflated the total. The sandbox tests passed. I opened a local pull request for engineering review.")


def bug(c, full, root, proposal):
    f = c["facts"]
    if re.search(r"\b(call\w*|dial\w*)\b", full) and re.search(r"\b(\d{1,2})(?::\d\d)?\s*(pm|am|ist|:00)\b", full):
        match = re.search(r"\b(\d{1,2})(?::\d\d)?\s*(pm|am|ist|:00)\b", full)
        hour = int(match[1])
        if match[2] in ("am", "pm"):
            hour = hour % 12 + 12 * (match[2] == "pm")
        campaigns = re.findall(r"\b(retail|pilot|support)\b", full)
        if not campaigns or hour >= 24:
            c["evidence"] = {"candidates": [sandbox.calls(k, min(hour, 23)) for k in sandbox.service.POLICY]}
            event(c, "tool", "Compared campaign settings and active contact windows with the sample call API.")
            return ask(c, "campaign", "Which campaign and local time apply? In the sample workspace, Retail closes at 7 PM IST by policy, Pilot at 6 PM by configuration and Support at 9 PM. A blocked call alone doesn’t establish a bug.")
        e = c["evidence"] = sandbox.calls(campaigns[-1], hour)
        event(c, "tool", e["logs"][0])
        if not e["allowed"]:
            source = "workspace policy" if hour >= e["policy_end"] else "campaign configuration"
            label(c, "Operations", f"The sample API denied the call under {source}.")
            return say(c, "Verify", f"The {e['campaign'].title()} campaign is restricted by {source}. Policy closes at {e['policy_end']}:00 IST and configuration at {e['config_end']}:00. No change was made. Does this explain the report?")
        label(c, "Bug", "Policy and settings both allow this call. The sample API did not reproduce the reported denial.")
        if "trace" not in f:
            return ask(c, "trace", "The sample API permits this call. Can you share a redacted call ID or error for engineering to trace?")
        return investigate(c, root)
    if re.search(r"\b(collections?|ledger|settlement)\b", full) and re.search(r"dashboard|number|total|payment|refund|ledger|amount|settled", full):
        net = bool(re.search(r"\b(net|refunds?)\b", full))
        e = c["evidence"] = sandbox.collect(net)
        event(c, "tool", f"Replayed GET {e['route']} for Mumbai, 12 July. API {e['actual']:,} vs ledger {e['expected']:,}.")
        normalized = full.replace(",", "")
        if not (str(e["expected"]) in normalized and str(e["actual"]) in normalized and "mumbai" in full):
            if c.get("previous") == "comparison" and re.search(r"\b(no|different|another|other)\b|\d{4,}", normalized.split("\n")[-1]):
                c["evidence"]["mismatch"] = True
                return say(c, "Escalated", "The supplied example differs from the sandbox data. I preserved both records for engineering to investigate against the correct branch and date.")
            return ask(c, "comparison", f"I found a discrepancy in the Mumbai sample on 12 July 2026. The API shows ₹{e['actual']:,} and the ledger gives ₹{e['expected']:,}. Which branch, date and two amounts did you see? Was this settled or net after refunds?")
        if not re.search(r"july 12|12 july|07-12|12/07|jul 12|12 jul", full):
            return ask(c, "date", "Can you confirm the date? The connected sample covers 12 July 2026 only.")
        return investigate(c, root)
    if c["kind"] == "Operations" and "context" not in f:
        return ask(c, "context", "Which workspace, role and setting are involved? What access was expected?")
    for key in ("actual", "context", "expected", "impact"):
        if key not in f:
            return ask(c, key, proposal=proposal)
    investigate(c, root)


def draft(c, user):
    f = c["facts"]
    scope, users, outcome = f["scope"], f["users"], f["outcome"]
    docs = [d["body"] for d in c["knowledge"]]
    sections = {
        "Problem": f["problem"], "Affected users": users, "Proposed scope": scope,
        "Success metric": outcome + " Compare the pilot group with its pre-launch baseline over equal periods.",
        "Existing capabilities and dependencies": " ".join(docs) or "No verified documentation found. Confirm integration ownership and data access before rollout.",
        "Alternatives": f"Compare the proposed change with simplifying the current process for {users} and a no-build training pilot.",
        "Acceptance criteria": [
            f"Given an authorized member of {users}, the primary flow supports this requirement → {scope}",
            "A user without permission cannot access the change. Verify both roles in integration tests.",
            "A failed dependency displays a retry option and preserves prior work. Retrying must avoid duplicate results.",
            f"Record usage and measure the agreed outcome → {outcome}"],
        "Edge cases and open questions": "Test empty input, concurrent edits and service timeouts. Confirm pilot size, rollout owner and measurement window at review."
    }
    c["versions"].append({"at": time.time(), "by": user, "sections": sections, "facts": dict(f)})
    c["asked"] = None
    say(c, "Approval", f"PRD v{len(c['versions'])} is ready for stakeholder review. I’ve listed assumptions to verify, alternatives and acceptance criteria. Engineering work awaits approval.")


def product(c, user, proposal):
    f = c["facts"]
    if "problem" not in f:
        audience = f.get("users", "the affected team")
        if audience.lower() == "agent":
            audience = "agents"
        return ask(c, "problem", f"What’s taking up time for {audience} today? Describe one task and its impact before we choose a solution.")
    for key in ("users", "outcome", "scope"):
        if key not in f:
            if key == "scope":
                alternative = c["knowledge"][0]["body"] if c["knowledge"] else "A process change may be enough."
                return ask(c, key, f"{alternative} What should the first version do, and why would it work better?")
            return ask(c, key, proposal=proposal)
    draft(c, user)


def respond(c, user, message, others, root, forced=None, fresh=False):
    start = time.monotonic()
    initial = not c["events"]
    event(c, "message", message, user)
    full = "\n".join(e["text"] for e in c["events"] if e["type"] == "message").lower()
    c["knowledge"] = reason.retrieve(full)
    previous = c["asked"]
    c.update(previous=previous, asked=None)
    if initial:
        matches = sorted([(reason.similarity(message, o["events"][0]["text"]), o["id"], o)
                          for o in others if o["kind"] != "Duplicate"], reverse=True)
        c["related"] = [{"id": i, "title": o["title"], "status": o["status"],
                         "lesson": o.get("resolution") or o["reason"],
                         "prd": len(o["versions"])} for score, i, o in matches[:4] if score >= .42]
        if not fresh and matches and matches[0][0] >= .96 and len(reason.terms(message)) >= 3:
            _, i, original = matches[0]
            if original["status"] != "Closed":
                label(c, "Duplicate", f"An open request has the same terms as R-{i}.")
                c["linked"] = i
                return say(c, "Linked", f"Tracking progress from R-{i}. If the impact or cause differs, separate this request.")
    advice, engine, tokens = reason.consult(c, message)
    event(c, "model", engine, tokens=tokens, ms=round((time.monotonic()-start)*1000))
    corrections = [(o["events"][0]["text"], o["correction"]) for o in others if o.get("correction")]
    kind, why = reason.classify(full if initial or c["kind"] == "Unclear" else message, corrections)
    if advice and advice["kind"] != "Unclear" and "reviewer" not in why:
        kind, why = advice["kind"], "The language model inferred intent from the conversation and retrieved context."
    if forced:
        kind, why = forced, "A reviewer explicitly corrected the routing decision."
    elif not initial and c["kind"] != "Unclear":
        if not re.search(r"actually|used to work|new feature|not a bug|previously worked|instead we need", message, re.I):
            kind, why = c["kind"], c["reason"]
        elif re.search("used to work|previously worked", message, re.I):
            kind, why = "Bug", "The requester confirmed a regression."
        elif re.search("not a bug|new feature", message, re.I):
            kind, why = "Feature", "The requester clarified this is a new capability."
    label(c, kind, why)
    if kind == "Unclear":
        return ask(c, "intent", "What are you trying to do, and is something failing or are you asking for a change?")
    product_case = kind in PRODUCT
    f = c["facts"]
    extracted = {**reason.extract(message, product_case), **advice.get("facts", {})}
    if previous in (*reason.FIELDS, "trace") and previous not in extracted and not forced:
        if not extracted and message.strip().lower() not in ("yes","no","ok","unknown","i don't know","not sure"):
            extracted[previous] = message
    if product_case:
        if "outcome" in extracted and not re.search(r"\d", extracted["outcome"]):
            extracted.pop("outcome")
        if "scope" in f and (advice.get("contradiction") or reason.conflict(f["scope"], message)
                            or (c["versions"] and not extracted)):
            extracted.setdefault("scope", message)
        changes = {k:v for k,v in extracted.items() if k in f and f[k].lower() != v.lower()
                   and k in ("scope", "outcome", "problem", "users")}
        if changes and (c["versions"] or "scope" in changes or "outcome" in changes):
            c["conflict"] = {"before": dict(f), "proposed": {**f, **extracted}, "by": user,
                             "fields": list(changes), "previous": c["status"]}
            return say(c, "Conflict", "This changes a recorded requirement. I kept both proposals and paused approval. A stakeholder must choose a version and record why.")
        for k,v in extracted.items():
            f.setdefault(k,v)
        return product(c, user, advice)
    f.update(extracted)
    bug(c, full, root, advice)


def actions(c, user):
    role, status = PEOPLE[user][1], c["status"]
    result = []
    if status == "Linked":
        return ["separate"]
    if status == "Closed":
        return ["reopen"] if user == c["owner"] else []
    if status in ("Needs input", "Approval", "Escalated"):
        result.append("reply")
    if status == "Conflict" and role == "Stakeholder":
        result += ["keep", "accept"]
    if status == "Approval" and role == "Stakeholder":
        result += ["approve","revise"]
    if status == "Review PR" and role == "Engineer":
        result += ["merge","reject"]
    if status in ("Escalated","In progress") and role == "Engineer":
        result += ["block", "done"]
        if status == "Escalated" and c["kind"] == "Bug":
            result.append("retry")
    if status == "Blocked" and role == "Engineer":
        result += ["unblock"]
    if status == "Verify" and user == c["owner"]:
        result += ["confirm","reopen"]
    if status in ("Needs input","Escalated","Approval") and role in ("Engineer","Stakeholder"):
        result += ["correct"]
    return result


class Denied(Exception):
    pass


def act(c, user, cmd, body, others, root):
    if cmd not in actions(c, user):
        raise Denied("Your role or the current case state does not allow that action.")
    msg = body.get("text","").strip()
    if cmd in ("reply","reopen","reject","block","unblock","done","revise","keep","accept","correct") and not msg:
        raise ValueError("Add a reason or evidence first.")
    if cmd == "reply":
        return respond(c,user,msg,others,root)
    event(c, "action", f"{cmd.capitalize()} · {msg}".rstrip(" ·"), user)
    if cmd in ("keep","accept"):
        choice = c["conflict"]
        c["facts"] = choice["proposed" if cmd == "accept" else "before"]
        c["conflict"] = None
        return product(c,user,{})
    if cmd == "correct":
        kind = body.get("kind")
        if kind not in reason.KINDS:
            raise ValueError("Select a valid classification.")
        c.update(correction=kind, facts={}, patch=None, evidence=None, asked=None)
        return respond(c,user,c["events"][0]["text"],others,root,forced=kind)
    if cmd == "separate":
        c.pop("linked")
        c.update(kind="Unclear",reason="")
        return respond(c,user,c["events"][0]["text"],others,root)
    if cmd == "approve":
        v = c["versions"][-1]
        v.update(approved=user, approved_at=time.time())
        scope = v["facts"]["scope"]
        c["tickets"] = [
            {"title":"Implement the pilot", "body":scope+" Verify permissions and failure handling.", "state":"Open"},
            {"title":"Validate and measure", "body":v["facts"]["outcome"]+" Run the PRD acceptance checks.", "depends":1, "state":"Waiting"}]
        return say(c,"In progress","Stakeholder approval recorded. Engineering owns implementation, followed by dependent validation.")
    if cmd == "revise":
        return say(c,"Needs input","Changes requested. Please update the requirement in response to the review.")
    if cmd == "merge":
        value = sandbox.merge(root,c["patch"],c["evidence"])
        c["patch"]["state"] = "Merged"
        return say(c,"Verify",f"Merged in the isolated sandbox. Replay returned ₹{value:,}, matching the ledger. Please verify against the original report.")
    if cmd == "reject":
        c["patch"]["state"] = "Rejected"
        return say(c,"Escalated","Review declined. Engineering owns the next investigation.")
    if cmd == "retry":
        return bug(c, "\n".join(e["text"].lower() for e in c["events"] if e["type"]=="message"),root,{})
    if cmd == "block":
        c.update(blocker=msg, resume=c["status"])
        return say(c,"Blocked",f"Delivery paused. {msg}")
    if cmd == "unblock":
        c.update(blocker="")
        return say(c,c["resume"],"Dependency cleared. Work resumed.")
    if cmd == "done":
        pending = [t for t in c["tickets"] if t["state"] != "Done"]
        if pending:
            pending[0].update(state="Done", evidence=msg)
            if len(pending)>1:
                pending[1].update(state="Open")
                return say(c,"In progress","Implementation recorded. Engineering can now run the acceptance checks.")
        return say(c,"Verify","Delivery evidence recorded. Does this resolve the original request? Confirm the outcome or reopen with details.")
    if cmd == "confirm":
        c["resolution"] = next(e["text"] for e in reversed(c["events"]) if e["type"] == "reply")
        return say(c,"Closed","The requester confirmed the outcome. This case is available to future investigations.")
    if cmd == "reopen":
        c.pop("resolution",None)
        if c["tickets"]:
            c["tickets"][-1]["state"] = "Open"
        return say(c,"Escalated","The reported outcome did not hold. Engineering should recheck the original criteria against the new evidence.")
