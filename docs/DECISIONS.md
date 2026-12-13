# Engineering decision log

| Decision | Alternatives considered | Choice and consequence |
|---|---|---|
| First runnable version | Hosted model required, fixed questionnaire, local inference with an optional adapter | Ship local inference with an optional adapter. Evaluators can run offline and inject incorrect model responses. English rules have limited coverage. |
| Agent control | Let a model emit commands, or offer bounded domain actions | Python owns tool selection and validates state and role. A model can recommend the next information gap. Adding a connector requires explicit code and tests. |
| Context | Full transcript per model call, vector database, or compact facts and lexical retrieval | Keep the complete event history locally and retrieve short summaries, active documents and related cases. Lexical overlap is inspectable and can miss synonyms. |
| Persistence | Event sourcing, distributed workers, or revisioned SQLite snapshots | Use a snapshot with an embedded event history and transactional notices. It simplifies restart and inspection. Writes serialize and large histories increase update cost. |
| Bug resolution | Mock a green test or give access to a live repository | Use an intentionally faulty service, real SQLite, a private Git branch, subprocess tests and local review. The demo shows a genuine regression while limiting changes to disposable data. |
| Failed patch | Keep attempting speculative edits or stop after a bounded attempt | Record the failing assertion, revise the hypothesis, preserve the diff and escalate. Engineering can retry after reviewing the failure. This leaves the net calculation unresolved by design. |
| Conflicting decisions | Last writer wins, or require a comparison | Keep proposals separate, require a stakeholder reason and store each PRD version. This can over-detect conflicts but avoids silently changing agreed work. |
| Delivery | Stop at approval, or track the outcome | Gate dependent work and let the requester confirm or reopen. Local reminders avoid external delivery credentials. No delivery receipt beyond the in-app notice is available. |
| Evaluation | One end-to-end demo or layered checks | Pair browser scenarios with role and workflow tests and a hand-labeled decision set. A redundant delivery question surfaced during evaluation. Treating negative delivery phrases as observed behavior fixed it and a regression test protects the case. Two novel intents remain unclear. |
| Deployment | Multiple microservices or a single process | Use one process and a persistent volume. The single writer and full workspace reads are acceptable for this demo. Revisit before multi-tenant use. |
