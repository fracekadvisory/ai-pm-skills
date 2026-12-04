"""Turn a product-walk crawl log into an information architecture tree, plan gates and flow metrics.

Usage: python teardown_map.py crawl.json
The crawl log format is described in references/crawl-log.md.
"""
import json, sys, collections

def mmss(s):
    return f"{s // 60}m{s % 60:02d}s"

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    c = json.load(open(sys.argv[1], encoding="utf-8"))
    screens = c["screens"]
    print(f"{c['product']}  walked {c['date']} on {c['access']}")
    tree = collections.OrderedDict()
    for s in screens:
        top, _, sub = s["path"].partition("/")
        tree.setdefault(top, []).append((sub, s))
    gated = [s for s in screens if s.get("plan") and s["plan"] != c.get("base_plan")]
    print(f"Screens: {len(screens)}   sections: {len(tree)}   behind a higher plan: {len(gated)}\n")
    print("Information architecture")
    for top, subs in tree.items():
        g = sum(1 for _, s in subs if s in gated)
        print(f"{top}  ({len(subs)} screen{'s' if len(subs) != 1 else ''}{', ' + str(g) + ' gated' if g else ''})")
        for sub, s in subs:
            if sub:
                tag = f"  [{s['plan']}]" if s in gated else ""
                print(f"  - {sub}{tag}")
    plans = collections.Counter(s["plan"] for s in gated)
    print("\nPlan gates: " + ", ".join(f"{p} {n}" for p, n in sorted(plans.items())))
    print(f"\n{'Flow':44s} {'job':>4s} {'steps':>5s} {'clicks':>6s} {'fields':>6s} {'time':>7s}")
    for f in c["flows"]:
        st = f["steps"]
        t = sum(x.get("seconds", 0) for x in st)
        print(f"{f['name'][:44]:44s} {f.get('job', '-'):>4s} {len(st):5d} {sum(x.get('clicks', 0) for x in st):6d} "
              f"{sum(x.get('fields', 0) for x in st):6d} {mmss(t):>7s}")
    print("\nFriction")
    for f in c["flows"]:
        for i, x in enumerate(f["steps"], 1):
            if x.get("friction"):
                print(f"- {f.get('job', '-')} step {i} ({x['screen']}): {x['friction']}")
    unseen = [s["path"] for s in screens if not s.get("seen", True)]
    if unseen:
        print("\nListed but not opened (label as assumed): " + ", ".join(unseen))

if __name__ == "__main__":
    main()
