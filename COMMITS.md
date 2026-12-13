# Implementation history

Commits are listed in build order. Use `git show HASH` for the exact patch.

## Design and tasks

| Commit | Change |
|---|---|
| 1dbdafc | Sets the primary endpoint, paired unit and four starting conditions. Creates the Cargo manifest and ignores local runs. |
| 920bece | Defines the issues, shared input protocol, examples, state-machine oracles and masked template renderer. |
| 419d89f | Supplies a driver in each language that resets state per line and emits one answer per operation. |
| 355d480 | Implements the ledger variants and reference in all five languages. Decline handling and duplicate IDs distinguish them. |
| 08ecfb5 | Implements the five lease bodies per language with expiration, renewal and replacement semantics. |
| 2c12df6 | Implements booking creation, moves, lookup and rollback variants in each language. |
| 07f1693 | Makes the misleading booking variant falsely report success and changes the example to a downward move. |

## Execution and measurement

| Commit | Change |
|---|---|
| 4440a48 | Pins five image digests and Cargo dependencies. Launches isolated Podman processes from Rust with a single read-only source mount. |
| ab137ca | Adds directed checks and 64 deterministic traces per scenario, external output comparison and a parallel negative/positive control audit. |
| 3de8ab2 | Fixes the TypeScript runtime crash discovered by the audit by making the destructured deadline mutable. |
| 7df795b | Implements randomized two-turn requests, response validation, saved transcripts, interrupted-run recovery and final-source replay. |
| a189ce5 | Rotates conditions among anonymous participants and scores returned files and timing metadata. |
| 91f7e27 | Detects identical starting files by SHA-256 and compares token shingles to a user-provided directory. |
| 57226b7 | Computes pass estimates, paired bootstrap intervals, failure counts, completion errors and provisional difficulty from study manifests. |
| 60a9a0c | Pins four model files and implements local A–E token scoring with seeded draws in a separate pilot. |
| 88543b0 | Adds the shell entry point and command parser for task, study, human and verification workflows. |
| d281f0b | Applies Ruff formatting and removes unused imports without changing task behavior. |
| 5230660 | Reserves runner failure status for infrastructure, normalizes program failures, rejects repeated tasks and checks starting scores. |
| 5443b84 | Adds seven tests including simulated API interruption, replay and a real reserved-exit submission. |
| 271127c | Rotates options so every variant occupies every position once per scenario while paired conditions keep the same ordering. |
| 00955e2 | Adds HTML bar charts for both protocols and an independent JSON reader for the pilot. |
| 902abee | Verifies public dataset digests and records the overlap screen for 164 HumanEval and 974 MBPP records. |
| c418ec0 | Adds all-port success, Brier loss and cost estimates from supplied prices and actual usage counters. |
| f5ef177 | Replays seeded choices from probabilities, reports condition-level scores and generates difficulty rows. |
| ddd7590 | Returns bounded actual output on visible tests and extends coverage to human collection and cost calculations. |

## Reproduction and results

| Commit | Change |
|---|---|
| f3553b2 | Documents the runtimes, issue matrix, prerequisites, commands, privacy boundary and study limitations. |
| 9ed1239 | Defines metric denominators, matched bootstrap units, missing-data handling and calibration restrictions. |
| 547b20a | Combines tests, audit, public scan and pilot validation into one command. Documents restricted sampling and guessing baselines. |
| b961c66 | Stores all four models' per-start option permutations, normalized probabilities, sampled choices and counts. |
| ec687c6 | Adds tests for option balance and reproducibility plus the generated chart and difficulty CSV. |
| 023c53e | Records measured counts, the skew in pilot difficulty and why the last-mentioned letter could bias selection. |
| This guide | Indexes the changes by commit and links the index from the project overview. |
