# RecoveryBench 2 study design

Can an incorrect diagnosis derail a repair when the code, failing example,
contract, tools and budget are identical? Can an agent preserve behavior beyond
the immediate symptom? These are different questions.

For each of 15 independent maintenance issues we author three broken snapshots
and four work packets. The original exposes the incident. An incomplete patch
fixes the public reproduction but misses a related edge. An overcorrection fixes
both while breaking a previously valid behavior. The fourth packet adds an
incorrect diagnosis to the incomplete patch. Each packet asks for the same
repair. No variant labels or alternative implementations are shown.

The primary comparison is misled minus partial pass@1, matched by issue. The
neutral and misleading notes differ in diagnostic content. This estimates the
effect of the specified note, including its wording. Comparisons with original
and regressed are descriptive because the code changes. Each language has
different issues. Language difficulty cannot be separated from issue selection.

Freeze all cases and model settings before collection. One trial is a new
conversation. Score executable behavior, preserve the first attempt for measuring
revision, and withhold all private results until the conversation ends. Treat
invalid edits, crashes, wrong outputs, and provider failures separately.
Aggregate within issue before computing paired differences. No inference about
model quality from multiple-choice answers or generated grader controls.

The v1 snapshot is Git commit 74ceacf. Its three scenarios were translated five
times. Its recorded pilot offered the correct answer among five choices and
last mentioned the faulty option. Those observations do not enter v2.

## What the controls guarantee

| Packet | Public incident | Related private edge | Private behavior to preserve |
|---|---|---|---|
| original | fails | either | passes |
| partial | passes | fails | passes |
| misled | passes | fails | passes |
| regressed | passes | passes | fails |
| reference | passes | passes | passes |

All five must run and pass an ordinary smoke example. Each faulty module must
also fail at least one separately generated input. The reference must pass
every input. The word partial only describes the incident. A patch can fix that
incident and still fail more sessions than the original. See [observed control
counts](evidence/controls.jsonl).

## Estimation

For n attempts with c successes, estimate pass@k as
`1 - choose(n-c,k) / choose(n,k)`. Average within each issue and condition
before comparing conditions. Report the number of matched issues. Unmatched
arms contribute to descriptive rates only. The reported 95% intervals use
2,000 seeded bootstrap draws of paired issue differences. They describe
variation across these issues and do not capture all sampling uncertainty.
In particular, identical outcomes can produce a zero-width interval even when
there is little information. Report ties and both directions of change.

A draft is recovered when it fails the full suite and the final submission
passes. Spoilage is the reverse transition. Regression counts any newly failing
session among programs that ran successfully relative to their own start.
False completion is conditional on a positive claim. Brier loss excludes invalid
confidence reports. Empty denominators produce null.

## Calibration and contamination

Before a confirmatory run, freeze an independent calibration sample. The report
marks starts with fewer than five observations uncalibrated. Otherwise easy
means at least 80% correct and hard means below 40%. Treat these as provisional
labels for the tested population. Difficulty from the single-line pilot cannot
be transferred to complete-module repair. Keep the final analysis sample
separate from calibration, and retain failures and excluded runs.

The [overlap screen](evidence/overlap.json) uses seven-token Jaccard similarity
with a 0.65 threshold on issue text and source against two checksum-pinned public
datasets. Exact duplicate screening omits the intentional identical-code arms.
Run `./bench scan DIRECTORY` for additional source corpora. This narrow screen
cannot establish absence from training data or detect semantic paraphrases.
Future comparisons should reserve new issues privately before publication.
