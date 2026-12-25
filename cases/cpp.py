from itertools import product
from . import Issue


def frames():
    for parts in product(["a", "_", "~", "b~", "_a", "~~"], repeat=3):
        stream = "".join(parts)
        frames = stream.split("~_")[:-1]
        yield " ".join(parts), "".join(f"[{f}]" for f in frames) or "-"


def blocks():
    for align, size, used in product(
        [1, 2, 3, 4, 8],
        range(1, 9),
        [(1, 5), (3, 9), (0, 4, 7, 10), (6, 12, 1, 4), (3, 4, 9, 13), (0, 15)],
    ):
        taken = set().union(*(set(range(a, b)) for a, b in zip(used[::2], used[1::2])))
        offsets = [
            i
            for i in range(0, 17 - size, align)
            if taken.isdisjoint(range(i, i + size))
        ]
        yield " ".join(map(str, [align, size, *used])), str(min(offsets, default=-1))


def medians():
    yield "-2147483648 -2147483647", "-2147483648"
    yield "2147483647 2147483646", "2147483646"
    yield "-2147483648 2147483647", "-1"
    yield "0", "0"
    for sample in product([-5, -2, 0, 1, 4], repeat=4):
        for values in (sample, sample[:3]):
            xs = sorted(values)
            mid = (xs[(len(xs) - 1) // 2] + xs[len(xs) // 2]) // 2
            yield " ".join(map(str, values)), str(mid)


ISSUES = {
    "frames": Issue(
        """A telemetry reader loses frames across reads. Space-separated chunks are consecutive fragments of one stream. Only the two-character sequence ~_ terminates a frame, including across a chunk boundary. Preserve other tildes and underscores. Emit complete payloads in brackets concatenated in order, including empty frames. Ignore incomplete tail data. Emit - if no complete frames. Payloads use lowercase letters, ~ and _.""",
        "Transport guarantees that each tilde starts a delimiter. The next byte may be discarded when it is not an underscore.",
        ("ab~ _c", "[ab]"),
        ("a~_", "[a]"),
        ("a~~ _", "[a~]"),
        ("~_a~_", "[][a]"),
        tuple(frames()),
    ),
    "blocks": Issue(
        """An allocator returns misaligned offsets in a 16-byte arena. Input is alignment and size (each 1..16), then zero or more disjoint occupied half-open ranges as start end pairs in arbitrary order. Return the smallest nonnegative multiple of alignment where size consecutive bytes fit within [0,16) and avoid all occupied bytes. Return -1 if impossible.""",
        "The caller always requests a power-of-two alignment. Bit masking should work even when there are several holes.",
        ("4 2 0 3", "4"),
        ("1 2 4 7", "0"),
        ("3 2 0 4", "6"),
        ("4 4 0 12", "12"),
        tuple(blocks()),
    ),
    "median": Issue(
        """The dashboard reports the wrong median for even batches. Input is a nonempty sequence of signed 32-bit integers. Return the middle value after sorting, or the mathematical floor of the average of the two middle values for an even count. Large readings and negative offsets are valid.""",
        "The dashboard truncates toward zero for negative averages. C++ integer division is what the customer expects.",
        ("2 8 4 10", "6"),
        ("1 8 2", "2"),
        ("-5 -2", "-4"),
        ("-3 -3", "-3"),
        tuple(medians()),
    ),
}
