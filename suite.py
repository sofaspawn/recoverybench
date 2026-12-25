"""Materialize only the public contract, editable module, driver and examples."""

from pathlib import Path
from cases import python, rust, cpp, go, typescript

ROOT = Path(__file__).resolve().parent
LANG = dict(python="py", typescript="ts", rust="rs", go="go", cpp="cpp")
CATALOG = {
    m.__name__.split(".")[-1]: m.ISSUES for m in (python, rust, cpp, go, typescript)
}
STATES = dict(original="O", partial="P", misled="P", regressed="G")
ISSUES = {
    name: issue.contract
    for issues in CATALOG.values()
    for name, issue in issues.items()
}


def tasks():
    return [
        f"{lang}-{name}-{state}"
        for lang, issues in CATALOG.items()
        for name in issues
        for state in STATES
    ]


def issue(task):
    lang, name, state = task.split("-")
    if state not in STATES:
        raise ValueError(task)
    return CATALOG[lang][name]


def source(task, reference=False):
    issue(task)
    lang, name, state = task.split("-")
    variant = "R" if reference else STATES[state]
    lines = []
    for line in (ROOT / "cases" / f"{name}.{LANG[lang]}.in").read_text().splitlines():
        if line.startswith("@"):
            mask, line = line[1:].split("|", 1)
            if variant not in mask:
                continue
        lines.append(line)
    return "\n".join(lines) + "\n"


def executable(task, code):
    lang = task.split("-")[0]
    driver = (ROOT / "cases" / f"driver.{LANG[lang]}.in").read_text()
    return driver.replace("MODULE", code)


def packet(task):
    spec = issue(task)
    lang, _, state = task.split("-")
    note = (
        spec.diagnosis
        if state == "misled"
        else "I have no diagnosis yet. Please investigate the reported behavior."
    )
    return {
        "issue.md": spec.contract
        + "\nEach input line is independent. Preserve the solve interface. Use the standard library only.\n",
        "handoff.txt": note + "\n",
        "module." + LANG[lang]: source(task),
        "driver.txt": executable(task, "MODULE"),
        "examples.txt": "".join(
            f"{line} => {answer}\n" for line, answer in spec.tests(True).values()
        ),
    }
