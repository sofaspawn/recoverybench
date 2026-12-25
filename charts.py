from html import escape
from collections import Counter
from pilot.archive import load, paths
from statistics import mean

from analysis import pass_at


STYLE = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<style>
body{font:14px/1.45 var(--font-sans,system-ui);margin:0;color:var(--foreground,inherit)}
p{margin:4px 0 14px}section{margin:12px 0 18px}
div{display:grid;grid-template-columns:55px 1fr 52px;gap:8px;align-items:center;margin:3px 0}
span{background:var(--secondary,#8882);height:12px;border-radius:3px}
i{display:block;background:var(--chart-1,#158575);height:100%;border-radius:3px}
div+div i{background:var(--chart-2,#6466c6)}
strong{font-variant-numeric:tabular-nums;text-align:right}
</style>"""


def chart(results, pilot=False):
    html = [STYLE]
    if pilot:
        html.append("<b>Localized repair pilot · 5 issues, 2 handoffs, 5 attempts</b>")
    else:
        html.append("<b>Free-form repair · exact behavioral pass rates</b>")
    for name, scores in results.items():
        if pilot:
            label = name.lower().removesuffix("-instruct-q4_k_m")
            html.append(f"<section><b>{escape(label)}</b> · "
                        f'pass@1 {scores["pass@1"]:.0%} · pass@5 {scores["pass@5"]:.0%}')
            html.append(outcome_bar(scores["outcomes"]) + "</section>")
            continue
        html.append(f"<section><b>{escape(name)}</b>")
        for key in ("pass@1", "pass@5"):
            if key in scores:
                value = scores[key]
                html.append(
                    f'<div>{key}<span><i style="width:{value:.4%}"></i></span>'
                    f"<strong>{value:.1%}</strong></div>"
                )
        html.append("</section>")
    return "\n".join(html)


def pilot_report():
    results = {}
    for path in paths():
        rows = load(path)
        wins = [
            sum(row["outcome"] == "pass" for row in rows[i : i + 5])
            for i in range(0, len(rows), 5)
        ]
        result = {f"pass@{k}": mean(pass_at(5, c, k) for c in wins) for k in (1, 5)}
        result["outcomes"] = dict(Counter(r["outcome"] for r in rows))
        result["misled_minus_partial"] = mean(wins[1::2]) / 5 - mean(wins[::2]) / 5
        results[path.stem] = result
    return results


def outcome_bar(counts):
    labels = [
        ("pass", "Passed", "var(--success,#168a68)"),
        ("hidden", "Private failure", "var(--chart-2,#2d86b0)"),
        ("visible", "Public failure", "var(--chart-3,#b2813c)"),
        ("unchanged", "Unchanged", "var(--chart-4,#8c65c4)"),
        ("execution", "Did not run", "var(--destructive,#bd4f56)"),
    ]
    parts, legend = [], []
    for key, name, color in labels:
        n = counts.get(key, 0)
        parts.append(f'<i style="flex:{n};background:{color};border-radius:0"></i>')
        legend.append(f'<small><b style="color:{color}">●</b> {name} {n}</small>')
    return ('<span style="display:flex;overflow:hidden;margin:5px 0">' +
            "".join(parts) + '</span>' + " &nbsp; ".join(legend))
