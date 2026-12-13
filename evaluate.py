"""Small repeatable local evaluation. Use --model only for a configured test endpoint."""
import argparse
import json
import os
from pathlib import Path
import statistics
import tempfile
import time

from relay.store import Store

ROOT = Path(__file__).resolve().parent


def run(live=False):
    if not live:
        os.environ.pop("RELAY_MODEL_URL",None)
    elif not os.getenv("RELAY_MODEL_URL"):
        raise SystemExit("Set RELAY_MODEL_URL before running --model")
    rows = json.loads((ROOT / "tests/eval_cases.json").read_text())
    results, latencies, checks = [], [], []
    tokens = fallbacks = 0
    with tempfile.TemporaryDirectory() as temp:
        store=Store(temp)
        def submit(q):
            nonlocal tokens, fallbacks
            begin=time.perf_counter()
            case=store.run("maya",dict(action="create",text=q,scenario=True))
            latencies.append(1000*(time.perf_counter()-begin))
            for event in case["events"]:
                if event["type"]=="model":
                    tokens+=event["tokens"]
                    fallbacks+=int("fallback" in event["text"])
            return case
        for q,gold in rows:
            c=submit(q)
            results.append((q,gold,c["kind"]))
        for q,expected in [
            ("Dialer is very slow","expected"),
            ("WhatsApp messages are not reaching customers","context"),
            ("We need a tool for agents to improve productivity","problem"),
            ("Build scheduled exports. Managers spend 40 minutes preparing each report.","outcome"),
            ("The billing dashboard shows incorrect numbers after I refresh. All users are affected.","expected"),
            ("I want a refund processing tool. Users spend two hours every morning. Reduce it to 15 minutes.","scope")
        ]:
            case=submit(q)
            checks.append((q,expected,case["asked"] or case["status"]))
    lines=["# Decision evaluation","",f"Mode — {'configured adapter' if live else 'offline'}",
           "",f"Median create time {statistics.median(latencies):.2f} ms. P95 {sorted(latencies)[int(.95*len(latencies))]:.2f} ms. Reported model tokens {tokens}. Fallbacks {fallbacks}.",
           "", "This is a small, hand-labeled development set in English. Scores include rules and retrieval. They do not estimate production accuracy. Latency includes SQLite and varies by host. No live customer data is used."]
    for label,data in [("Intent",results),("Next missing fact",checks)]:
        score=sum(g==got for _,g,got in data)
        lines+=["",f"## {label} · {score}/{len(data)} ({100*score/len(data):.1f}%)","",
                "| Input | Expected | Actual | Result |","|---|---|---|---|"]
        for q,g,got in data:
            lines.append(f"| {q} | {g} | {got} | {'Pass' if g==got else 'Miss'} |")
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--model",action="store_true")
    parser.add_argument("--save",action="store_true")
    args=parser.parse_args()
    report=run(args.model)
    print(report)
    if args.save:
        (ROOT / "docs" / ("MODEL_RESULTS.md" if args.model else "RESULTS.md")).write_text(report)
