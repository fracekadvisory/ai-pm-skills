"""Compare a simulated persona panel's findings with real user sessions on the same prototype version.

Usage: python sim_calibration.py issues.csv
CSV columns: issue_id, source (sim or real), severity (1-3), summary, match (the id of the
same issue in the other source, blank if none), kind (optional: flow, wording, domain, data, visual)
Reports how many real issues the panel caught, by severity and kind, and its false alarms.
"""
import csv, sys, collections

def pct(a, b):
    return f"{a} of {b} ({round(100 * a / b) if b else 0}%)"

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
    sim = [r for r in rows if r["source"] == "sim"]
    real = [r for r in rows if r["source"] == "real"]
    ids = {r["issue_id"] for r in rows}
    bad = [r["issue_id"] for r in rows if r["match"] and r["match"] not in ids]
    if bad:
        print("Unknown match ids: " + ", ".join(bad)); sys.exit(1)
    caught = [r for r in real if r["match"]]
    false = [r for r in sim if not r["match"]]
    print(f"Simulated issues {len(sim)}   real issues {len(real)}")
    print(f"Real issues the panel caught: {pct(len(caught), len(real))}")
    for s in ("3", "2", "1"):
        rs = [r for r in real if r["severity"] == s]
        if rs:
            print(f"  severity {s}: {pct(sum(1 for r in rs if r['match']), len(rs))}")
    kinds = collections.defaultdict(list)
    for r in real:
        kinds[r.get("kind") or "-"].append(r)
    if len(kinds) > 1:
        for k, rs in sorted(kinds.items()):
            print(f"  {k}: {pct(sum(1 for r in rs if r['match']), len(rs))}")
    print(f"Panel issues that were false alarms: {pct(len(false), len(sim))}")
    print("\nMissed by the panel")
    for r in sorted(real, key=lambda r: -int(r["severity"])):
        if not r["match"]:
            print(f"- {r['issue_id']} (sev {r['severity']}{', ' + r['kind'] if r.get('kind') else ''}) {r['summary']}")
    print("False alarms")
    for r in false:
        print(f"- {r['issue_id']} (sev {r['severity']}) {r['summary']}")

if __name__ == "__main__":
    main()
