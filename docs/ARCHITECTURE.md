# Architecture and operation

Relay is one Python process with a browser client, a local SQLite file and disposable sample Git repositories. Every account belongs to one shared workspace.

```mermaid
flowchart TD
  UI[Browser] --> API[HTTP session and JSON commands]
  API --> Store[Revision check and case store]
  Store --> Policy[Role and state checks]
  Policy --> Reason[Intent and information gaps]
  Reason --> Local[Classifier and document index]
  Reason -. optional .-> Model[Chat completion adapter]
  Reason --> Planner{Evidence and intent}
  Planner --> Ask[Contextual question]
  Planner --> Product[PRD revisions and conflicts]
  Planner --> Tools[Sample API, ledger, logs and source]
  Tools --> Patch[Isolated Git branch and contract tests]
  Patch --> Review[Engineer review or escalation]
  Product --> Approval[Stakeholder review and ordered tickets]
  Review --> Verify[Requester verification]
  Approval --> Verify
  Verify --> Reopen[Close or reopen]
  Store --> DB[(SQLite cases and notices)]
  Worker[Reminder worker] --> Store
```

## Trace a request

1. `public/app.js` reads the workspace through `GET /api/state`. A JSON login command establishes an opaque 12-hour HttpOnly session. The server resolves the account on every subsequent command. In private mode, a key is required per account. Sessions expire on restart.
2. `app.py` limits body size and serializes writes. `relay/store.py` retrieves the case by ID and checks the caller’s revision. The server independently computes permitted commands in `workflow.actions`. The buttons use the same list. A forged action gets HTTP 403 and a stale update gets 409.
3. `workflow.respond` appends the message, retrieves active references and compares new reports with previous cases. Set cosine similarity over normalized words links an open match at 0.96 with at least three terms. Related cases at 0.42 or above appear as context. Closed cases contribute prior outcomes. Stakeholder and engineer corrections influence similar cases at 0.88. These are tunable heuristics.
4. `reason.classify` computes smoothed multinomial naive Bayes scores using the small corpus in the source. Explicit failure, configuration and capability cues refine the label. A missing signal can produce Unclear. An optional model sees recent context and may propose a label, quoted facts, a contradiction and a question. Bad JSON, unknown labels and transport errors fall back locally. Fact values must occur verbatim in the latest input. This checks provenance only. A fact can still be assigned to the wrong field.
5. The workflow uses available evidence to pick actions. Latency increases the priority of expected behavior, outages favor impact, a quantitative problem raises the priority of outcomes, and existing capabilities make the user group important. The model can prioritize an unanswered field. Repeated uncertainty leads to an alternate question and then a human handoff. The model cannot emit executable commands.
6. SQLite stores each case as a revisioned JSON document with facts, past events, evidence, tickets, versions and due time. The case revision and recipient notices commit together. The background worker scans at most once a minute by default and immediately resumes overdue cases on a subsequent tick after restart. Delivery is in-app. Duplicate owners are also notified of changes to the original.

## Investigation boundary

The sample service in `sample/service.py` exposes three Python routes. `/collections` includes a pending payment. `/net` also drops the refund adjustment. `/calls` applies the earlier of a fictional policy and a campaign setting. No real-world calling restriction is asserted.

The data connector replays a route and collects its logs, reads records from SQLite, computes an independent expectation and inspects relevant source lines. Numeric and date matching is heuristic. Only use synthetic examples. Mismatches, unavailable tools and unrecognized services require engineering review.

Each attempt copies two application-owned files into a fresh directory under `RELAY_DATA/reviews`. A Git commit snapshots the sample. The known repair changes one filter on a branch. A Python subprocess runs the route-specific contracts with a timeout. Tests for the net case additionally assert refund handling. The intentionally failing assertion is part of the demo. An unsuccessful attempt retains its diff, test log and updated diagnosis. Retrying creates a new branch directory and preserves the prior attempt.

A local PR holds base, head, diff, test results, review status and repository name. Sam can fast-forward the reviewed head only after passing checks. Merge verifies a clean working tree, replays the isolated sample and asks the requester to confirm. The original fixture stays faulty so future runs remain reproducible. There is no arbitrary repository input, shell command from a user, external PR publishing or production write tool. Directory isolation assumes trusted application files and a trusted data volume. It is unsuitable for running untrusted code.

## Product path

A draft needs affected users, a problem, a numeric outcome and proposed scope. Reviewers can inspect retrieved capabilities and suggested alternatives. A material change creates a pending comparison with the existing values and proposed values. Resolution requires a recorded reason. Approved work can be paused by a stakeholder amendment. Accepting it archives the previous tickets with their version, creates a new draft and requires new approval.

Approval creates two engineering tickets. Validation waits on implementation. The engineer records completion evidence, a blocker or a reason to resume. Requester confirmation closes a case. Reopening returns it to engineering. For unsupported services the verification step relies on engineer evidence and requester feedback.

## Observability, recovery and cost

- The timeline shows original messages, routing decisions, source evidence, execution output, human actions, reminders, model latency and reported token usage. Case overview displays the last command duration. Workspace Activity aggregates the event streams. All history is application-managed and editable by a database administrator.
- At most one optional model request runs per reasoning turn, with a six-second socket timeout and a requested 500 output tokens. The adapter includes up to four recent messages trimmed to 500 characters each plus facts and retrieved context. Prices depend on the selected provider. Reported token counts can be zero when a provider omits usage. Default inference incurs no model API charges.
- SQLite WAL and revision checks prevent a stale UI from overwriting intervening work. A single writer lock also holds during tools and model calls. This blocks unrelated writers under slow inference. A production design would use per-case jobs, idempotency keys, leases and a transactional outbox.
- Git and SQLite cannot commit atomically. A crash can leave an orphaned worktree or a merged branch ahead of the case snapshot. Inspect the persisted head and replay before retrying. A retry never grants automatic production access. Back up the database and review directories together while stopped.
- Further work includes tenant isolation, protected audit retention, identity federation, pagination, connector-specific authorization, durable queues, measured retrieval quality, and multilingual evaluation. The current model adapter rejects malformed output but cannot guarantee correct interpretation or complete prompt-injection resistance.

## Where to change behavior

| Change | Entry point | Check |
|---|---|---|
| Add a classifier example or policy | `relay/reason.py` TRAINING or DOCS | `python3 evaluate.py` |
| Adjust the next question | `workflow.product` or `workflow.bug` | Missing-fact evaluation and dialogue tests |
| Add a connector or test | `relay/sandbox.py` and `sample/checks.py` | Positive and failed patch tests |
| Change review authority | `workflow.actions` and `workflow.act` | HTTP role and workflow tests |
| Change reminder ownership | `store.audience` | Reminder persistence test |
