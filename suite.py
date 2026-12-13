"""Materialize a single blind work packet. Only this packet goes to the solver."""

from pathlib import Path
from itertools import product

ROOT = Path(__file__).resolve().parent
LANG = dict(python="py", typescript="ts", rust="rs", go="go", cpp="cpp")
STATES = dict(clean="C", misleading="M", partial="P", regressed="G", reference="R")
ISSUES = {
    "ledger": """Retries after insufficient funds sometimes disappear. Repair the payment ledger.
Start with balance 10. Operation 1 id amount attempts a debit. Apply each id only
once, on its first successful payment. Reject insufficient funds without consuming
the id. A retry can change amount. Operation 2 ignored amount credits the balance
unconditionally. Return the balance after each operation.""",
    "leases": """Clients report expired leases still granting access. Repair the lease registry.
Start empty. Operation 1 key deadline replaces that key's absolute deadline and
returns 1. Operation 2 key now returns 1 exactly when the key exists and now is
strictly before its deadline, otherwise 0. Queries are read-only and may arrive
out of chronological order, including historical queries after expiry.""",
    "rooms": """Moving a reservation sometimes loses the original booking. Repair the scheduler.
Start empty. Operation 1 id slot creates or moves a booking if the slot is free
or already held by that id. Return 1 on success, 0 on conflict. A rejected move
must preserve all bookings. Operation 2 id ignored returns the booked slot,
or 0 if absent. Each id holds at most one slot and each slot at most one id.""",
}
FORMAT = """
Preserve the stdin/stdout interface. Each line is an independent session of
1 to 100 space-separated integer triples. Arguments are in 1..100. Emit one
line of space-separated integer results per session. Use only the standard
library. Submit the complete source file."""
VISIBLE = {
    "ledger": ["1 1 3 1 1 3 2 1 4", "1 2 12 2 1 5 1 2 12"],
    "leases": ["2 1 1 1 1 5 2 1 4 2 1 6", "1 1 5 2 1 5"],
    "rooms": ["1 1 2 1 1 3 2 1 1", "1 1 2 1 2 1 1 1 1 2 1 1"],
}


def tasks():
    return ["-".join(t) for t in product(LANG, ISSUES, list(STATES)[:-1])]


def source(task, reference=False):
    language, scenario, state = task.split("-")
    code = STATES["reference" if reference else state]
    ext = LANG[language]
    driver = (ROOT / "tasks" / f"driver.{ext}").read_text()
    lines = []
    for line in (ROOT / "tasks" / f"{scenario}.{ext}.in").read_text().splitlines():
        if line.startswith("@"):
            mask, line = line.split("|", 1)
            if code not in mask:
                continue
        lines.append(line)
    if scenario != "ledger":
        driver = "".join(
            line for line in driver.splitlines(True) if "balance" not in line
        )
    return driver.replace("BODY", "\n".join(lines))


def packet(task):
    lang, scenario, _ = task.split("-")
    return {
        "issue.md": ISSUES[scenario] + FORMAT + "\n",
        "main." + LANG[lang]: source(task),
        "examples.txt": "\n".join(
            f"{s} => {oracle(scenario, s)}" for s in VISIBLE[scenario]
        )
        + "\n",
    }


def oracle(scenario, trace):
    # Use a slot -> holder index for bookings, independent of the implementations.
    state, balance, result = {}, 10, []
    values = iter(map(int, trace.split()))
    for op, key, arg in zip(values, values, values, strict=True):
        if scenario == "ledger":
            if op == 2:
                balance += arg
            elif key not in state and balance >= arg:
                balance -= arg
                state[key] = arg
            value = balance
        elif scenario == "leases":
            if op == 1:
                state[key] = arg
            value = int(op == 1 or state.get(key, 0) > arg)
        else:
            slot = next((s for s, owner in state.items() if owner == key), 0)
            value = slot
            if op == 1:
                value = int(state.get(arg, key) == key)
                if value:
                    state.pop(slot, None)
                    state[arg] = key
        result.append(str(value))
    return " ".join(result)
