# IMMUNE · Recovery verification for tool-using agents

Independent final-year systems research

A database can save a change even if the tool that requested it never receives a reply. IMMUNE checks PostgreSQL directly to establish what happened.

The experiment covered ten scenarios in 200 controlled trials. In 80 trials, the test deliberately dropped the response after the database committed the write. A separate benchmark tests how the operations available to a controller affect its recovery decision. Testing with a live agent remains open.

## When recovery actions expire

A separate synthetic experiment asks whether a controller can still determine a valid recovery action before its probes or actions expire. Across 10,000 six-world instances, a solver that ignored deadlines found a strategy in 9,210 cases. Enforcing deadlines reduced that count to 7,622. An independent exhaustive search checked each instance.

Run `python immune_r0_falsification.py` with Python 3.10 or later. The script prints the counts and the first counterexample for each comparison. The fixed seed is 271126.

[Database trial counts](trial_counts.json) · [Synthetic experiment results](immune_r0_results.json)
