# Five live exercises

[Watch the walkthrough](Relay-demo.mp4). The 84-second silent MP4 uses captioned frames captured from the running Chrome UI. Every request, test, decision and role change was performed through the web app. The video uses the offline engine.

Start with `python3 app.py` and open [Relay](http://127.0.0.1:8080). In the left sidebar choose **Demo lab**. Select accounts through the avatar at the top right. Each lab button creates a fresh case. Free-text intake uses the same decision code and also checks for open duplicates.

## 1 · Investigate the dashboard

As Maya, start **Dashboard discrepancy**. Relay inspects the sample before deciding which follow-up to ask. Compare the application log and ledger in **Evidence**. Reply “Mumbai, July 12. Settled shows 13,000, ledger says 10,000.”

Open **Pull request** and inspect the one-line change and checks. Switch to Sam, merge in the sandbox, then switch to Maya. Confirm the result or reopen it with evidence. To test a non-match, start a fresh run and report a different branch and amounts.

## 2 · Define an outcome

As Maya, start **Agent productivity**. The agent has no justification for a particular AI feature. Provide the following facts in one or more messages.

- “Support agents spend 5 minutes writing notes after each call.”
- “Reduce wrap time from 5 to 2 minutes.”
- “Pilot editable summaries in the CRM. Templates miss call-specific details.”

Open the **PRD**, including suggested alternatives, dependencies, proposed tests and open questions. Switch to Alex and approve it. Inspect the two **Tickets**. Sam can block and resume work, then complete implementation and validation in order. Each step requires evidence. Maya verifies or reopens the result.

## 3 · Revise an initial label

As Maya, start **Calling window**. Inspect the three sample API responses. Reply “Retail at 7 PM IST.” The case changes from Bug to Operations. The timeline retains the prior classification. Repeat with Pilot for a configuration restriction, then Support for an allowed call that needs more evidence. These rules are fictional.

## 4 · Protect agreed requirements

As Alex, start **Conflicting requirements**. Read v1. Switch to Nina and reply “Send weekly reports only to supervisors.” Inspect the side-by-side decision in **Overview**. Record why the original or revision should prevail. Compare both drafts in **PRD**. After approval, a stakeholder can also propose a new scope. This suspends delivery pending resolution.

## 5 · Fail safely

As Maya, start **Failed patch**. The net total should be ₹9,400 after a ₹600 refund. The filter alone produces ₹10,000. Inspect the failed assertion, diff and escalation. Switch to Sam. Merge is unavailable. A retry creates a new isolated attempt, and the previous attempt is retained in **Timeline**. Record a blocker or leave the case open for engineering.

## Additional probes

- Repeat an open request verbatim from Home and follow the original case link. Separate it to investigate independently.
- On an unapproved case, switch to Alex and choose **Correct classification**. Supply a reason. The timeline preserves the old route and the correction.
- Use `RELAY_REMINDER=20 python3 app.py` on a stopped instance to demonstrate reminders. Check **Inbox** as the pending reviewer after the interval and refresh.
- Run `python3 -m unittest tests.test_workflow.Workflow.test_bad_model_label_can_be_overridden -v` to inject an incorrect model proposal and verify human recovery.

## Regenerate the video

The optional recording utility needs Node, Chrome, Playwright Core and FFmpeg. Use a separate disposable workspace to keep the test requests out of your own database. Run the server in one terminal.

```sh
PORT=8431 RELAY_DATA="$(mktemp -d)" python3 app.py
```

From another terminal in the repository root on macOS, run

```sh
tools_dir="$(mktemp -d)"
npm install --prefix "$tools_dir" playwright-core @ffmpeg-installer/ffmpeg
NODE_PATH="$tools_dir/node_modules" node scripts/demo.cjs
```

Set `CHROME` if the Chrome executable is outside its default macOS path. The script checks each critical state, captures desktop and phone views, and writes `docs/Relay-demo.mp4`. It also prints the temporary frame directory. Stop the disposable server after capture.
