"""Run each skill script on fixtures and check the numbers. Run: python tests/test_scripts.py"""
import pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parent.parent
F = R / "tests" / "fixtures"
def run(*a):
    return subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True, cwd=R).stdout
checks = [
    ("eval-suite run_evals", run(R/"skills/eval-suite/scripts/run_evals.py", R/"skills/eval-suite/cases.example.yaml", F/"outputs.json"),
     ["common             1/2", "should_escalate    1/1", "billing-refund-1 (trial 2): contains 'guarantee'"]),
    ("eval-suite judge_agreement", run(R/"skills/eval-suite/scripts/judge_agreement.py", F/"labels.csv", "--observed", "0.87"),
     ["TPR 0.95   TNR 0.68", "corrected estimate 0.87"]),
    ("context-rag-debug retrieval_metrics", run(R/"skills/context-rag-debug/scripts/retrieval_metrics.py", F/"retrieval.jsonl", "--k", "5"),
     ["ALL               4       0.62   0.75   0.58", "Gold source not in top 5: q4"]),
    ("ai-cost-reliability cost_model", run(R/"skills/ai-cost-reliability/scripts/cost_model.py", F/"cost_model.json"),
     ["Cost per action            $0.01592", "Cost per successful task   $0.01873", "Break-even usage: 3077"]),
]
# The cost worked example must show exactly what the script produces.
ex = (R / "skills/ai-cost-reliability/references/example.md").read_text()
for fx in ("example_baseline.json", "example_optimized.json"):
    out = run(R/"skills/ai-cost-reliability/scripts/cost_model.py", F/fx)
    lines = [l for l in out.splitlines() if l.startswith(("Cost per action", "Cost per successful", "typical", "heavy"))]
    checks.append((f"cost example matches script ({fx})", ex, lines))
bad = 0
for name, out, wants in checks:
    miss = [w for w in wants if w not in out]
    print(("FAIL " if miss else "ok   ") + name + (f"  missing: {miss}\n{out}" if miss else ""))
    bad += bool(miss)
sys.exit(bad)
