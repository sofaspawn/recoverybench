# Running RecoveryBench

## Use your ChatGPT account

Run `codex login status` and confirm it says ChatGPT. Use `codex login` if
needed. The subscription route uses [Codex CLI](https://developers.openai.com/codex/noninteractive/).
It consumes [plan usage](https://developers.openai.com/codex/pricing/). Check
your remaining allowance with `/status` and review extra credit settings first.

```sh
./bench codex runs/demo
./bench report runs/demo
```

The demo sends both feed handoffs, one trial each, for four CLI calls. Repeat
the same command to resume. Use a separate folder for `--scope pairs` (60 calls)
or `--scope all` (120 calls). Multiply by `--attempts` for repeated trials.
For a study, pass `--model` with a model available to your account. Otherwise
the CLI selects its default. Do not pool CLI and API scores. The CLI supplies
its own instructions and generation settings, with an ephemeral process per
turn and visible conversation history carried into the second prompt.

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

## Try one repair

```sh
./bench export python-feed-partial build/feed
./bench grade python-feed-partial build/feed/module.py --visible
./bench grade python-feed-partial build/feed/module.py
```

The second command passes. The third returns status 1 because an event ID can
decrease when its timestamp increases. Edit the module and rerun the third command.
To inspect a known-good solution, use `./bench reference python-feed-partial`.
Use a new folder for each export. Drivers insert the editable code at MODULE.

Only send the exported files to a solver. The entire source tree contains
answers and private tests. The runner mounts a single source file read-only,
disables networking and limits time, processes, CPUs and memory. It compares
output on the host. Use a disposable worker for untrusted code. TypeScript runs
with Node's erasable syntax support without static type checking.

## Run a free-form study

Use a Chat Completions-compatible endpoint supporting temperature 0.6, a
4,096-token output cap and plain JSON replies. Supply exact snapshot IDs and
put any API key in BENCH_API_KEY. Use an endpoint URL without secrets. The
following command uses shell variables and sends up to 3,000 requests for five
models. Check provider prices first. Limit a dry run with
`--attempts 1 --tasks python-feed-partial python-feed-misled`.

```sh
./bench run runs/main --endpoint "$ENDPOINT" --models "$A" "$B" "$C" "$D" "$E" --attempts 5
./bench report runs/main
./bench report runs/main --html > runs/main/report.html
./bench replay runs/main/0/python-feed-partial/0
```

The runner shuffles trials, saves both replies and shares only the public test
results before revision. The final module determines pass@k. Both drafts are
graded privately to measure recovery. A provider failure interrupts collection.
Repeat the command on the same commit to resume. Use one writer per directory.
Malformed replies count as failed attempts. Optional `--prices prices.json` on
report accepts USD per million tokens, such as
`{"example-model":{"input":1,"output":2}}`. Cost estimates require provider usage.

See the [study design](DESIGN.md) for the paired estimator, confidence intervals,
calibration and contamination limits. The v1 multiple-choice experiment is
archived under [legacy](legacy/README.md). Use commit `74ceacf` for its original
commands. Its results are excluded from this version.

## Human baseline protocol

No developer results have been collected. Recruit consenting developers familiar
with their assigned language. Number participants from zero per language.
Use `./bench assign runs/humans/py0 python 0` for three blinded tasks. Each
block of four people covers all four conditions once per issue. Give out only
the numbered packet folders, one at a time. Keep private.json with the evaluator.

Allow an editor, compiler and examples for 20 minutes per task without AI help.
Return the edited module, even at timeout, and a submission.json such as
`{"seconds":420,"complete":true,"confidence":0.75}` in each folder. Run
`./bench collect runs/humans/py0` and `./bench humans runs/humans` to score and
aggregate. Report participant counts, task coverage, time and success separately
from model scores because the tools and time limits differ.

## Evidence so far

[The localized pilot](pilot/README.md) contains 250 generated edits and their
container outcomes. Four models solved no tasks. A fifth, larger model solved
11 of its 50 attempts across two issues. These floor effects leave the
primary research question open. The complete-module workflow has been smoke
tested with a real local model on both feed handoffs. The full frontier-model
study and developer baseline remain unmeasured.

For a commit-by-commit explanation use
`git log --reverse --format='%h %s' 74ceacf..HEAD`. Each subject describes the
change. Inspect its patch with `git show HASH`.
