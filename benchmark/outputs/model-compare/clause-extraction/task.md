We extract 9 fields (party names, term, renewal, termination notice, liability cap, governing law, etc.) from commercial contracts into JSON. We tested three models on 30 contracts, 3 runs each. Results:
Model A (small): JSON valid 99%; field accuracy 91%; contracts where all 3 runs were fully correct 60%; p50 latency 2.1s, p95 4.0s; cost $0.9 per 1,000 contracts.
Model B (mid): JSON valid 100%; field accuracy 95%; all-3-runs-correct 77%; p50 3.8s, p95 6.5s; $4.1/1k.
Model C (large): JSON valid 100%; field accuracy 96%; all-3-runs-correct 80%; p50 9.5s, p95 21s; $19/1k.
Notes: A's errors are mostly liability cap (it often returns the per-incident cap instead of the aggregate cap). B and C errors are spread across fields. Volume 40,000 contracts/month, processed overnight; legal team reviews any contract where liability cap > $1M. Which model(s) should we use and how should we decide?
