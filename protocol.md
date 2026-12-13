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

## Human pilot

Recruit consenting developers with recent experience in their assigned language.
Use anonymous consecutive IDs starting at zero within each language. Each block
of four participants covers all twelve starts once. Give each participant one
packet at a time, in numbered order, with no grader, solutions, model assistance
or other starts. Allow a local editor, compiler and visible examples. Stop at
20 minutes per task. Save the current file at timeout, including unchanged files.
Record elapsed seconds, claimed completion and confidence in submission.json.
Use the same hidden grader for humans and models. Publish sample counts, elapsed
times and accuracy separately, since tools and time budgets differ. Keep the
assignment metadata outside participant workspaces.

Before the main study, freeze a separate pilot and classify starts by observed
pilot pass rate (easy >=80%, hard <40%, medium otherwise). Show sample counts.
Below five observations label the start uncalibrated. Compare human time and
accuracy to these provisional bins. Avoid selecting tasks based on main results.
