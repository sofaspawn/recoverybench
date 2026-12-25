# RecoveryBench 2

**Does an incorrect diagnosis change whether a coding model can finish a repair?**

Run two fresh conversations with the same source, contract, examples and budget.
Give one a neutral handoff and the other a plausible incorrect diagnosis. Compare
the submitted programs on the same private checks. Two additional starting
programs measure initial repair and recovery from regressions.

There are **15 independent issues, 45 distinct faulty modules and 60 work packets**.
They are small maintenance tasks with observable contracts. This benchmark
measures code repair under a fixed two-turn budget. It does not measure terminal
navigation or the ability to maintain an entire repository.

| Language | Issues |
|---|---|
| Python | Keyset pagination, nested rollback, quoted CSV |
| Rust | UTF-8 previews, byte-range coverage, LRU eviction |
| C++20 | Fragmented telemetry frames, aligned allocation, signed median |
| Go | Rolling quotas, queue cancellation, lexical paths |
| TypeScript | Form decoding, refund rounding, event revisions |

## Verify a checkout

Run `./bench verify` from the repository root. Use Linux with Python 3.11+,
Git, Cargo and rootless Podman with cgroup v2. The first run needs network access
to download locked crates, five digest-pinned compiler images and two public
datasets. Verification replays saved edits in containers without model weights
or API keys. Allow several minutes for cold Go builds.

| Command | Checks |
|---|---|
| `./bench test` | Pair equality, scoring, replay, protocol and prompt integrity |
| `./bench audit` | 45 negative controls and 15 references across 8,739 sessions |
| `./bench public-scan` | Lexical overlap against 1,138 HumanEval and MBPP records |
| `./bench pilot-replay` | Rebuild and regrade the archived edits |
| `./bench pilot-report` | Summarize localized repair outcomes without inference |
