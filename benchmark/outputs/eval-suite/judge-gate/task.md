We want to use an LLM judge to gate releases of our insurance-claims summarizer. Our claims lead labeled 40 summaries; judge results on them:
Human PASS & judge PASS: 24. Human PASS & judge FAIL: 2. Human FAIL & judge PASS: 6. Human FAIL & judge FAIL: 8.
The judge's pass rate on last week's 2,000 unlabeled summaries was 78%. Can we use this judge as a release gate? What is our real pass rate likely to be? What should we do next?
