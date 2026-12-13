import io
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from relay.store import Store, Stale, wf
from relay import reason


class Workflow(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.env = patch.dict(os.environ, {"RELAY_MODEL_URL":""})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.db = Store(self.temp.name)

    def new(self, text, user="maya"):
        if isinstance(text,int):
            text = wf.SCENARIOS[text-1][1]
        self.c = self.db.run(user,dict(action="create",text=text))
        return self.c

    def do(self, action, user="maya", msg="", **kw):
        self.c = self.db.run(user,dict(action=action, id=self.c["id"],rev=self.c["rev"],text=msg,**kw))
        return self.c

    def reply(self, msg, user="maya"):
        return self.do("reply",user,msg)

    def status(self, status):
        self.assertEqual(status,self.c["status"], self.c["events"][-1])

    def test_settlement_review_and_reopen(self):
        self.new(1)
        self.status("Needs input")
        self.assertEqual(self.c["evidence"]["expected"],10000)
        self.reply("Mumbai, July 12. Settled shows 13,000, ledger says 10,000.")
        self.status("Review PR")
        self.assertTrue(self.c["patch"]["passed"])
        self.assertIn("state = 'settled'",self.c["patch"]["diff"])
        with self.assertRaises(wf.Denied):
            self.do("merge")
        self.do("merge","sam")
        self.status("Verify")
        with self.assertRaises(wf.Denied):
            self.do("confirm","sam")
        self.do("confirm")
        self.status("Closed")
        self.db = Store(self.temp.name)
        self.do("reopen",msg="Still wrong after refresh")
        self.status("Escalated")

    def test_unknown_branch_cannot_patch(self):
        self.new(1)
        self.reply("No, Pune shows 5000 vs 4000")
        self.status("Escalated")
        self.assertIsNone(self.c["patch"])

    def test_product_clarification(self):
        self.new(2)
        self.assertFalse(self.c["versions"])
        self.reply("Support agents spend 5 minutes writing notes after each call.")
        self.assertEqual(self.c["asked"],"outcome")
        self.reply("Reduce wrap time from 5 to 2 minutes.")
        self.assertEqual(self.c["asked"],"scope")
        self.reply("Pilot editable summaries with CRM review.")
        self.status("Approval")
        self.assertEqual(self.c["facts"]["users"],"Support agents")
        with self.assertRaises(wf.Denied):
            self.do("approve")
        self.do("approve","alex")
        self.assertEqual(self.c["tickets"][1]["state"],"Waiting")
        self.do("block","sam","Waiting for CRM")
        self.status("Blocked")
        self.do("unblock","sam","Access granted")
        self.do("done","sam","Deployed to pilot")
        self.assertEqual(self.c["tickets"][1]["state"],"Open")
        self.do("done","sam","Pilot measured 2 minutes")
        self.status("Verify")
        self.do("confirm")
        self.status("Closed")
        self.new(2)
        self.assertTrue(self.c["related"][0]["prd"])
        self.status("Needs input")

    def test_policy_or_configuration(self):
        for campaign,why in [("Retail","workspace policy"),("Pilot","configuration"),("Support","allow")]:
            self.new(wf.SCENARIOS[2][1]+" "+campaign)
            self.assertIn(why,self.c["reason"])
            self.assertEqual(self.c["kind"],"Bug" if campaign=="Support" else "Operations")
            self.assertFalse(self.c["patch"])

    def test_initial_label_revisited(self):
        self.new(3)
        self.assertEqual(self.c["kind"],"Bug")
        self.assertEqual(len(self.c["evidence"]["candidates"]),3)
        self.reply("Retail")
        self.status("Verify")
        self.assertEqual(self.c["kind"],"Operations")
        self.assertTrue(any("Bug → Operations" in e["text"] for e in self.c["events"]))

    def test_conflict_and_approved_amendment(self):
        self.new(4,"alex")
        self.status("Approval")
        scope=self.c["facts"]["scope"]
        self.reply("Send weekly reports only to supervisors.","nina")
        self.status("Conflict")
        self.assertEqual(self.c["facts"]["scope"],scope)
        with self.assertRaises(wf.Denied):
            self.do("approve","alex")
        self.do("accept","alex","Review group approved limited access")
        self.assertEqual(len(self.c["versions"]),2)
        self.assertEqual(self.c["versions"][0]["facts"]["scope"],scope)
        self.do("approve","nina")
        self.do("amend","alex","Send monthly instead")
        self.status("Conflict")
        self.do("keep","nina","Weekly agreed")
        self.status("In progress")
        self.do("amend","alex","Send quarterly")
        self.do("accept","nina","Policy changed")
        self.status("Approval")
        self.assertFalse(self.c["tickets"])
        self.assertTrue(self.c["versions"][1]["superseded_tickets"])

    def test_failing_regression(self):
        self.new(5)
        self.status("Escalated")
        self.assertIn("10000 != 9400",self.c["patch"]["tests"])
        self.assertNotIn("merge",wf.actions(self.c,"sam"))
        with self.assertRaises(wf.Denied):
            self.do("merge","sam")
        self.do("retry","sam")
        self.assertTrue(any(e.get("attempt") for e in self.c["events"]))

    def test_duplicate_and_separate(self):
        self.new(1)
        self.new(1)
        self.status("Linked")
        self.do("separate")
        self.status("Needs input")

    def test_feedback_and_stale_revision(self):
        q="We need automatic vacation reminders"
        old=self.new(q)
        self.do("correct","alex","Existing setting",kind="Operations")
        with self.assertRaises(Stale):
            self.db.run("maya",dict(action="reply",id=old["id"],rev=old["rev"],text="oops"))
        self.assertEqual(reason.classify(q,[(q,self.c["correction"])])[0],"Operations")

    def test_reminder_persistence(self):
        self.db.reminder=0
        self.new(2)
        self.db.tick()
        self.assertIn("Reminder",Store(self.temp.name).state("maya")["notices"][0]["text"])

    def test_model_invalid_and_unsupported_quotes(self):
        os.environ["RELAY_MODEL_URL"]="https://example.invalid"
        with patch("urllib.request.urlopen",return_value=io.BytesIO(b"invalid")):
            self.new(2)
        self.assertIn("fallback",self.c["events"][1]["text"])
        answer={"kind":"Feature","facts":{"outcome":"made up 25%","scope":"arbitrary"},"question":"Your password?"}
        raw={"choices":[{"message":{"content":json.dumps(answer)}}]}
        with patch("urllib.request.urlopen",return_value=io.BytesIO(json.dumps(raw).encode())):
            self.reply("Sales agents waste time typing notes.")
        self.assertNotIn("outcome",self.c["facts"])
        self.assertNotIn("password",self.c["events"][-1]["text"])

    def test_tool_failure_recovery(self):
        with patch("relay.sandbox.attempt",side_effect=OSError):
            self.new(5)
        self.status("Escalated")
        self.assertIsNone(self.c["patch"])
        self.do("retry","sam")
        self.assertIn("FAIL",self.c["patch"]["tests"])

    def test_stale_document_ignored(self):
        self.assertNotIn("22:00",str(reason.retrieve("dialer campaign")))

    def test_unclear_and_regression(self):
        self.new("Hmm")
        self.assertEqual("Unclear",self.c["kind"])
        self.reply("We need CSV uploads")
        self.assertEqual("Feature",self.c["kind"])
        self.reply("Actually this used to work before Monday")
        self.assertEqual("Bug",self.c["kind"])

    def test_delivery_symptom_not_asked_twice(self):
        self.new("WhatsApp messages are not reaching customers.")
        self.assertEqual(self.c["asked"],"context")
        self.assertIn("receipt",self.c["events"][-1]["text"])

    def test_bad_model_label_can_be_overridden(self):
        raw={"choices":[{"message":{"content":json.dumps({"kind":"Feature","facts":{}})}}]}
        os.environ["RELAY_MODEL_URL"]="https://example.invalid"
        with patch("urllib.request.urlopen",return_value=io.BytesIO(json.dumps(raw).encode())):
            self.new(1)
        self.assertEqual(self.c["kind"],"Feature")
        os.environ["RELAY_MODEL_URL"]=""
        self.do("correct","alex","Dashboard regression",kind="Bug")
        self.assertIn("records",self.c["evidence"])
        self.assertEqual(len([e for e in self.c["events"] if e["type"]=="message"]),1)

    def test_model_question_and_grounding(self):
        advice={"kind":"Feature","facts":{"users":"agents","problem":"fake"},
                "question":"What metric should the pilot move?", "missing":"outcome"}
        raw={"choices":[{"message":{"content":json.dumps(advice)}}],"usage":{"total_tokens":156}}
        os.environ["RELAY_MODEL_URL"]="https://example.invalid"
        with patch("urllib.request.urlopen",return_value=io.BytesIO(json.dumps(raw).encode())):
            self.new("Give agents an offline option")
        self.assertEqual(self.c["events"][-1]["text"],advice["question"])
        self.assertEqual(self.c["events"][1]["tokens"],156)
        self.assertNotIn("problem",self.c["facts"])
