"""Measure how well an LLM judge agrees with human labels.

Usage: python judge_agreement.py labels.csv [--split test] [--observed 0.87] [--volume 2000]
labels.csv columns: id, split, human, judge   (human/judge: pass or fail)
--observed: the judge's raw pass rate on unlabeled data, to correct for judge error.
--volume: how many outputs that pass rate covers, to turn rates into counts.
"""
import csv, sys

def main():
    args = sys.argv[1:]
    if not args or args[0].startswith("-"):
        sys.exit(__doc__)
    path, split, observed, volume = args[0], "test", None, None
    if "--split" in args: split = args[args.index("--split") + 1]
    if "--observed" in args: observed = float(args[args.index("--observed") + 1])
    if "--volume" in args: volume = int(args[args.index("--volume") + 1])
    rows = [r for r in csv.DictReader(open(path)) if (r.get("split") or "test").strip() == split]
    if not rows: sys.exit(f"No rows with split={split}")
    norm = lambda v: v.strip().lower()
    tp = sum(1 for r in rows if norm(r["human"]) == "pass" and norm(r["judge"]) == "pass")
    fn = sum(1 for r in rows if norm(r["human"]) == "pass" and norm(r["judge"]) == "fail")
    tn = sum(1 for r in rows if norm(r["human"]) == "fail" and norm(r["judge"]) == "fail")
    fp = sum(1 for r in rows if norm(r["human"]) == "fail" and norm(r["judge"]) == "pass")
    n = tp + fn + tn + fp
    tpr = tp / (tp + fn) if tp + fn else float("nan")
    tnr = tn / (tn + fp) if tn + fp else float("nan")
    print(f"split={split}  n={n}  human passes={tp+fn}  human fails={tn+fp}")
    print(f"TPR {tpr:.2f}   TNR {tnr:.2f}   raw agreement {(tp+tn)/n:.2f}")
    if tn + fp < 20:
        print("Warning: fewer than 20 human-labeled fails; TNR is not reliable yet.")
    disagree = [r["id"] for r in rows if norm(r["human"]) != norm(r["judge"])]
    if disagree: print("Disagreements:", ", ".join(disagree))
    if observed is not None:
        d = tpr + tnr - 1
        if d <= 0.2:
            print("TPR + TNR is too close to 1 to correct the pass rate; improve the judge first.")
        else:
            est = min(1, max(0, (observed + tnr - 1) / d))
            print(f"Observed pass rate {observed:.2f} -> corrected estimate {est:.2f}")
            bad_passed = (1 - est) * (1 - tnr)          # share of all outputs: real fails the judge passes
            good_failed = est * (1 - tpr)               # share of all outputs: real passes the judge fails
            if observed > 0:
                print(f"Of the judge's passes, {bad_passed / observed:.0%} are real fails")
            if volume:
                print(f"Per {volume}: ~{round(volume * est)} truly pass, ~{round(volume * observed)} judged pass, "
                      f"~{round(volume * bad_passed)} bad outputs passed by the judge, "
                      f"~{round(volume * good_failed)} good outputs failed by it")

if __name__ == "__main__":
    main()
