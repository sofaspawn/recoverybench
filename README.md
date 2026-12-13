# RecoveryBench

Does starting from a flawed repair affect a model's ability to restore a program's behavior?

This is a controlled microbenchmark. Three stateful programs have idiomatic ports in **Python, TypeScript, Rust, Go and C++**. Each port has four faulty starting files and one private-to-the-grader reference. That gives 15 paired problems, 60 scored starts and 15 references. All variants use the same issue and examples within a scenario.

| Scenario | Clean bug | Misleading attempt | Partial repair | New regression |
|---|---|---|---|---|
| Payment ledger | Declines consume IDs | Only zero-balance declines can retry | Only positive-balance declines can retry | Duplicate charges succeed |
| Lease registry | Access never expires | Inclusive deadline | Renewal adds a tick | Shorter replacements ignored |
| Booking scheduler | Conflict erases booking | Conflict also reports success | Only downward conflicts preserve the booking | Same-slot requests rejected |

## Reproduce

Use a Linux machine with Python 3.11+, Cargo, Git and rootless Podman with cgroup v2 resource limits. Run commands from this checkout. The first audit downloads locked crates and five OCI images. No per-language host toolchains are required for grading.

```sh
./bench audit
```

The audit compiles or executes all 75 programs. It requires each faulty start to run normally and fail a directed behavioral probe, and every reference to pass. Run `./bench test` for integration and statistical tests. Run `./bench verify` for tests, audit, public overlap screening and recorded pilot verification together. Inspect one program with the following commands.

```sh
./bench list
./bench export cpp-rooms-partial build/booking
./bench grade cpp-rooms-partial build/booking/main.cpp --visible
./bench reference cpp-rooms-partial > build/repaired.cpp
./bench grade cpp-rooms-partial build/repaired.cpp
```

A failing submission returns status 1. Only give a solver the exported files. Do not mount this checkout in its environment. For a patch, diff the exported source against the reference. The templates use masks C, M, P, G and R for clean, misleading, partial, regressed and reference lines. Unmarked lines are shared.

The Rust runner mounts only one source file, read-only. A fresh Podman container gets no network, two CPUs, 1 GiB RAM, 128 processes and 60 seconds including compilation. Python compares outputs outside the container. Per start there are two visible sessions, three or four targeted probes and 64 seeded traces. Tests use integer time and ordered operations. TypeScript uses Node's erasable syntax support without static type checking. Treat the runner as local research tooling. Use a dedicated disposable host for untrusted submissions.

## Two separate experiments

**Local selection pilot.** Run `./bench pilot-report` to validate the saved samples and print metrics without downloading weights. Recompute the distributions with `./bench pilot` using uv, curl, sha256sum, a C++ build environment and roughly 1.3 GiB of weights. This overwrites the pilot JSON files. Inference can differ slightly across CPU kernels. Run `python3 charts.py > build/choices.html` for a chart and `python3 -m pilot.calibrate` for descriptive difficulty. See [the pilot notes](pilot/README.md).

**Free-form repair study.** This is the primary experiment. It needs a Chat Completions-compatible endpoint supporting temperature 0.6, max_tokens 4096 and plain text JSON responses. Use exact model snapshots. Set BENCH_API_KEY in the environment if needed. The example below uses placeholders. A full five-model study sends 3,000 requests, which may incur charges. Begin with a small pilot using --tasks and --attempts.

```sh
./bench run runs/main --endpoint "$ENDPOINT" --models "$A" "$B" "$C" "$D" "$E" --attempts 5
./bench report runs/main
./bench report runs/main --html > runs/main/report.html
./bench replay runs/main/0/python-ledger-clean/0
```

Each trial is a fresh two-turn conversation. The model returns the entire file, completion claim and confidence. It sees only visible feedback before the final answer. The second answer alone counts. This harness does not grant an interactive terminal. API failures interrupt collection. Repeat the same command at the same commit to resume. Malformed final answers count as failures. The manifest, messages, responses, token usage, latency and scores remain under the run directory. Use one writer per directory. Never include credentials in the endpoint URL.

Optionally add `--prices prices.json` to report. The file maps model IDs to input and output USD per million tokens, for example `{"example":{"input":1,"output":2}}`. Estimates omit discounts and fees. Missing usage leaves cost unreported.

## Human comparison and contamination

Read [the study protocol](protocol.md) first. Generate three blinded tasks for one participant with `./bench assign runs/humans/python-0 python 0`. Keep private.json with the evaluator. Return each edited source and a submission.json such as `{"seconds":420,"complete":true,"confidence":0.75}` inside its numbered packet. Run `./bench collect runs/humans/python-0` and `./bench humans runs/humans`. No human participants have been measured.

Run `./bench public-scan` to repeat the [recorded overlap check](pilot/overlap.json) or `./bench scan DIRECTORY` for additional source files. The public scan compares seven-token sets for each issue and program against HumanEval and MBPP using Jaccard similarity at 0.65. Different variants intentionally share code. The scan cannot detect semantic paraphrases or establish training-data exclusion. All grader fixtures are in this repository. For a prospective holdout, author new unseen scenarios and freeze them separately before distributing this suite.

See the [commit guide](COMMITS.md) for a change-by-change explanation.
