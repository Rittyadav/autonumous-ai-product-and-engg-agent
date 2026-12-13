"""Only repository-owned code, fixed arguments and an isolated working copy per attempt."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from sample import service


def git(folder, *args):
    return subprocess.run(["git", "-c", "user.name=Relay Bot", "-c",
                           "user.email=relay@local.invalid", "-c", "commit.gpgsign=false",
                           "-c", "core.hooksPath=/dev/null", *args], cwd=folder, text=True,
                          capture_output=True, timeout=8, check=True).stdout.strip()


def collect(net=False):
    db = service.ledger()
    try:
        logs = []
        path = "/net" if net else "/collections"
        observed = service.route(path, db, logs)["net" if net else "settled"]
        records = [dict(row) for row in db.execute("SELECT * FROM payments")]
        totals = {state: sum(r["amount"] for r in records if r["state"] == state)
                  for state in ("settled", "pending", "refund")}
        expected = totals["settled"] - (totals["refund"] if net else 0)
        source = Path(service.__file__).read_text()
        return {"route": path, "actual": observed, "expected": expected, "logs": logs,
                "records": records, "source": [line.strip() for line in source.splitlines()
                                             if "where =" in line or '"net":' in line]}
    finally:
        db.close()


def calls(campaign, hour):
    logs = []
    result = service.route("/calls", None, logs, campaign, hour)
    return {**result, "logs": logs}


def attempt(root, evidence):
    root.mkdir(exist_ok=True, parents=True)
    folder = Path(tempfile.mkdtemp(dir=root))
    for name in ("service.py", "checks.py"):
        shutil.copy(Path(service.__file__).with_name(name), folder)
    git(folder, "init", "-q", "-b", "main")
    git(folder, "add", "service.py", "checks.py")
    git(folder, "commit", "-qm", "Snapshot sample application")
    git(folder, "checkout", "-qb", "fix/settled")
    target = folder / "service.py"
    before = target.read_text()
    after = before.replace("state != 'refund'", "state = 'settled'")
    if before == after:
        raise ValueError("Source changed. Recipe no longer applies.")
    target.write_text(after)
    git(folder, "commit", "-qam", "Count only settled payments")
    checks = ["checks.Contract.test_total", "checks.Contract.test_empty", "checks.Contract.test_call_boundary"]
    if evidence["route"] == "/net":
        checks.append("checks.Contract.test_net")
    run = subprocess.run([sys.executable, "-E", "-s", "-B", "-m", "unittest", "-v", *checks],
                         cwd=folder, timeout=8, text=True, capture_output=True)
    return {"repository": folder.name, "head": git(folder, "rev-parse", "HEAD"),
            "diff": git(folder, "diff", "main...HEAD"), "tests": run.stderr[-2200:],
            "passed": run.returncode == 0, "branch": "fix/settled", "base": "main"}


def merge(root, patch, evidence):
    folder = root / patch["repository"]
    if git(folder, "rev-parse", "fix/settled") != patch["head"] or git(folder, "status", "--porcelain"):
        raise ValueError("Review copy changed. Start a fresh investigation.")
    git(folder, "checkout", "-q", "main")
    git(folder, "merge", "--ff-only", patch["head"])
    result = subprocess.run([sys.executable, "-E", "-s", "-B", "service.py", evidence["route"]],
                            cwd=folder, timeout=8, text=True, capture_output=True, check=True)
    value = json.loads(result.stdout)["settled"]
    if value != evidence["expected"]:
        raise ValueError("Post-merge replay failed")
    return value
