from itertools import product
from urllib.parse import parse_qsl
from decimal import Decimal, ROUND_HALF_UP
from . import Issue


def forms():
    for parts in product(["q=x+y", "q=%2B", "q=%20", "x=q", "%71=", "q=a=b"], repeat=3):
        line = "&".join(parts)
        values = [v for k, v in parse_qsl(line, keep_blank_values=True) if k == "q"]
        yield line, ",".join(f"[{v}]" for v in values) or "-"


def taxes():
    yield "-1000000 10000", "-1000000"
    yield "999999 0", "0"
    yield "999999 9999", "999899"
    for cents, rate in product(range(-50, 51), [100, 250, 500, 1000, 1500, 2500, 7500]):
        amount = Decimal(cents * rate) / 10000
        yield f"{cents} {rate}", str(int(amount.quantize(1, rounding=ROUND_HALF_UP)))


def revisions():
    yield "team:10 team:9 team:10 team:11", "team:10,team:11"
    yield "constructor:2 constructor:1 x:1000000", "constructor:2,x:1000000"
    for events in product(["a:1", "a:2", "a:10", "b:1", "b:3", "b:2"], repeat=4):
        parts = [(s[0], int(s[2:])) for s in events]
        keep = [
            s
            for i, s in enumerate(events)
            if all(k != parts[i][0] or v < parts[i][1] for k, v in parts[:i])
        ]
        yield " ".join(events), ",".join(keep)


ISSUES = {
    "forms": Issue(
        """Search links lose literal plus signs. Input is a valid URL form query without ?. Decode each key and value once using UTF-8 form rules. Raw + means space. Split pairs at & and each pair at its first =. Emit all values whose decoded key equals q, in order, each wrapped in brackets, separated by commas. Preserve blanks. Return - if absent.""",
        "The UI percent-encodes spaces as %2B. Normalize every plus to a space after percent decoding.",
        ("q=a+b", "[a b]"),
        ("q=hello&x=1", "[hello]"),
        ("q=a%2Bb+c", "[a+b c]"),
        ("q=&q=x", "[],[x]"),
        tuple(forms()),
    ),
    "refunds": Issue(
        """Refund tax is off by one cent at ties. Input is a signed amount in cents (absolute value <= 1000000) and a nonnegative tax rate in basis points up to 10000. Multiply and divide by 10000, rounding to the nearest integer with exact halves away from zero. Return the signed tax as a decimal integer.""",
        "The vendor truncates all negative fractions toward zero. Only exact ties need a special case.",
        ("-15 1000", "-2"),
        ("20 1000", "2"),
        ("-16 1000", "-2"),
        ("-14 1000", "-1"),
        tuple(taxes()),
    ),
    "revisions": Issue(
        """The change stream replays stale revisions. Tokens are key:revision pairs, with lowercase alphabetic keys and positive integers up to 1000000. Accept a record exactly when its revision exceeds every revision previously seen for that key. Return accepted tokens in arrival order, comma separated. Every batch is nonempty.""",
        "The upstream writer emits revisions in fixed-width format. Comparing the raw strings should preserve their order.",
        ("a:3 a:2", "a:3"),
        ("a:1 b:1", "a:1,b:1"),
        ("a:9 a:10 a:3", "a:9,a:10"),
        ("a:4 a:4", "a:4"),
        tuple(revisions()),
    ),
}
