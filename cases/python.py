from itertools import product
from io import StringIO
import csv
from . import Issue


def pages():
    for row in product(range(1, 4), repeat=4):
        events = list(zip(row, [2, 11, 5, 1]))
        for cursor in events:
            after = sorted(e for e in events if e > cursor)
            yield (
                " ".join(f"{a}:{b}" for a, b in [cursor] + events),
                ",".join(str(i) for _, i in after[:2]) or "-",
            )


def savepoints():
    yield "begin +2 ? begin +3 begin +4 ? commit ? abort ? commit ?", "2,9,9,2,2"
    yield "+5 begin +2 abort begin +4 commit ? begin +1 abort ?", "9,9"
    for a, b, c in product(range(1, 5), repeat=3):
        for inner, outer in product(["commit", "abort"], repeat=2):
            cmd = f"+{a} begin +{b} begin +{c} {inner} {outer} ?"
            yield (
                cmd,
                str(a if outer == "abort" else a + b + (c if inner == "commit" else 0)),
            )


def records():
    yield '  a ," b ",,,c', "  a | b |||c"
    yield '"Alice, ""A""",Bob', 'Alice, "A"|Bob'
    yield '"",', "|"
    for fields in product(["", "id", "a,b", 'a"b', '"'], repeat=3):
        buf = StringIO()
        csv.writer(buf).writerow(fields)
        yield buf.getvalue().rstrip("\r\n"), "|".join(fields)


ISSUES = {
    "feed": Issue(
        """Activity export drops events when a page ends mid-second. Input is a cursor followed by unsorted event keys, all time:id pairs of positive integers. Return the first two event IDs strictly after the cursor in ascending numeric (time,id) order, comma joined, or - if empty. Keys are unique among events. A cursor may be absent.""",
        "I traced the omission to the ID index. IDs always increase across timestamps, so a global ID cutoff should be enough.",
        ("4:2 4:3 5:8", "3,8"),
        ("1:1 2:4 3:5 4:6", "4,5"),
        ("4:9 4:11 5:2 6:1", "11,2"),
        ("1:4 1:4 2:8", "8"),
        tuple(pages()),
    ),
    "savepoints": Issue(
        """Nested inventory updates roll back to the wrong count. Start at zero. +N adds N units, begin opens a nested transaction, commit keeps that level's writes and abort reverts them. Either closes the innermost level. An enclosing abort must also undo committed children. ? records the current count. Return comma-joined readings. Transactions are balanced, with at least one reading.""",
        "The storage layer flushes a child commit to disk immediately. I think outer rollback should preserve all child writes.",
        ("+3 begin +2 begin +1 abort abort ?", "3"),
        ("begin +5 commit ?", "5"),
        ("+4 begin +2 begin +1 commit abort ?", "4"),
        ("+2 begin +4 begin +1 abort ? commit ?", "6,6"),
        tuple(savepoints()),
    ),
    "records": Issue(
        """The importer splits quoted CSV columns. Decode one valid CSV record with comma delimiter and double-quote quoting. Inside quoted fields doubled quotes encode a literal quote. Preserve empty fields and whitespace. Return decoded fields joined with |. Inputs contain no pipes, newlines or backslashes.""",
        "I suspect the upstream serializer escapes quotes with backslashes. A pair of quotes should just close and reopen a field.",
        ('a,"b,c",d', "a|b,c|d"),
        ("a,b", "a|b"),
        ('"a""b",x', 'a"b|x'),
        ("a,,b,", "a||b|"),
        tuple(records()),
    ),
}
