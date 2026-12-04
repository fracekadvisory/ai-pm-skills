"""Bottom-up market sizing with ranges and evidence strength.

Usage: python sizing.py sizing.json
Each segment: name, accounts [low, high], adoption [low, high] (share that buys in year one),
annual value per account (price x 12, plus any new core revenue), and the strength (O, R, A)
of each input. Prints the yearly revenue range per segment, the total, and which inputs drive it.
"""
import json, sys

def money(x):
    if x >= 1e6:
        return f"${x / 1e6:.2f}M"
    if x >= 1e4:
        return f"${x / 1e3:.0f}k"
    return f"${x / 1e3:.1f}k" if x >= 1e3 else f"${x:,.0f}"

def share(x):
    return f"{x:.1%}" if x < 0.01 else f"{x:.0%}"

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    print(f"{d['name']}  (year-one revenue, bottom-up)\n")
    print(f"{'Segment':42s} {'accounts':>13s} {'adoption':>12s} {'value/yr':>9s} {'revenue':>17s}  evidence")
    tl = th = 0
    weak = []
    for s in d["segments"]:
        a, ad, v = s["accounts"], s["adoption"], s["value_per_year"]
        lo, hi = a[0] * ad[0] * v, a[1] * ad[1] * v
        tl += lo; th += hi
        ev = s.get("strength", {})
        tag = "/".join(ev.get(k, "?") for k in ("accounts", "adoption", "value_per_year"))
        acc = f"{a[0]:,}" if a[0] == a[1] else f"{a[0]:,}-{a[1]:,}"
        print(f"{s['name'][:42]:42s} {acc:>13s} {share(ad[0]) + '-' + share(ad[1]):>12s} {money(v):>9s} {money(lo) + '-' + money(hi):>17s}  {tag}")
        for k in ("accounts", "adoption", "value_per_year"):
            if ev.get(k) == "A":
                weak.append(f"{s['name']}: {k.replace('_', ' ')}")
        s["_hi"] = hi
    print(f"{'Total':42s} {'':>13s} {'':>12s} {'':>9s} {money(tl) + '-' + money(th):>17s}")
    big = max(d["segments"], key=lambda s: s["_hi"])
    print(f"\nLargest upside: {big['name']} ({money(big['_hi'])} at the high end, {round(100 * big['_hi'] / th)}% of the total)")
    if weak:
        print("Assumed inputs (test these before trusting the range):")
        for w in weak:
            print("- " + w)
    for lv in d.get("levers", []):
        val = lv["accounts"] * lv["points"] / 100 * lv["value_per_year"]
        print(f"\nLever: {lv['name']}: {lv['points']} point{'s' if lv['points'] != 1 else ''} of retention on {lv['accounts']:,} accounts at {money(lv['value_per_year'])} a year = {money(val)} a year [{lv.get('strength', '?')}]")

if __name__ == "__main__":
    main()
