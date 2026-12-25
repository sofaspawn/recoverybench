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
