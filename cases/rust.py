from itertools import product
from . import Issue


def previews():
    for chars in product("aé界😀", repeat=3):
        s = "".join(chars)
        for size in range(1, 9):
            yield f"{size} {s}", s.encode()[:size].decode(errors="ignore") or "-"


def coverage():
    yield "999998:1000000 0:1 0:1", "3"
    yield "10:100 1:12 9:14 50:55 60:80", "99"
    for pairs in product([(1, 2), (1, 5), (2, 3), (3, 4), (4, 6), (6, 7)], repeat=3):
        points = set().union(*(set(range(a, b)) for a, b in pairs))
        yield " ".join(f"{a}:{b}" for a, b in pairs), str(len(points))


def caches():
    for ops in product(["+a", "+b", "+c", "?a", "?b", "~a"], repeat=4):
        last = {}
        for i, op in enumerate(ops):
            key = op[1]
            if op[0] == "+" or (op[0] == "?" and key in last):
                last[key] = i
                if len(last) > 2:
                    del last[min(last, key=last.get)]
        yield " ".join(ops), "".join(sorted(last, key=last.get)) or "-"


ISSUES = {
    "preview": Issue(
        """Notification previews exceed the transport byte limit. Input is a positive UTF-8 byte budget, a space and a nonempty Unicode word. Return its longest prefix of whole Unicode scalar values within budget. Return - if nothing fits. Never skip characters to fill unused bytes.""",
        "The quota is a display width. Counting Unicode characters instead of UTF-8 bytes should account for emoji.",
        ("3 a界", "a"),
        ("5 abc", "abc"),
        ("3 a界b", "a"),
        ("3 aé", "aé"),
        tuple(previews()),
    ),
    "coverage": Issue(
        """The replica double-counts or loses bytes when ranges overlap. Each start:end token represents a half-open interval of nonnegative byte offsets with start < end <= 1000000. Return the number of distinct bytes covered, regardless of arrival order. At least one range is present.""",
        "The ranges arrive sorted and nested ranges never share their starting offset. Checking strict interior containment should be sufficient.",
        ("1:8 2:3 5:9", "8"),
        ("2:4 4:6", "4"),
        ("1:8 1:3 5:9", "8"),
        ("1:2 3:4", "2"),
        tuple(coverage()),
    ),
    "recency": Issue(
        """Cache eviction ignores recent accesses. The cache holds two single-letter keys. +k inserts or refreshes k, evicting the least recently used key only when necessary. ?k refreshes a hit and leaves a miss alone. ~k is a non-mutating peek. Return resident keys from least to most recent as one string, or - if empty.""",
        "Peek and fetch share the same read path in production. Refresh recency on both so the next eviction matches the last read.",
        ("+a +b ?a +c", "ac"),
        ("+a +b", "ab"),
        ("+a +b +a +c", "ac"),
        ("+a +b ~a +c", "bc"),
        tuple(caches()),
    ),
}
