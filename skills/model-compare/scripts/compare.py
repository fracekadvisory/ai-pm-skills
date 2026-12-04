"""Run the same prompts against several models and record tokens, latency and cost.

Usage:
  python compare.py prompts.jsonl claude-model-a claude-model-b
prompts.jsonl: one JSON object per line: {"id": "...", "system": "...", "prompt": "..."}
Prices are per million tokens. Update them before use: they change.
"""
import csv, json, os, sys, time

PRICES = {  # model: (input $/M tokens, output $/M tokens)  -- fill in current prices
}

def call_anthropic(model, system, prompt, max_tokens=1024):
    import anthropic
    client = anthropic.Anthropic()
    t0 = time.time()
    r = client.messages.create(model=model, max_tokens=max_tokens, system=system or "", messages=[{"role": "user", "content": prompt}])
    dt = time.time() - t0
    text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    return text, r.usage.input_tokens, r.usage.output_tokens, dt

def cost(model, tin, tout):
    if model not in PRICES: return ""
    pi, po = PRICES[model]
    return round(tin / 1e6 * pi + tout / 1e6 * po, 6)

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    prompts = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
    models = sys.argv[2:]
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY, or record outputs by hand in results.csv.")
    with open("results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "model", "input_tokens", "output_tokens", "latency_s", "cost_usd", "output", "instructions_pass", "quality_1to5", "notes"])
        for p in prompts:
            for m in models:
                try:
                    out, tin, tout, dt = call_anthropic(m, p.get("system"), p["prompt"])
                    w.writerow([p["id"], m, tin, tout, round(dt, 2), cost(m, tin, tout), out, "", "", ""])
                except Exception as e:
                    w.writerow([p["id"], m, "", "", "", "", "", "", "", f"error: {e}"])
    print("Wrote results.csv. Score instructions_pass and quality_1to5, then summarize per model.")

if __name__ == "__main__":
    main()
