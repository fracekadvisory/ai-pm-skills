"""Validate a discovery evidence ledger and print its trace and coverage.

Usage: python evidence.py evidence.jsonl [--trace D-01]
The ledger format is described in references/evidence-ledger.md.
Exit code 1 when there are errors.
"""
import json, sys, collections

LAYERS = {"Q": ("question",), "J": ("label", "job", "horizon"), "S": ("kind", "title", "date"), "F": ("claim", "sources", "strength", "stage"),
          "A": ("statement", "risk", "test", "status"), "I": ("statement", "findings"), "T": ("pulls", "resolved_by"),
          "D": ("call", "rejected", "why", "tradeoff", "change_mind"), "M": ("name", "target", "decision"),
          "P": ("purpose", "prompt", "review")}
ORDER = "QJSFAITDMP"
KINDS = {"interview", "recording", "tickets", "reviews", "sales", "survey", "analytics", "walk", "listing", "simulation", "brief"}
HORIZONS = {"now", "next", "later", "not now"}
STAGES = {"icp", "discovery", "competitive", "teardown", "feedback", "prototype"}

def load(path):
    rows, errors = [], []
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as e:
            errors.append(f"line {n}: not valid JSON ({e.msg})")
    return rows, errors

def as_list(v):
    return v if isinstance(v, list) else ([v] if v else [])

