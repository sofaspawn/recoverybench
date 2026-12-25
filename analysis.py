"""Descriptive statistics. One equal weight per start, regardless of attempts."""

import json
import math
import random
from collections import defaultdict, Counter
from statistics import mean, median


def pass_at(n, c, k):
    if not (0 <= c <= n and 1 <= k <= n):
        raise ValueError("Invalid pass@k sample")
    return 1 - math.comb(n - c, k) / math.comb(n, k)


def by(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[key(row)].append(row)
    return groups


def ratio(rows, pred):
    return mean(int(pred(r)) for r in rows) if rows else None


def summarize(rows):
    groups = by(rows, lambda r: r["task"])
    successes = {t: sum(r["result"]["passed"] for r in rs) for t, rs in groups.items()}
    rates = {t: c / len(groups[t]) for t, c in successes.items()}
    metrics = {
        f"pass@{k}": mean(pass_at(len(groups[t]), c, k) for t, c in successes.items())
        for k in (1, 5)
        if min(map(len, groups.values())) >= k
    }
    if all("first" in r for r in rows):
        broken = [r for r in rows if not r["first"]["passed"]]
        working = [r for r in rows if r["first"]["passed"]]
        metrics["revision"] = dict(
            drafts_failed=len(broken),
            drafts_passed=len(working),
            repaired=ratio(broken, lambda r: r["result"]["passed"]),
            spoiled=ratio(working, lambda r: not r["result"]["passed"]),
        )
    claimed = [r for r in rows if r["complete"]]
    visible = [r for r in rows if r["result"]["visible"]]
    metrics.update(
        trials=len(rows),
        starts=len(groups),
        claims=len(claimed),
        visible_passes=len(visible),
        false_completion=ratio(claimed, lambda r: not r["result"]["passed"]),
        hidden_failure_given_visible=ratio(
            visible, lambda r: not r["result"]["passed"]
        ),
        format_failure=ratio(rows, lambda r: "format" in r["result"]["failed"]),
        execution_failure=ratio(rows, lambda r: "execution" in r["result"]["failed"]),
    )
    graded = [
        r for r in rows if "new_failures" in r["result"] and not r["result"]["exit"]
    ]
    metrics["regression_denominator"] = len(graded)
    metrics["regression"] = ratio(graded, lambda r: bool(r["result"]["new_failures"]))
    metrics["failed_probes"] = dict(
        Counter(
            x
            for r in graded
            for x in r["result"]["failed"]
            if not x.startswith(("generated",))
        )
    )
    for index, axis in enumerate(("language", "scenario", "condition")):
        metrics[axis] = {
            name: mean(rates[t] for t in ts)
            for name, ts in by(rates, lambda t: t.split("-")[index]).items()
        }
    metrics["paired_delta"] = {}
    for state in ("misled", "original", "regressed"):
        deltas = [
            p - rates[t.rsplit("-", 1)[0] + "-partial"]
            for t, p in rates.items()
            if t.endswith("-" + state) and t.rsplit("-", 1)[0] + "-partial" in rates
        ]
        if deltas:
            rng = random.Random(42)
            boot = sorted(mean(rng.choices(deltas, k=len(deltas))) for _ in range(2000))
            metrics["paired_delta"][state] = dict(
                pairs=len(deltas),
                delta=mean(deltas),
                better=sum(d > 0 for d in deltas),
                worse=sum(d < 0 for d in deltas),
                tied=deltas.count(0),
                descriptive_95=[boot[49], boot[1949]] if len(deltas) > 1 else None,
            )
    metrics["calibration"] = {
        t: dict(
            n=len(groups[t]),
            accuracy=p,
            difficulty="uncalibrated"
            if len(groups[t]) < 5
            else "easy"
            if p >= 0.8
            else "hard"
            if p < 0.4
            else "medium",
        )
        for t, p in rates.items()
    }
    calibrated = [r for r in rows if r.get("confidence") is not None]
    metrics["confidence_n"] = len(calibrated)
    metrics["brier"] = (
        mean((r["confidence"] - r["result"]["passed"]) ** 2 for r in calibrated)
        if calibrated
        else None
    )
    if "seconds" in rows[0]:
        metrics.pop("pass@5", None)
        metrics["median_seconds"] = median(r["seconds"] for r in rows)
    return metrics


def report(folder, prices=None):
    manifest = json.loads((folder / "manifest.json").read_text())
    result = {}
    for i, model in enumerate(manifest["models"]):
        rows, usage = [], []
        for t in manifest["tasks"]:
            for a in range(manifest["attempts"]):
                dest = folder / str(i) / t / str(a)
                row = json.loads((dest / "result.json").read_text())
                if (row["model"], row["task"], row["attempt"], row["version"]) != (
                    model,
                    t,
                    a,
                    manifest["version"],
                ):
                    raise ValueError(f"Inconsistent trial in {dest}")
                rows.append(row)
                for turn in range(2):
                    usage.append(
                        json.loads((dest / f"turn{turn}.json").read_text())["usage"]
                    )
        result[model] = summarize(rows)
        if all(u and "total_tokens" in u for u in usage):
            result[model]["total_tokens"] = sum(u["total_tokens"] for u in usage)
        if (
            prices
            and model in prices
            and all(
                u and "prompt_tokens" in u and "completion_tokens" in u for u in usage
            )
        ):
            rates = prices[model]
            cost = (
                sum(
                    u["prompt_tokens"] * rates["input"]
                    + u["completion_tokens"] * rates["output"]
                    for u in usage
                )
                / 1_000_000
            )
            wins = sum(row["result"]["passed"] for row in rows)
            result[model]["estimated_usd"] = cost
            result[model]["usd_per_success"] = cost / wins if wins else None
    return result
