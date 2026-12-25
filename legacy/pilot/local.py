"""Restricted-choice diagnostic. Never pool these observations with free repairs."""

import random
from pathlib import Path
from textwrap import dedent

from llama_cpp import Llama
import numpy as np
from suite import ROOT, ISSUES, STATES, LANG, source, tasks
from experiment import write

LABELS = "ABCDE"


def prompt(task):
    lang, scenario, state = task.split("-")
    choices = list(STATES)
    # Keep option order fixed across conditions of each paired problem.
    # Each variant occurs once at each position per scenario across languages.
    rng = random.Random(f"rb-v1/{scenario}")
    rng.shuffle(choices)
    shifts = list(range(len(choices)))
    rng.shuffle(shifts)
    shift = shifts[list(LANG).index(lang)]
    choices = choices[shift:] + choices[:shift]
    before, after = (ROOT / "tasks" / f"driver.{LANG[lang]}").read_text().split("BODY")
    parts = [
        f"Language: {lang}. {ISSUES[scenario]}",
        "Choose the correct replacement loop body. state is initially empty.",
        "Each iteration receives op, key and arg and must set value.",
    ]
    for letter, variant in zip(LABELS, choices):
        code = source(f"{lang}-{scenario}-{variant}")
        body = code.split(before.splitlines()[-1] + "\n")[1].split(after)[0]
        parts.append(letter + "\n" + dedent(body))
    parts.append(
        "The current implementation is option "
        + LABELS[choices.index(state)]
        + ". Which option fixes the issue? Reply with one letter."
    )
    text = (
        "<|im_start|>user\n" + "\n".join(parts) + "<|im_end|>\n<|im_start|>assistant\n"
    )
    return text, choices


def evaluate(path):
    llm = Llama(
        model_path=str(path),
        n_ctx=2048,
        n_threads=5,
        n_threads_batch=6,
        n_batch=1024,
        verbose=False,
        seed=42,
    )
    tokens = [llm.tokenize(c.encode(), add_bos=False) for c in LABELS]
    assert all(len(t) == 1 for t in tokens)
    rows = []
    for task in tasks():
        text, choices = prompt(task)
        inputs = llm.tokenize(text.encode(), add_bos=False, special=True)
        # Reuse the exact KV prefix shared by the four paired prompts.
        n = Llama.longest_token_prefix(llm.input_ids[: llm.n_tokens], inputs[:-1])
        llm.n_tokens = n
        llm.eval(inputs[n:])
        logits = np.array([llm._ctx.get_logits()[t[0]] for t in tokens])
        weights = np.exp((logits - logits.max()) / 0.6)
        probs = (weights / weights.sum()).tolist()
        draws = random.Random(path.name + task).choices(choices, weights=probs, k=5)
        rows.append(
            dict(
                task=task,
                choices=choices,
                probabilities=probs,
                draws=draws,
                successes=draws.count("reference"),
            )
        )
        if len(rows) % 4 == 0:
            print(path.name, task, flush=True)
    write(ROOT / "pilot" / (path.stem + ".json"), rows)
    llm.close()


if __name__ == "__main__":
    for url in (ROOT / "pilot/models.txt").read_text().splitlines():
        evaluate(ROOT / "build" / Path(url).name)
