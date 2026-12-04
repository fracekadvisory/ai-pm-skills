"""Score launch readiness by function and list what blocks go/no-go.

Usage: python readiness.py readiness.json
Each item: function, item, owner, status (done, draft, missing, n/a), blocker (true if launch
cannot happen without it), source (where it was drafted from, e.g. a ledger id or skill).
Done counts 1, draft 0.5, missing 0. A function is ready when every blocker is done.
"""
import json, sys, collections

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    items = [i for i in d["items"] if i["status"] != "n/a"]
    pts = {"done": 1, "draft": 0.5, "missing": 0}
    print(f"{d['launch']}  go/no-go {d['go_no_go']}\n")
    print(f"{'Function':18s} {'point person':16s} {'items':>5s} {'done':>5s} {'draft':>6s} {'missing':>8s} {'ready':>6s}  blockers open")
    by = collections.OrderedDict()
    for i in items:
        by.setdefault(i["function"], []).append(i)
    blockers = []
    tot = 0
    for f, its in by.items():
        c = collections.Counter(i["status"] for i in its)
        score = sum(pts[i["status"]] for i in its) / len(its)
        tot += sum(pts[i["status"]] for i in its)
        ob = [i for i in its if i.get("blocker") and i["status"] != "done"]
        blockers += ob
        owner = d.get("point_people", {}).get(f, "NONE")
        print(f"{f:18s} {owner:16s} {len(its):5d} {c['done']:5d} {c['draft']:6d} {c['missing']:8d} {score:6.0%}  {len(ob)}")
    print(f"{'Overall':18s} {'':16s} {len(items):5d} {'':5s} {'':6s} {'':8s} {tot / len(items):6.0%}")
    no_owner = [f for f in by if f not in d.get("point_people", {})]
    print("\nBlocking go/no-go")
    for i in blockers or []:
        print(f"- [{i['function']}] {i['item']} ({i['status']}, owner {i.get('owner') or 'none'})")
    if not blockers:
        print("- none")
    for f in no_owner:
        print(f"- [{f}] no point person named")
    print("\nVerdict: " + ("GO" if not blockers and not no_owner else "NOT READY"))

if __name__ == "__main__":
    main()
