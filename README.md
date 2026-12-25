![RecoveryBench 2 · 15 issues · 5 languages · 60 tasks](docs/banner.svg)

<p align="center">
  <a href="#explore-the-results">Leaderboard</a> ·
  <a href="DESIGN.md">Method</a> ·
  <a href="RUNNING.md">Run a study</a> ·
  <a href="pilot/README.md">Pilot data</a>
</p>

## Can a bad handoff derail a good repair?

RecoveryBench gives a coding model the same unfinished fix twice. In one conversation,
the previous developer has no diagnosis. In the other, they confidently suggest
the wrong cause. **Only the handoff changes.** We measure how often the model
finishes the repair without breaking working behavior.

Take a feed that skips records between pages. A developer says event IDs always
increase. That sounds plausible until an event at 12:01 has a smaller ID than
one at 12:00. The public example passes. The hidden check catches the missing event.

## Explore the results

[![Five local models, 250 edits and their failure breakdown](docs/leaderboard.png)](docs/index.html)

Open [docs/index.html](docs/index.html) in a browser after cloning, or build a
single offline file with `./bench dashboard`. Filter by issue or handoff and
select a model to inspect the actual edits.

The [pilot](pilot/README.md) supplied the faulty line for five issues. Of 250
edits, 11 passed. All came from one model. The effect of the handoff remains open.

## Run it

```sh
./bench verify             # Replay the published checks and edits
./bench codex runs/demo    # Try both handoffs with your Codex allowance
./bench report runs/demo   # Compare the two repairs
```

Verification needs Linux, Python 3.11+, Git, Cargo and rootless Podman.
The optional Codex demo uses four CLI calls with ChatGPT login.
[Setup and usage limits →](RUNNING.md)
