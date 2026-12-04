"""Score retrieval against labeled source documents.

Usage: python retrieval_metrics.py runs.jsonl [--k 5]
runs.jsonl: one object per line:
  {"id": "q1", "category": "billing", "gold": ["doc-a"], "retrieved": ["doc-c", "doc-a", "doc-f"]}
recall@k: share of gold sources found in the top k (averaged over questions)
hit rate: share of questions with at least one gold source in the top k
MRR:      average of 1 / rank of the first gold source (0 if not retrieved)
"""
import json, sys
from collections import defaultdict

def score(run, k):
    gold, ret = set(run["gold"]), run["retrieved"]
    top = ret[:k]
    recall = len(gold & set(top)) / len(gold) if gold else 0.0
    hit = 1.0 if gold & set(top) else 0.0
    rr = next((1 / (i + 1) for i, d in enumerate(ret) if d in gold), 0.0)
    return recall, hit, rr

def main():
    args = sys.argv[1:]
    if not args: sys.exit(__doc__)
    k = int(args[args.index("--k") + 1]) if "--k" in args else 5
    runs = [json.loads(l) for l in open(args[0]) if l.strip()]
    groups = defaultdict(list); missed = []
    for r in runs:
        s = score(r, k)
        groups["ALL"].append(s)
        if r.get("category"): groups[r["category"]].append(s)
        if s[1] == 0: missed.append(r["id"])
    print(f"{'group':14s} {'n':>4s} {'recall@'+str(k):>10s} {'hit':>6s} {'MRR':>6s}")
    for g, ss in sorted(groups.items(), key=lambda x: (x[0] != "ALL", x[0])):
        n = len(ss)
        print(f"{g:14s} {n:4d} {sum(s[0] for s in ss)/n:10.2f} {sum(s[1] for s in ss)/n:6.2f} {sum(s[2] for s in ss)/n:6.2f}")
    if missed: print(f"\nGold source not in top {k}: " + ", ".join(missed))

if __name__ == "__main__":
    main()
