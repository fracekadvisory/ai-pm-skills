# Validating an LLM judge

## Label file
`labels.csv` with one row per output the human labeled:

```
id,split,human,judge
t-001,test,pass,pass
t-002,test,fail,pass
t-003,dev,pass,pass
```

- `split`: `fewshot`, `dev` or `test`. Examples used in the judge prompt are `fewshot` and never scored. Tune the judge prompt against `dev`. Score `test` once, at the end.
- `human` and `judge`: `pass` or `fail`.

## The two numbers
- **TPR** (true positive rate) = judge passes ÷ human passes. Low TPR means the judge fails good outputs.
- **TNR** (true negative rate) = judge fails ÷ human fails. Low TNR means the judge lets bad outputs through. This is the more common weakness and the more dangerous one for a release gate.

Raw agreement alone hides this: if 90% of outputs pass, a judge that passes everything has 90% agreement and a TNR of 0.

## Getting enough fails
TNR is only as reliable as the number of human-labeled fails. Aim for at least 20 to 30 fails in the test split. If real data has few, include outputs from older prompt versions or weaker models.

## Correcting the measured pass rate
When the judge then grades unlabeled outputs, its raw pass rate is biased by its own errors. With TPR and TNR from the test split:

```
true pass rate ≈ (observed pass rate + TNR - 1) / (TPR + TNR - 1)
```

Clip the result to 0..1. `scripts/judge_agreement.py labels.csv --observed 0.87` prints this correction. It is only meaningful when TPR + TNR is well above 1.

## When the numbers are poor
1. Read the disagreements on the dev split.
2. Tighten the failure definition, or split one judge into two narrower ones.
3. Swap few-shot examples for ones closer to the disagreements.
4. Re-measure on dev; touch the test split once more only when dev is good.
If it still does not hold, keep that category on human review.
