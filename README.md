# Relay

Relay is a single-workspace product and engineering agent. It turns a report into an investigation or a versioned product brief, asks for missing evidence, and tracks delivery until the requester confirms the outcome.

[Watch the 84-second demo](docs/Relay-demo.mp4) · [Run the five scenarios](docs/DEMO.md) · [Architecture](docs/ARCHITECTURE.md) · [Decision log](docs/DECISIONS.md) · [Evaluation](docs/RESULTS.md)

## Run locally

Use Python 3.11 or newer with SQLite JSON support, Git 2.28 or newer, and a modern browser. There are no Python packages to install. From the repository root, run

```sh
python3 app.py
```

Open [localhost on port 8080](http://127.0.0.1:8080). The default starts as Maya with six sample requests. Open **Demo lab** for a fresh run of each assignment scenario. The top-right avatar switches accounts. In normal intake, an exact repeat of an open sample may link to it. Use **Separate request** if it is distinct.

| Account | Role | Decisions |
|---|---|---|
| Maya Patel | Requester | Supply context, verify or reopen her requests |
| Alex Chen and Nina Shah | Stakeholders | Resolve competing proposals, approve or amend scope, correct routing |
| Sam Taylor | Engineer | Review local PRs, retry, record blockers and delivery, correct routing |

Any account may submit a request. The original author owns verification. Demo identity switching is for evaluation only. Use synthetic data. All authenticated members share visibility of all cases.

Data and branch histories persist in `data/`. Stop the process with Ctrl+C. To start a separate clean workspace without deleting anything, use

```sh
RELAY_EMPTY=1 RELAY_DATA=data/clean PORT=8090 python3 app.py
```

## Deployment

For a Docker demo on a trusted local machine, run

```sh
docker build -t relay .
docker run --rm -p 127.0.0.1:8080:8080 -v relay-data:/data -e RELAY_DEMO=1 relay
```

For a restricted instance, set `RELAY_KEYS` to a JSON mapping of account IDs to separate random keys. Generate and distribute the keys privately. A local example for the four built-in accounts follows.

```sh
export RELAY_KEYS="$(python3 -c 'import json,secrets; print(json.dumps({k:secrets.token_urlsafe(32) for k in ("maya","alex","nina","sam")}))')"
docker run --rm -p 127.0.0.1:8080:8080 -v relay-private:/data -e RELAY_KEYS relay
```

The shell holds the generated keys. In a private terminal, retrieve one with `python3 -c 'import os,json; print(json.loads(os.environ["RELAY_KEYS"])["maya"])'`. Enter it before selecting the corresponding account. Supply stable keys from your secret manager for repeat deployments. Private mode disables seeding. The app refuses a non-loopback bind without credentials or an explicit demo override. For shared testing, put it behind an access-controlled HTTPS reverse proxy, enable `RELAY_SECURE=1` for secure cookies and restrict the data volume. Keep one application process. This prototype has no production identity provider, rate limiter or tenant isolation.

## Intelligence and integrations

The offline engine combines a small text classifier, evidence retrieval, direct fact extraction, follow-up priorities and explicit action permissions. It runs without credentials or network requests. A language model can propose classification, quoted facts, contradictions and a contextual question via a chat-completions-compatible endpoint.

```sh
export RELAY_MODEL_URL=http://127.0.0.1:11434/v1/chat/completions
export RELAY_MODEL=your-installed-model
RELAY_EMPTY=1 RELAY_DATA=data/model python3 app.py
```

Provide `RELAY_MODEL_KEY` only if the endpoint needs a bearer token. You supply the running endpoint. Only configure an authorized service. It receives the title, latest message, recent messages, collected facts, retrieved documents and summaries of related cases. The browser never receives the key. The adapter requests JSON and falls back locally on malformed output or transport failure. Look for the model event in **Timeline**.

The sample connector reads an in-process API, logs, SQLite ledger and code. The PR is a local review object backed by a real Git branch and merge. Tickets, approvals and notifications live inside Relay. There are no production writes or external GitHub, Jira, mail or chat integrations. `RELAY_REMINDER` controls follow-up seconds, default 86400. The worker runs while the server is up. The browser refreshes idle views every 15 seconds.

## Verify

```sh
python3 -m unittest discover -v
python3 evaluate.py
python3 sample/service.py /collections
python3 sample/service.py /net
```

The workflow suite covers the mandatory scenarios, failure recovery, model output validation, manual corrections, stale edits, identity checks, duplicates and reminders. The sample deliberately contains failing contracts. Relay runs these in isolated review directories. To see the baseline failure directly run `(cd sample && python3 -m unittest -v checks)`.

The [evaluation report](docs/RESULTS.md) contains all scored examples, including misses. Use `python3 evaluate.py --save` to refresh it. With a test endpoint set, use `python3 evaluate.py --model --save` to produce a separate comparison. The model adapter has mocked tests. No live model was used for the submitted results.

## Limits

- Offline inference works best on concise English reports. It can mistake scope for background, miss paraphrases or misread negation. A human can correct a label, separate a duplicate, reject a patch or request changes to a PRD.
- The investigation connector covers one dated Mumbai ledger and three fictional campaigns. Only a known settlement filter is auto-patched. Unmatched evidence and unsupported systems go to engineering. Net refunds remain deliberately unresolved to demonstrate failure handling.
- Drafts are structured proposals. Product alternatives, dependency suggestions and test criteria need stakeholder review. The small evaluation set measures development examples only.
- Storage and background work are designed for a small demonstration. Single-process writes serialize, and idle clients retrieve the whole shared workspace. No retention controls, tamper-proof audit log, automatic remote delivery verification or distributed job recovery are included.
- The server and recording were tested on macOS using Python 3.15, Git and headless Chrome. Docker was unavailable on that host, so the image recipe has not been exercised.

See [architecture and operational risks](docs/ARCHITECTURE.md) for failure boundaries and [the decision log](docs/DECISIONS.md) for alternatives.
