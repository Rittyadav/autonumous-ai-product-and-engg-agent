"""Intentionally faulty sample app. All values and policies are fictional."""
import sqlite3
from pathlib import Path

CAMPAIGNS = {"retail": 19, "pilot": 18, "support": 21}
POLICY = {"retail": 19, "pilot": 21, "support": 21}


def ledger():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE payments(id TEXT, state TEXT, amount INTEGER);
        INSERT INTO payments VALUES ('P1','settled',6200),('P2','settled',3800),
         ('P3','pending',3000),('P4','refund',600);
    """)
    return db


def route(path, db, logs, campaign="retail", hour=19):
    if path == "/collections":
        where = "state != 'refund'"
        amount = db.execute(f"SELECT coalesce(sum(amount),0) FROM payments WHERE {where}").fetchone()[0]
        result = {"branch": "Mumbai", "day": "2026-07-12", "settled": amount}
    elif path == "/net":
        result = {"net": route("/collections", db, logs)["settled"]}
    elif path == "/calls":
        end = min(POLICY[campaign], CAMPAIGNS[campaign])
        result = {"allowed": hour < end, "campaign": campaign, "hour": hour,
                  "policy_end": POLICY[campaign], "config_end": CAMPAIGNS[campaign]}
    else:
        raise ValueError("Unknown sample route")
    logs.append(f"GET {path} 200 {result}")
    return result


if __name__ == "__main__":
    import json
    import sys
    events = []
    print(json.dumps(route(sys.argv[1], ledger(), events)))
