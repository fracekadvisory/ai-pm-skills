"""Run the same prompts against several models, several times each, and summarize.

Run:        python compare.py prompts.jsonl [--trials 3] model-a model-b
Summarize:  python compare.py --summarize results.csv
prompts.jsonl: one JSON object per line: {"id": "...", "system": "...", "prompt": "..."}
After running, fill instructions_pass and quality_pass (1 or 0) in results.csv, then summarize.
Prices are per million tokens. Update them before use: they change.
"""
import csv, json, os, sys, time
from collections import defaultdict

PRICES = {  # model: (input $/M tokens, output $/M tokens)  -- fill in current prices
}
FIELDS = ["id", "model", "trial", "input_tokens", "output_tokens", "latency_s", "cost_usd",
          "output", "instructions_pass", "quality_pass", "notes"]

def call_anthropic(model, system, prompt, max_tokens=1024):
    import anthropic
    client = anthropic.Anthropic()
    t0 = time.time()
    r = client.messages.create(model=model, max_tokens=max_tokens, system=system or "",
                               messages=[{"role": "user", "content": prompt}])
    dt = time.time() - t0
    text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    return text, r.usage.input_tokens, r.usage.output_tokens, dt

def cost(model, tin, tout):
    if model not in PRICES: return ""
    pi, po = PRICES[model]
    return round(tin / 1e6 * pi + tout / 1e6 * po, 6)

def pct(xs, q):
    xs = sorted(xs)
    if not xs: return float("nan")
    return xs[min(len(xs) - 1, int(round(q * (len(xs) - 1))))]

def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None

def summarize(path):
    rows = list(csv.DictReader(open(path)))
    by = defaultdict(list)
    for r in rows: by[r["model"]].append(r)
    print(f"{'model':28s} {'runs':>5s} {'instr':>6s} {'quality':>8s} {'consist':>8s} {'p50 s':>6s} {'p95 s':>6s} {'tok out':>8s} {'$/1k':>8s} {'errors':>6s}")
    for m, rs in by.items():
        ok = [r for r in rs if not r["notes"].startswith("error")]
        rate = lambda col: (lambda v: f"{100*sum(v)/len(v):.0f}%" if v else "-")([num(r[col]) for r in ok if num(r[col]) is not None])
        per_prompt = defaultdict(list)
        for r in ok:
            q = num(r["quality_pass"]); i = num(r["instructions_pass"])
            if q is not None and i is not None: per_prompt[r["id"]].append(q == 1 and i == 1)
        consist = f"{100*sum(all(v) for v in per_prompt.values())/len(per_prompt):.0f}%" if per_prompt else "-"
        lat = [num(r["latency_s"]) for r in ok if num(r["latency_s"]) is not None]
        tout = [num(r["output_tokens"]) for r in ok if num(r["output_tokens"]) is not None]
        costs = [num(r["cost_usd"]) for r in ok if num(r["cost_usd"]) is not None]
        print(f"{m:28s} {len(rs):5d} {rate('instructions_pass'):>6s} {rate('quality_pass'):>8s} {consist:>8s} "
              f"{pct(lat,.5):6.2f} {pct(lat,.95):6.2f} {sum(tout)/max(len(tout),1):8.0f} "
              f"{(1000*sum(costs)/len(costs)) if costs else float('nan'):8.2f} {len(rs)-len(ok):6d}")
    print("consist = share of prompts that passed both checks on every trial")

def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "--summarize": return summarize(a[1])
    trials = 1
    if "--trials" in a:
        i = a.index("--trials"); trials = int(a[i + 1]); del a[i:i + 2]
    prompts = [json.loads(l) for l in open(a[0]) if l.strip()]
    models = a[1:]
    if not models: sys.exit(__doc__)
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY, or record outputs by hand in results.csv with the same columns.")
    with open("results.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(FIELDS)
        for p in prompts:
            for m in models:
                for t in range(1, trials + 1):
                    try:
                        out, tin, tout, dt = call_anthropic(m, p.get("system"), p["prompt"])
                        w.writerow([p["id"], m, t, tin, tout, round(dt, 2), cost(m, tin, tout), out, "", "", ""])
                    except Exception as e:
                        w.writerow([p["id"], m, t, "", "", "", "", "", "", "", f"error: {e}"])
    print("Wrote results.csv. Fill instructions_pass and quality_pass (1/0), then run --summarize.")

if __name__ == "__main__":
    main()
