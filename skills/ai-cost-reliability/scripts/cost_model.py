"""Unit economics for one AI action. See references/cost-model.md for the file format.

Usage: python cost_model.py model.json
"""
import json, sys

def billed_output(c):
    """Reasoning tokens are billed as output, even when their text is never returned."""
    return c["output_tokens"] + c.get("reasoning_tokens", 0)

def call_cost(c, batch_discount):
    tin = c["input_tokens"]
    cached = tin * c.get("cached_share", 0) if "price_cached_in" in c else 0
    fresh = tin - cached
    cost = (fresh * c["price_in"] + cached * c.get("price_cached_in", 0) + billed_output(c) * c["price_out"]) / 1e6
    if c.get("batch"): cost *= (1 - batch_discount)
    return cost * c.get("calls_per_action", 1) * (1 + c.get("retry_rate", 0))

def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    m = json.load(open(sys.argv[1]))
    bd = m.get("batch_discount", 0.5)
    print(f"Action: {m.get('action', '')}\n")
    print(f"{'call':16s} {'$/action':>10s} {'share':>6s}   {'without cache':>13s}")
    costs = {c["name"]: call_cost(c, bd) for c in m["calls"]}
    nocache = {c["name"]: call_cost({k: v for k, v in c.items() if k != "price_cached_in"}, bd) for c in m["calls"]}
    model_total = sum(costs.values())
    for n, v in costs.items():
        print(f"{n:16s} {v:10.5f} {100*v/model_total:5.0f}%   {nocache[n]:13.5f}")
    per_action = model_total + m.get("other_cost_per_action", 0)
    sr = m.get("success_rate", 1.0)
    print(f"\nCost per action            ${per_action:.5f}")
    print(f"Cost per successful task   ${per_action/sr:.5f}   (success rate {sr:.0%})")
    saved = sum(nocache.values()) - model_total
    if saved > 0: print(f"Caching saves              ${saved:.5f} per action ({100*saved/sum(nocache.values()):.0f}% of model cost)")
    noreason = sum(call_cost({**c, "reasoning_tokens": 0}, bd) for c in m["calls"])
    if model_total > noreason:
        print(f"Reasoning costs            ${model_total-noreason:.5f} per action ({100*(model_total-noreason)/model_total:.0f}% of model cost)")
    price = m.get("plan_price_per_month")
    print()
    for label, n in m.get("actions_per_month", {}).items():
        monthly = per_action * n
        line = f"{label:8s} {n:6d} actions/month  cost ${monthly:8.2f}"
        if price:
            margin = (price - monthly) / price
            line += f"   margin {margin:6.1%}" + ("   <-- loses money" if monthly > price else "")
        print(line)
    if price:
        print(f"\nBreak-even usage: {int(price / per_action)} actions per month at ${price}/month")

if __name__ == "__main__":
    main()
