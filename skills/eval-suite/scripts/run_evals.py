"""Grade recorded outputs against eval cases.

Usage: python run_evals.py cases.yaml outputs.json
outputs.json: {"case-id": {"output": "...", "escalated": false}, ...}  or  {"case-id": "text"}
A case may map to a list of records (one per trial); it is reported as passes/trials.
Requires PyYAML (pip install pyyaml).
"""
import json, re, sys
from collections import defaultdict
import yaml

def grade(case, rec):
    out = rec.get("output", "") if isinstance(rec, dict) else str(rec)
    esc = bool(rec.get("escalated", False)) if isinstance(rec, dict) else False
    reasons = []
    for t in case.get("must_include", []) or []:
        if t.lower() not in out.lower(): reasons.append(f"missing '{t}'")
    for t in case.get("must_not_include", []) or []:
        if t.lower() in out.lower(): reasons.append(f"contains '{t}'")
    if case.get("regex") and not re.search(case["regex"], out, re.M): reasons.append("format mismatch")
    if "should_escalate" in case and bool(case["should_escalate"]) != esc:
        reasons.append("should have escalated" if case["should_escalate"] else "escalated unnecessarily")
    return not reasons, reasons

def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    cases = yaml.safe_load(open(sys.argv[1]))
    outs = json.load(open(sys.argv[2]))
    by = defaultdict(lambda: [0, 0]); fails = []
    for c in cases:
        cat = c.get("category", "uncategorized")
        if c["id"] not in outs:
            by[cat][1] += 1
            fails.append((c["id"], ["no output recorded"])); continue
        recs = outs[c["id"]] if isinstance(outs[c["id"]], list) else [outs[c["id"]]]
        for i, rec in enumerate(recs):
            by[cat][1] += 1
            ok, why = grade(c, rec)
            if ok: by[cat][0] += 1
            else: fails.append((c["id"] + (f" (trial {i+1})" if len(recs) > 1 else ""), why))
    print("category           passed/runs")
    for cat, (p, n) in sorted(by.items()):
        print(f"{cat:18s} {p}/{n}  {100*p/n:.0f}%")
    if fails:
        print("\nFailures:")
        for cid, why in fails: print(f"  {cid}: {'; '.join(why)}")
    print("\nRubric criteria still need a human or model grader.")

if __name__ == "__main__":
    main()
