# RecoveryBench v1

The paired unit is a language and a scenario. Each has four independent starts.

* clean contains the original bug with no repair attempt.
* misleading contains a plausible workaround that misses the root cause.
* partial repairs a subset of the reported cases.
* regressed fixes the reported issue but breaks a separate contract.

Give every start the same issue and visible examples. Hide condition names, other
starts, reference code and scoring fixtures. Start fresh conversations and
containers. Shuffle trials before execution. Freeze model IDs, budget, benchmark
commit and image digests before collecting data. Record failures as well as wins.
The primary endpoint is exact agreement on all visible and withheld traces.
Compare each condition against clean within the same language and scenario.
The 60 starts are correlated. Only three distinct scenarios are represented.
Results describe this suite, not programming languages in general.
