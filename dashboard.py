"""Render the static dashboard from graded transcripts and public task packets."""
import json
from pilot.archive import load, paths
from pilot.local import SITES, site
from suite import ROOT, issue, packet, source, tasks

DOCS = ROOT / "docs"
NAMES = {
    "feed": "Keyset pagination", "savepoints": "Nested rollback", "records": "Quoted CSV",
    "preview": "UTF-8 previews", "coverage": "Byte-range coverage", "recency": "LRU eviction",
    "frames": "Fragmented frames", "blocks": "Aligned allocation", "median": "Signed median",
    "limiter": "Rolling quotas", "queue": "Queue cancellation", "paths": "Lexical paths",
    "forms": "Form decoding", "refunds": "Refund rounding", "revisions": "Event revisions",
}


def catalog():
    for task in tasks():
        if not task.endswith("-partial"):
            continue
        prefix = task.removesuffix("-partial")
        lang, name, _ = task.split("-")
        spec = issue(task)
        yield dict(id=prefix, lang=lang, name=NAMES[name], contract=spec.contract,
                   examples=packet(task)["examples.txt"], note=spec.diagnosis,
                   starts={s:source(f"{prefix}-{s}") for s in ("original","partial","regressed")},
                   original=site(task).strip() if prefix in SITES else None)


def snapshot():
    models = []
    for path in paths():
        model = path.stem.lower().removesuffix("-instruct-q4_k_m")
        name = model.replace("qwen2.5-coder-", "Qwen2.5-Coder ").replace(
            "qwen2.5-", "Qwen2.5 ").replace("smollm2-", "SmolLM2 ")
        rows = [[r["task"], r["seed"], r["text"], r["outcome"]] for r in load(path)]
        models.append(dict(name=name[:-1]+name[-1].upper(), rows=rows))
    return dict(issues=list(catalog()), models=models, neutral=packet("python-feed-partial")["handoff.txt"].strip())


def data_script():
    raw = json.dumps(snapshot(), ensure_ascii=False, separators=(",", ":"))
    return "const study = " + raw.replace("<", "\\u003c") + ";\n"


def bundle():
    html = (DOCS/"index.html").read_text()
    for tag, name in (("style","style.css"),("script","data.js"),("script","app.js")):
        link = f'<script src="{name}"></script>' if tag=="script" else f'<link rel="stylesheet" href="{name}">'
        html = html.replace(link, f"<{tag}>{(DOCS/name).read_text()}</{tag}>")
    return html.replace('<img src="wordmark.svg" alt="RecoveryBench">', (DOCS/"wordmark.svg").read_text())


if __name__ == "__main__":
    (DOCS/"data.js").write_text(data_script())
    output = ROOT/"build"/"recoverybench.html"
    output.parent.mkdir(exist_ok=True)
    output.write_text(bundle())
    print(output)
