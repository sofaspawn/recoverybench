from html import escape
import json
from pathlib import Path
from statistics import mean

from analysis import pass_at
from suite import ROOT, tasks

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
        html.append(
            "<b>Local patch selection · 60 starts per model</b>"
            "<p>Five samples from A–E per start. Uniform guesses average 20% at one draw "
            "and 67.2% at five. Writing a repair is a separate evaluation.</p>"
        )
    else:
        html.append("<b>Free-form repair · exact behavioral pass rates</b>")
    for name, scores in results.items():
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
    for url in (ROOT / "pilot/models.txt").read_text().splitlines():
        path = ROOT / "pilot" / (Path(url).stem + ".json")
        rows = json.loads(path.read_text())
        if [row["task"] for row in rows] != tasks():
            raise ValueError(f"Incomplete pilot file {path}")
        scores = {
            f"pass@{k}": mean(pass_at(5, r["successes"], k) for r in rows)
            for k in (1, 5)
        }
        scores["current_choice_rate"] = mean(
            r["draws"].count(r["task"].split("-")[-1]) / 5 for r in rows
        )
        results[url.split("/")[1].removesuffix("-GGUF")] = scores
    return results


if __name__ == "__main__":
    print(chart(pilot_report(), True))
