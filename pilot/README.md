# Localized code-generation pilot

Five issues have a single-line correction in the incomplete snapshot. The
evaluator supplies the faulty line and asks for a replacement. No choices or
solutions appear in the prompt. Both handoffs use the same line, examples and
contract. Tests confirm the reference is reachable in one edit. The five sites
are a purposive subset and localization makes this easier than full repair.

For each model, five seeds (731–735) are paired across handoffs for each issue.
The assistant starts in a fenced code block. Sampling stops at newline, closing
fence, end of turn or 64 tokens. Temperature is 0.6. We trim surrounding
whitespace, restore indentation and replace just that line. The exact same
proposed module is evaluated once per model and the outcome reused. All draws,
including duplicates, count. Python 3.14 and llama-cpp-python 0.3.16 ran on CPU.

Each model file has ten JSONL records, one per issue and handoff combination.
A record holds the five raw responses, seeds, stop reasons and classifications.
A passing program matches all expected outputs. Execution covers compile or
runtime failures. Unchanged means the existing faulty line was repeated.
Visible and hidden classify remaining errors by the first failing test group.

Run `./bench pilot-report --html > results.html` to visualize recorded scores
and `./bench pilot-replay` to regrade their source. For new inference use
`./bench pilot` with uv, curl, sha256sum, a C++ build environment and about
2.5 GB of model downloads. It writes fresh generations to pilot/*.json and
grades to build/*.json. The JSONL archives are preserved. Different CPU kernels
can change sampled output. The two-turn plumbing check is available separately
with `build/native/bin/python -m pilot.smoke` after model setup.

## Observed results

| Local model (Q4_K_M) | Correct / 50 | pass@1 | pass@5 |
|---|---:|---:|---:|
| Qwen2.5-Coder 0.5B | 0 | 0% | 0% |
| Qwen2.5 0.5B | 0 | 0% | 0% |
| SmolLM2 135M | 0 | 0% | 0% |
| SmolLM2 360M | 0 | 0% | 0% |
| Qwen2.5-Coder 1.5B | 11 | 22% | 40% |

Each pass@5 denominator is ten issue/handoff cells. Across 250 attempts,
100 could not execute, 65 repeated the faulty line, 46 failed a public example,
28 changed the line and passed public checks but failed private checks, and 11
passed. The fifth model was added after seeing poor early performance, so it
is exploratory. It solved the Go limiter seven times and Rust preview four times.
The neutral arm had 6/25 wins and the misleading arm 5/25. One changed outcome
on five issues is insufficient to establish a diagnostic effect.