def check(rows):
    errors, warnings = [], []
    by = {}
    for r in rows:
        i = r.get("id", "")
        p = i[:1]
        if p not in LAYERS or not i.startswith(p + "-"):
            errors.append(f"{i or '(no id)'}: id must start with one of {', '.join(x + '-' for x in ORDER)}"); continue
        if i in by:
            errors.append(f"{i}: id used twice"); continue
        by[i] = r
        miss = [f for f in LAYERS[p] if not r.get(f)]
        if miss:
            errors.append(f"{i}: missing {', '.join(miss)}")
    def ref(src, ids, want=None):
        for x in as_list(ids):
            if x not in by:
                errors.append(f"{src}: refers to unknown id {x}")
            elif want and not x.startswith(want + "-"):
                errors.append(f"{src}: {x} should be a {want}- id")
    # sources
    seen = {}
    for i, r in by.items():
        if i[0] != "S": continue
        if r.get("kind") and r["kind"] not in KINDS:
            errors.append(f"{i}: kind '{r['kind']}' is not one of {', '.join(sorted(KINDS))}")
        key = (r.get("locator") or r.get("title", "")).strip().lower()
        if key in seen:
            errors.append(f"{i}: duplicates {seen[key]} (same {'locator' if r.get('locator') else 'title'}); merge them")
        else:
            seen[key] = i
    sim = {i for i, r in by.items() if i[0] == "S" and r.get("kind") == "simulation"}
    labels = {r.get("label"): i for i, r in by.items() if i[0] == "J"}
    for i, r in by.items():
        if i[0] == "J":
            if str(r.get("horizon", "")).lower() not in HORIZONS:
                errors.append(f"{i}: horizon must be one of {', '.join(sorted(HORIZONS))}")
            ref(i, r.get("bet"), "D")
    used = collections.Counter()
    for i, r in by.items():
        p = i[0]
        if p == "F":
            ref(i, r.get("sources"), "S")
            if r.get("strength") not in ("O", "R", "A"):
                errors.append(f"{i}: strength must be O, R or A")
            if r.get("stage") and r["stage"] not in STAGES:
                errors.append(f"{i}: stage '{r['stage']}' is not one of {', '.join(sorted(STAGES))}")
            if labels and r.get("job") and r["job"] not in labels:
                errors.append(f"{i}: job '{r['job']}' has no J- line")
            if set(as_list(r.get("sources"))) & sim and r.get("strength") != "A":
                errors.append(f"{i}: simulated feedback must be strength A")
        elif p == "A":
            ref(i, r.get("findings"), "F"); used.update(as_list(r.get("findings")))
        elif p == "I":
            fs = as_list(r.get("findings"))
            ref(i, fs, "F"); ref(i, r.get("against"), "F")
            used.update(fs + as_list(r.get("against")))
            real = [f for f in fs if f in by and not set(as_list(by[f].get("sources"))) <= sim]
            srcs = {s for f in real for s in as_list(by[f].get("sources"))}
            if len(real) < 2 or len(srcs) < 2:
                errors.append(f"{i}: an insight needs two or more non-simulated findings from at least two sources")
        elif p == "T":
            ref(i, r.get("resolved_by"), "D")
            if len(as_list(r.get("pulls"))) != 2:
                errors.append(f"{i}: pulls should name exactly two sides")
        elif p == "D":
            for f, w in (("insights", "I"), ("findings", "F"), ("tensions", "T"), ("assumptions", "A"), ("metrics", "M")):
                ref(i, r.get(f), w)
            used.update(as_list(r.get("findings")))
        elif p == "M":
            ref(i, r.get("decision"), "D")
        elif p == "Q":
            ref(i, r.get("answered_by"))
    # decision evidence
    report = {}
    for i, r in by.items():
        if i[0] != "D": continue
        fs = set(f for f in as_list(r.get("findings")) if f in by)
        for ins in as_list(r.get("insights")):
            fs |= set(f for f in as_list(by.get(ins, {}).get("findings")) if f in by)
        if not fs:
            errors.append(f"{i}: no evidence; cite at least one insight or finding"); report[i] = (collections.Counter(), 0); continue
        if all(set(as_list(by[f].get("sources"))) <= sim for f in fs):
            errors.append(f"{i}: rests only on simulated feedback; test with real users first")
        c = collections.Counter(by[f]["strength"] for f in fs if by[f].get("strength") in ("O", "R", "A"))
        report[i] = (c, len(fs))
        if c["A"] * 2 > sum(c.values()):
            warnings.append(f"{i}: more than half its evidence is assumed")
        for a in as_list(r.get("assumptions")):
            ar = by.get(a, {})
            if ar.get("status") == "open" and ar.get("risk") == "H":
                warnings.append(f"{i}: depends on {a}, an open high-risk assumption ({ar.get('statement', '')})")
            if ar.get("status") == "invalidated":
                errors.append(f"{i}: depends on {a}, which was invalidated")
    for i, r in by.items():
        if i[0] == "F" and not used[i] and not any(i in as_list(x.get("findings")) for x in by.values()):
            warnings.append(f"{i}: not used by any insight, assumption or decision")
        if i[0] == "Q" and not as_list(r.get("answered_by")):
            warnings.append(f"{i}: not answered yet")
        if i[0] == "D" and not any(m.get("decision") == i for m in by.values() if m.get("id", "").startswith("M-")):
            warnings.append(f"{i}: no metric says whether it worked")
    return by, report, errors, warnings

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    rows, errors = load(sys.argv[1])
    by, report, e2, warnings = check(rows)
    errors += e2
    count = collections.Counter(i[0] for i in by)
    print(f"Ledger: {len(by)} lines  " + "  ".join(f"{p} {count[p]}" for p in ORDER if count[p]))
    st = collections.Counter(r.get("strength") for i, r in by.items() if i[0] == "F")
    sg = collections.Counter(r.get("stage") for i, r in by.items() if i[0] == "F")
    print(f"Findings by strength: O {st['O']}  R {st['R']}  A {st['A']}")
    print("Findings by stage:    " + "  ".join(f"{s} {sg[s]}" for s in sorted(STAGES) if sg[s]))
    if report:
        print("\nDecisions                                   evidence    O   R   A   observed")
        for d, (c, n) in sorted(report.items()):
            tot = sum(c.values()) or 1
            print(f"{d}  {by[d].get('call', '')[:40]:40s}  {n:3d}       {c['O']:2d}  {c['R']:2d}  {c['A']:2d}   {100 * c['O'] // tot:3d}%")
    js = sorted(i for i in by if i[0] == "J")
    if js:
        print("\nOpportunities                               horizon    O   R   A   bet")
        for j in js:
            r = by[j]
            c = collections.Counter(f.get("strength") for f in by.values() if f.get("id", "").startswith("F-") and f.get("job") == r.get("label"))
            print(f"{r.get('label', j):4s} {r.get('job', '')[:38]:38s} {r.get('horizon', ''):9s} {c['O']:2d}  {c['R']:2d}  {c['A']:2d}   {r.get('bet', '-')}")
    qs = [i for i in by if i[0] == "Q"]
    if qs:
        done = sum(1 for q in qs if as_list(by[q].get("answered_by")))
        print(f"\nCoverage: {done} of {len(qs)} questions answered")
        for q in sorted(qs):
            a = as_list(by[q].get("answered_by"))
            print(f"{q}  {'answered by ' + ', '.join(a) if a else 'NOT ANSWERED'}")
    if "--trace" in sys.argv:
        d = sys.argv[sys.argv.index("--trace") + 1]
        r = by.get(d, {})
        print(f"\nTrace {d}: {r.get('call', '?')}")
        for ins in as_list(r.get("insights")):
            print(f"  {ins}  {by.get(ins, {}).get('statement', '?')}")
            for f in as_list(by.get(ins, {}).get("findings")):
                fr = by.get(f, {})
                print(f"    {f} [{fr.get('strength')}] {fr.get('claim', '?')}  <- {', '.join(as_list(fr.get('sources')))}")
        for f in as_list(r.get("findings")):
            fr = by.get(f, {})
            print(f"  {f} [{fr.get('strength')}] {fr.get('claim', '?')}  <- {', '.join(as_list(fr.get('sources')))}")
        for a in as_list(r.get("assumptions")):
            print(f"  assumes {a} ({by.get(a, {}).get('status')}, risk {by.get(a, {}).get('risk')}): {by.get(a, {}).get('statement', '?')}")
    print(f"\nErrors ({len(errors)})")
    for e in errors: print("- " + e)
    print(f"Warnings ({len(warnings)})")
    for w in warnings: print("- " + w)
    sys.exit(1 if errors else 0)

if __name__ == "__main__":
    main()
