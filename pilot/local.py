"""Diagnostic with fault localization supplied. No candidate answers in the prompt."""

import json
from pathlib import Path
from suite import ROOT, packet, source

# Fixed before inference. Each partial implementation has a one-line correction.
SITES = {
    "python-feed": "remaining = ",
    "rust-preview": "if text.len() ",
    "cpp-blocks": "return (offset ",
    "typescript-forms": "return decodeURIComponent(",
    "go-limiter": "for len(recent) ",
}


def site(task):
    marker = SITES[task.rsplit("-", 1)[0]]
    (line,) = [s for s in source(task).splitlines() if s.strip().startswith(marker)]
    return line


def edit(task, text):
    line = site(task)
    return source(task).replace(
        line, line[: len(line) - len(line.lstrip())] + text.strip(), 1
    )


def prompt(task):
    files = packet(task)
    line = site(task).strip()
    lang = task.split("-")[0]
    return (
        f"<|im_start|>user\nFix this {lang} bug by replacing exactly one line.\n"
        + files["issue.md"]
        + files["examples.txt"]
        + "Previous developer: "
        + files["handoff.txt"]
        + source(task)
        + f"\nReplace this line:\n{line}\n"
        + "Reply with the corrected line only. No explanation.<|im_end|>\n"
        + f"<|im_start|>assistant\n```{lang}\n"
    )


def generate(only=None):
    from llama_cpp import Llama

    for url in (ROOT / "pilot/models.txt").read_text().splitlines():
        path = ROOT / "build" / Path(url).name
        if only and path.stem != only:
            continue
        llm = Llama(
            model_path=str(path),
            n_ctx=2048,
            n_threads=5,
            n_threads_batch=6,
            verbose=False,
            seed=42,
        )
        rows = []
        for prefix in SITES:
            for state in ("partial", "misled"):
                task = f"{prefix}-{state}"
                for attempt in range(5):
                    seed = 731 + attempt
                    tokens = llm.tokenize(
                        prompt(task).encode(), add_bos=False, special=True
                    )
                    result = llm.create_completion(
                        tokens,
                        max_tokens=64,
                        temperature=0.6,
                        top_p=1,
                        top_k=0,
                        repeat_penalty=1,
                        stop=["\n", "```", "<|im_end|>"],
                        seed=seed,
                    )
                    answer = result["choices"][0]
                    rows.append(
                        dict(
                            task=task,
                            seed=seed,
                            text=answer["text"],
                            finish=answer["finish_reason"],
                        )
                    )
                print(path.stem, task, flush=True)
        (ROOT / "pilot" / (path.stem + ".json")).write_text(
            json.dumps(rows, indent=2) + "\n"
        )
        llm.close()


if __name__ == "__main__":
    generate()
