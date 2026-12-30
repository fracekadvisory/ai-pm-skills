"""Run each skill script on fixtures and check the numbers. Run: python tests/test_scripts.py"""
import csv, os, pathlib, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parent.parent
F = R / "tests" / "fixtures"
def run(*a, env=None):
    return subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True, cwd=R, env=env).stdout
checks = [
    ("eval-suite run_evals", run(R/"skills/eval-suite/scripts/run_evals.py", R/"skills/eval-suite/cases.example.yaml", F/"outputs.json"),
     ["common             1/2", "should_escalate    1/1", "billing-refund-1 (trial 2): contains 'guarantee'"]),
    ("eval-suite judge_agreement", run(R/"skills/eval-suite/scripts/judge_agreement.py", F/"labels.csv", "--observed", "0.87"),
     ["TPR 0.95   TNR 0.68", "corrected estimate 0.87"]),
    ("context-rag-debug retrieval_metrics", run(R/"skills/context-rag-debug/scripts/retrieval_metrics.py", F/"retrieval.jsonl", "--k", "5"),
     ["ALL               4       0.62   0.75   0.58", "Gold source not in top 5: q4"]),
    ("ai-cost-reliability cost_model", run(R/"skills/ai-cost-reliability/scripts/cost_model.py", F/"cost_model.json"),
     ["Cost per action            $0.01592", "Cost per successful task   $0.01873", "Break-even usage: 3077"]),
    # 800 reasoning tokens x $15/M x 1.05 retries = $0.0126 on top of $0.01592.
    ("ai-cost-reliability reasoning tokens", run(R/"skills/ai-cost-reliability/scripts/cost_model.py", F/"cost_model_reasoning.json"),
     ["Cost per action            $0.02852", "Reasoning costs            $0.01260 per action (45% of model cost)"]),
    ("model-compare summary", run(R/"skills/model-compare/scripts/compare.py", "--summarize", F/"compare_results.csv"),
     ["model-a@low ", "model-a@high", "WARNING: 1 run(s) hit the output cap"]),
    ("model-compare reads v1.6 results", run(R/"skills/model-compare/scripts/compare.py", "--summarize", F/"compare_results_v16.csv"),
     ["1   100%     100%     100%   1.00   1.00      400       -"]),
]
# compare.py end to end against a stub API that rejects sampling settings and bills reasoning as output.
def compare(*a):
    with tempfile.TemporaryDirectory() as t:
        path = pathlib.Path(t) / "r.csv"
        env = {**os.environ, "PYTHONPATH": str(F / "stub_api"), "ANTHROPIC_API_KEY": "test"}
        out = run(R/"skills/model-compare/scripts/compare.py", F/"compare_prompts.jsonl", "--out", path, *a, env=env)
        rows = [f"{r['id']} {r['model']} {r['effort'] or 'default'} out={r['output_tokens']} "
                f"reasoning={r['reasoning_tokens']} {r['stop_reason']} [{r['notes']}]" for r in csv.DictReader(open(path))]
    return out + "\n".join(rows)
checks += [
    ("model-compare effort levels", compare("model-a@low", "model-a"),
     ["p1 model-a low out=500 reasoning=200 end_turn []", "p1 model-a default out=1500 reasoning=1200 end_turn []",
      "p2 model-a low out=200 reasoning=200 refusal [refusal]"]),
    ("model-compare flags cut-off answers", compare("--max-tokens", "1024", "model-a"),
     ["WARNING: 1 run(s) hit the output cap of 1024", "p1 model-a default out=1024 reasoning=1024 max_tokens [truncated: max_tokens]"]),
    ("model-compare records errors and trials", compare("--trials", "2", "model-down"), ["[error: 503 overloaded]"]),
]
# The cost worked example must show exactly what the script produces.
ex = (R / "skills/ai-cost-reliability/references/example.md").read_text()
for fx in ("example_baseline.json", "example_optimized.json"):
    out = run(R/"skills/ai-cost-reliability/scripts/cost_model.py", F/fx)
    lines = [l for l in out.splitlines() if l.startswith(("Cost per action", "Cost per successful", "typical", "heavy"))]
    checks.append((f"cost example matches script ({fx})", ex, lines))

D = R / "skills"
ev = run(D/"discovery-loop/scripts/evidence.py", D/"discovery-loop/evidence.example.jsonl")
checks += [
    ("discovery-loop evidence (example ledger)", ev, ["Ledger: 60 lines", "Coverage: 5 of 5 questions answered", "Errors (0)"]),
    ("discovery-loop evidence (broken ledger)", run(D/"discovery-loop/scripts/evidence.py", F/"ledger_broken.jsonl"),
     ["S-12: duplicates S-03", "F-14: simulated feedback must be strength A", "I-02: an insight needs two",
      "D-04: refers to unknown id I-09", "D-05: rests only on simulated feedback"]),
    ("feedback-synthesis theme_scores", run(D/"feedback-synthesis/scripts/theme_scores.py", F/"feedback_coded.csv"),
     ["eligibility-check         33   2.5   81.0", "8 of 14 items (57%) from one account (W-17)"]),
    ("saas-product-teardown teardown_map", run(D/"saas-product-teardown/scripts/teardown_map.py", F/"crawl_loopback.json"),
     ["Screens: 29   sections: 9   behind a higher plan: 12", "J1     9     13      3   3m40s"]),
    ("prototype-review sim_calibration", run(D/"prototype-review/scripts/sim_calibration.py", F/"sim_issues.csv"),
     ["Real issues the panel caught: 3 of 6 (50%)", "domain: 0 of 3 (0%)", "false alarms: 1 of 4 (25%)"]),
    ("market-sizing sizing", run(D/"market-sizing/scripts/sizing.py", D/"market-sizing/sizing.example.json"),
     ["$121k-$495k", "= $32k a year"]),
    ("gtm-readiness readiness", run(D/"gtm-readiness/scripts/readiness.py", D/"gtm-readiness/readiness.example.json"),
     ["Overall                                19                          61%", "Verdict: NOT READY"]),
    ("discovery-hub hub_plan", run(D/"discovery-hub/scripts/hub_plan.py", D/"discovery-loop/evidence.example.jsonl",
     "--tasks", D/"ai-prd/tasks.example.json", "--tracker", "linear"),
     ["12 tasks in Linear, 9 with an eval gate", "Plan: 11 databases, 60 rows, 75 relation links, 12 tasks"]),
]
# Worked examples that quote script output must match the scripts exactly.
for slug, out in (("discovery-loop", ev),
                  ("market-sizing", run(D/"market-sizing/scripts/sizing.py", D/"market-sizing/sizing.example.json")),
                  ("gtm-readiness", run(D/"gtm-readiness/scripts/readiness.py", D/"gtm-readiness/readiness.example.json"))):
    ex = (D / slug / "references/example.md").read_text()
    lines = [l for l in out.splitlines() if l.strip() and ("$" in l or "%" in l or l.startswith(("D-0", "J", "-")))][:8]
    checks.append((f"{slug} example matches script", ex, lines))
bad = 0
for name, out, wants in checks:
    miss = [w for w in wants if w not in out]
    print(("FAIL " if miss else "ok   ") + name + (f"  missing: {miss}\n{out}" if miss else ""))
    bad += bool(miss)
sys.exit(bad)
