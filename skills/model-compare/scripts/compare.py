"""Run the same prompts against several models, several times each, and summarize.

Run:        python compare.py prompts.jsonl [--trials 3] [--max-tokens 16000] [--out results.csv] model-a model-b
Effort:     add @level to a model to set its reasoning effort: model-a@low model-a@high
            With no @level the model runs at its own default. Each level is compared as its own entry.
Summarize:  python compare.py --summarize results.csv
prompts.jsonl: one JSON object per line: {"id": "...", "system": "...", "prompt": "..."}
After running, fill instructions_pass and quality_pass (1 or 0) in results.csv, then summarize.
Prices are per million tokens. Update them before use: they change.

Reasoning tokens count toward the output cap and are billed as output, even when their text is not
returned. Runs cut off by the cap are marked "truncated" and left out of the pass rates.
Sampling settings (temperature, top_p, top_k) are not sent, because newer models reject them.
"""
import csv, json, os, sys, time
from collections import defaultdict

PRICES = {  # model: (input $/M tokens, output $/M tokens)  -- fill in current prices
}
FIELDS = ["id", "model", "effort", "trial", "input_tokens", "output_tokens", "reasoning_tokens",
          "latency_s", "cost_usd", "stop_reason", "output", "instructions_pass", "quality_pass", "notes"]
CUT_OFF = ("max_tokens", "model_context_window_exceeded")

def call_anthropic(model, system, prompt, max_tokens=16000, effort=None):
    """Return a dict: text, input_tokens, output_tokens, reasoning_tokens (or None), latency_s, stop_reason."""
    import anthropic
    client = anthropic.Anthropic()
    kw = {"model": model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": prompt}]}
    if system: kw["system"] = system
    if effort: kw["output_config"] = {"effort": effort}
    t0 = time.time()
    with client.messages.stream(**kw) as s:  # streaming, so a high cap does not hit the request timeout
        r = s.get_final_message()
    dt = time.time() - t0
    details = getattr(r.usage, "output_tokens_details", None)
    return {"text": "".join(b.text for b in r.content if getattr(b, "type", "") == "text"),
            "input_tokens": r.usage.input_tokens, "output_tokens": r.usage.output_tokens,
            "reasoning_tokens": getattr(details, "thinking_tokens", None),
            "latency_s": dt, "stop_reason": r.stop_reason}

def note(r):
    """Say why an output may not be a normal answer, so a blank or partial one is never graded by accident."""
    if r["stop_reason"] in CUT_OFF: return f"truncated: {r['stop_reason']}"
    if r["stop_reason"] == "refusal": return "refusal"
    if not r["text"].strip(): return "no text returned"
    return ""

def split_effort(spec):
    model, _, effort = spec.partition("@")
    return model, effort or None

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
    for r in rows: by[r["model"] + (f"@{r['effort']}" if r.get("effort") else "")].append(r)
    print(f"{'model':28s} {'runs':>5s} {'instr':>6s} {'quality':>8s} {'consist':>8s} {'p50 s':>6s} {'p95 s':>6s} {'tok out':>8s} {'reason':>7s} {'$/1k':>8s} {'errors':>6s} {'cut off':>7s}")
    cut_total = 0
    for m, rs in by.items():
        cut = [r for r in rs if r["notes"].startswith("truncated")]
        ok = [r for r in rs if not r["notes"].startswith(("error", "truncated"))]
        cut_total += len(cut)
        rate = lambda col: (lambda v: f"{100*sum(v)/len(v):.0f}%" if v else "-")([num(r[col]) for r in ok if num(r[col]) is not None])
        per_prompt = defaultdict(list)
        for r in ok:
            q = num(r["quality_pass"]); i = num(r["instructions_pass"])
            if q is not None and i is not None: per_prompt[r["id"]].append(q == 1 and i == 1)
        consist = f"{100*sum(all(v) for v in per_prompt.values())/len(per_prompt):.0f}%" if per_prompt else "-"
        lat = [num(r["latency_s"]) for r in ok if num(r["latency_s"]) is not None]
        tout = [num(r["output_tokens"]) for r in ok if num(r["output_tokens"]) is not None]
        think = [(num(r.get("reasoning_tokens")), num(r["output_tokens"])) for r in ok]
        think = [(a, b) for a, b in think if a is not None and b]
        reason = f"{100*sum(a for a, _ in think)/sum(b for _, b in think):.0f}%" if think else "-"
        costs = [num(r["cost_usd"]) for r in ok if num(r["cost_usd"]) is not None]
        print(f"{m:28s} {len(rs):5d} {rate('instructions_pass'):>6s} {rate('quality_pass'):>8s} {consist:>8s} "
              f"{pct(lat,.5):6.2f} {pct(lat,.95):6.2f} {sum(tout)/max(len(tout),1):8.0f} {reason:>7s} "
              f"{(1000*sum(costs)/len(costs)) if costs else float('nan'):8.2f} {len(rs)-len(ok)-len(cut):6d} {len(cut):7d}")
    print("consist = share of prompts that passed both checks on every trial")
    print("reason  = share of output tokens spent on reasoning, where the API reports it")
    if cut_total:
        print(f"WARNING: {cut_total} run(s) hit the output cap and are not in the rates, latency or cost above. "
              "Raise --max-tokens and run again before comparing.")

def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "--summarize": return summarize(a[1])
    opt = {"--trials": "1", "--max-tokens": "16000", "--out": "results.csv"}
    for k in opt:
        if k in a:
            i = a.index(k); opt[k] = a[i + 1]; del a[i:i + 2]
    trials, max_tokens, path = int(opt["--trials"]), int(opt["--max-tokens"]), opt["--out"]
    prompts = [json.loads(l) for l in open(a[0]) if l.strip()]
    models = a[1:]
    if not models: sys.exit(__doc__)
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY, or record outputs by hand in results.csv with the same columns.")
    unpriced = sorted({split_effort(m)[0] for m in models} - set(PRICES))
    if unpriced: print(f"No price set for {', '.join(unpriced)}: cost will be blank. Fill PRICES first.")
    cut = 0
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS); w.writeheader()
        for p in prompts:
            for spec in models:
                m, effort = split_effort(spec)
                for t in range(1, trials + 1):
                    row = {"id": p["id"], "model": m, "effort": effort or "", "trial": t}
                    try:
                        r = call_anthropic(m, p.get("system"), p["prompt"], max_tokens, effort)
                        why = note(r); cut += why.startswith("truncated")
                        rt = r["reasoning_tokens"]
                        row.update(input_tokens=r["input_tokens"], output_tokens=r["output_tokens"],
                                   reasoning_tokens="" if rt is None else rt, latency_s=round(r["latency_s"], 2),
                                   cost_usd=cost(m, r["input_tokens"], r["output_tokens"]),
                                   stop_reason=r["stop_reason"], output=r["text"], notes=why)
                    except Exception as e:
                        row["notes"] = f"error: {e}"
                    w.writerow(row)
    if cut: print(f"WARNING: {cut} run(s) hit the output cap of {max_tokens}. Raise --max-tokens and run again.")
    print(f"Wrote {path}. Fill instructions_pass and quality_pass (1/0), then run --summarize.")

if __name__ == "__main__":
    main()
