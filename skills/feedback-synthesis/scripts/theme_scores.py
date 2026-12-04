"""Score coded feedback themes by frequency and severity, by segment and channel.

Usage: python theme_scores.py coded.csv [--segment S1]
CSV columns: item_id, channel, segment, account, themes (separated by ;), severity (1-3)
Score = items x average severity. A theme is flagged when 60% or more of its
items come from one channel and that is at least twice the channel's share of
all items, or when 40% or more of its items come from one account.
"""
import csv, sys, collections

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    seg = sys.argv[sys.argv.index("--segment") + 1] if "--segment" in sys.argv else None
    rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
    if seg:
        rows = [r for r in rows if r["segment"] == seg]
    items = collections.defaultdict(list)
    for r in rows:
        for t in (x.strip() for x in r["themes"].split(";")):
            if t:
                items[t].append(r)
    chans = sorted({r["channel"] for r in rows})
    segs = sorted({r["segment"] for r in rows})
    print(f"Items: {len(rows)}" + (f" (segment {seg})" if seg else "") + "   by channel: "
          + "  ".join(f"{c} {sum(r['channel'] == c for r in rows)}" for c in chans))
    out = []
    for t, rs in items.items():
        n = len(rs)
        sev = sum(int(r["severity"]) for r in rs) / n
        out.append((n * sev, t, n, sev, rs))
    out.sort(key=lambda x: (-x[0], x[1]))
    print(f"\n{'Theme':22s} {'items':>5s} {'sev':>5s} {'score':>6s}   " + "  ".join(f"{s:>6s}" for s in segs) + "   channels")
    flags = []
    for score, t, n, sev, rs in out:
        bys = collections.Counter(r["segment"] for r in rs)
        byc = collections.Counter(r["channel"] for r in rs)
        bya = collections.Counter(r["account"] for r in rs if r["account"])
        print(f"{t:22s} {n:5d} {sev:5.1f} {score:6.1f}   " + "  ".join(f"{bys[s]:6d}" for s in segs)
              + "   " + ", ".join(f"{c} {k}" for c, k in byc.most_common()))
        c, k = byc.most_common(1)[0]
        base = sum(r["channel"] == c for r in rows) / len(rows)
        if k / n >= 0.6 and k / n >= 2 * base:
            flags.append(f"{t}: {k} of {n} items ({100 * k // n}%) from {c}, which is {round(100 * base)}% of all items")
        if bya:
            a, k = bya.most_common(1)[0]
            if k / n >= 0.4 and n >= 5:
                flags.append(f"{t}: {k} of {n} items ({100 * k // n}%) from one account ({a})")
    print("\nConcentration flags")
    for f in flags or ["none"]:
        print("- " + f)

if __name__ == "__main__":
    main()
