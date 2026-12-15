"""Writes the suite's families into ``../cases/``.

usage: write_cases.py [--check]

Every answer is computed here twice, by two means that share no code, and a case is written only
where the two agree; a disagreement stops the writer, since one of them is wrong.

- Octets: ``scan`` reads them by the Unicode Standard's Table 3-7, as ``../cases/README.md`` states
  it, into well-formed sequences and maximal subparts. Python's UTF-8 codec reads them too: strict,
  for the verdict, the text and the refusal (``UnicodeDecodeError``'s reason, ``start`` and
  ``end``), and with ``errors="replace"``, which writes one U+FFFD a maximal subpart, for the
  lengths, and prefix by prefix for where each sequence and subpart starts. The two are held to
  each other on the text, the refusal, its subpart's length, the text with each subpart replaced,
  the code points and the UTF-16 units of that text, and those starts.
- Texts: the code points and the UTF-8 octets are counted from the code points by the README's
  widths, and again by Python's ``utf-32-le`` and ``utf-8`` codecs with ``surrogatepass``, which
  writes a lone surrogate in three octets as U+FFFD is written; the first lone surrogate is the
  first code point in its range, and ``start`` of the ``UnicodeEncodeError`` that strict UTF-8
  raises.
- Quotations: ``quote_by_table`` quotes by the README's frozen table of escaped code points;
  ``quote_by_category`` by the General_Category of Python's ``unicodedata`` (Cc, Cf, Zl, Zp, Cs),
  the other assigned default ignorable code points by their names in ``unicodedata`` (the variation
  selectors, the combining grapheme joiner, the Hangul fillers and the Khmer inherent vowels), the
  reserved ranges, ``"`` and ``\\``. The second agrees with the frozen table for every code point
  while Unicode assigns no invisible character outside the reserved ranges: it is so to Unicode
  18.0, and a later Unicode that breaks it stops the writer at the case that shows it.

A bound's answer is its count, computed twice as above, against the limit.

An index format's answer is computed from where each code point starts in the format's unit, by the
scan's widths and starts; and again, an index at a time, by Python's codecs: a text's prefix of
``index`` code points encoded in UTF-16 with ``surrogatepass``, and the prefix of ``index`` UTF-16
units decoded back, a pair cut in half decoding to its high surrogate alone, so that the pair is
the last code point decoded; octets' prefixes decoded with ``errors="replace"``, whose count grows
where a code point starts and nowhere else, and which ends in the U+FFFD of the character a prefix
cuts, so that the count less one is that character's index.

A step's answer is computed from the text's UTF-16 units, made from its code points by the README's
widths, a pair read where a high surrogate meets a low one within the text; and again by
Python's ``utf-16-le`` codec with ``surrogatepass``, the units from ``index`` decoded and the first
code point taken, or those before it and the last taken, a pair the slice cuts decoding to its half
alone.

A code point's name is written by the README's digits, a nibble at a time; and again by Python's
``chr`` and ``format``, ``chr`` refusing what is no code point.

An escape is the quotation's table written over the whole text, with no quotes and no bound; and
again by ``quote_by_category``, the second means of quotations, over each forty code points of the
text, the quotes taken off, which holds the escape to the quotation it is written into.

``--check`` writes nothing, and exits 1 if a file differs from what this script would write.
"""

from __future__ import annotations

import random
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ltr8cases as lc  # noqa: E402

BOUND = 40  # the code points a quotation writes before it writes `...`
OCTET_FORMATS = ("utf8-text", "utf8-maximal-subpart", "code-points", "utf16-units")
MORE = {"code-points-more-than": "max", "utf8-octets-more-than": "max"}
FEWER = {"code-points-fewer-than": "min", "utf8-octets-fewer-than": "min"}
EXTREMES = (0, 1, 2**31 - 1, 2**31, 2**32, lc.LARGEST)
UTF16_OF_CODE_POINT = "utf16-index-of-code-point"
CODE_POINT_OF_UTF16 = "code-point-index-of-utf16"
OCTET_OF_CODE_POINT = "octet-index-of-code-point"
CODE_POINT_OF_OCTET = "code-point-index-of-octet"
TEXT_INDEXES = (UTF16_OF_CODE_POINT, CODE_POINT_OF_UTF16)
OCTET_INDEXES = (OCTET_OF_CODE_POINT, CODE_POINT_OF_OCTET)
# The formats whose index, in UTF-16 units or octets, can fall inside a character.
UNIT_INDEXES = (CODE_POINT_OF_UTF16, CODE_POINT_OF_OCTET)
OUT_OF_RANGE = {"refused": {"reason": "OUT_OF_RANGE"}}
CODE_POINT_NAME = "code-point-name"
CODE_POINT_AT = "code-point-at"
CODE_POINT_BEFORE = "code-point-before"
NEXT_INDEX = "next-code-point-index"
PREVIOUS_INDEX = "previous-code-point-index"
STEPS = (CODE_POINT_AT, CODE_POINT_BEFORE, NEXT_INDEX, PREVIOUS_INDEX)
# The steps that read the code point from an index forward; the others read the one before it.
FORWARD = (CODE_POINT_AT, NEXT_INDEX)
EXTREMES_32 = (-(2**31), 2**31 - 1)
NEGATIVE = (-lc.LARGEST, -(2**31) - 1, -(2**31), -2, -1)
GRIN = "\U0001f600"

# Table 3-7, Well-Formed UTF-8 Byte Sequences: each row's first octets, and the range of the second
# octet after one of them. Every octet after the second is 80 to BF.
TABLE_3_7 = [
    (0x00, 0x7F, None),
    (0xC2, 0xDF, (0x80, 0xBF)),
    (0xE0, 0xE0, (0xA0, 0xBF)),
    (0xE1, 0xEC, (0x80, 0xBF)),
    (0xED, 0xED, (0x80, 0x9F)),
    (0xEE, 0xEF, (0x80, 0xBF)),
    (0xF0, 0xF0, (0x90, 0xBF)),
    (0xF1, 0xF3, (0x80, 0xBF)),
    (0xF4, 0xF4, (0x80, 0x8F)),
]

# The README's table of the code points a quotation escapes, first and last of each range.
ESCAPED = [
    (0x0000, 0x001F), (0x0022, 0x0022), (0x005C, 0x005C), (0x007F, 0x009F), (0x00AD, 0x00AD),
    (0x034F, 0x034F), (0x0600, 0x0605), (0x061C, 0x061C), (0x06DD, 0x06DD), (0x070F, 0x070F),
    (0x0890, 0x0891), (0x08E2, 0x08E2), (0x115F, 0x1160), (0x17B4, 0x17B5), (0x180B, 0x180F),
    (0x200B, 0x200F), (0x2028, 0x2029), (0x202A, 0x202E), (0x2060, 0x206F), (0x3164, 0x3164),
    (0xD800, 0xDFFF), (0xFE00, 0xFE0F), (0xFEFF, 0xFEFF), (0xFFA0, 0xFFA0), (0xFFF0, 0xFFFB),
    (0x110BD, 0x110BD), (0x110CD, 0x110CD), (0x13430, 0x1343F), (0x1BCA0, 0x1BCA3),
    (0x1D173, 0x1D17A), (0xE0000, 0xE0FFF),
]  # fmt: skip
# Where Unicode reserves room for default ignorable code points, a format character among them.
RESERVED = [(0x2065, 0x2065), (0xFFF0, 0xFFF8), (0xE0000, 0xE0FFF)]
CATEGORIES = frozenset({"Cc", "Cf", "Zl", "Zp", "Cs"})


def ignorable_by_name(name: str) -> bool:
    """An assigned default ignorable code point that is not Cf, known by its name in the UCD:
    PropList's Variation_Selector and Other_Default_Ignorable_Code_Point."""
    return (
        name.startswith(
            ("VARIATION SELECTOR-", "MONGOLIAN FREE VARIATION SELECTOR", "KHMER VOWEL INHERENT")
        )
        or name == "COMBINING GRAPHEME JOINER"
        or ("HANGUL" in name and name.endswith("FILLER"))
    )


REASONS = {
    "invalid start byte": "INVALID_START",
    "invalid continuation byte": "INVALID_CONTINUATION",
    "unexpected end of data": "TRUNCATED",
}


# The first means: the README's rules, as a scan.


@dataclass(frozen=True)
class Decoded:
    """What octets are: their text where they are UTF-8, or the first refusal as (reason, index,
    length); the text with each maximal subpart replaced; the code points and UTF-16 units of that
    text; and the octet at which each of its code points starts."""

    text: str | None
    refusal: tuple[str, int, int] | None
    replaced: str
    code_points: int
    units: int
    starts: tuple[int, ...]


def scan(data: bytes) -> Decoded:
    """The octets read by Table 3-7, each maximal subpart one U+FFFD."""
    pieces: list[int] = []
    starts: list[int] = []
    refusal = None
    i = 0
    while i < len(data):
        starts.append(i)
        lead = data[i]
        row = next((r for r in TABLE_3_7 if r[0] <= lead <= r[1]), None)
        if row is None:
            pieces.append(0xFFFD)
            refusal = refusal or ("INVALID_START", i, 1)
            i += 1
            continue
        if row[2] is None:
            pieces.append(lead)
            i += 1
            continue
        length = 2 if lead < 0xE0 else 3 if lead < 0xF0 else 4
        admitted, reason = 1, None
        while admitted < length:
            if i + admitted == len(data):
                reason = "TRUNCATED"
                break
            low, high = row[2] if admitted == 1 else (0x80, 0xBF)
            if not low <= data[i + admitted] <= high:
                reason = "INVALID_CONTINUATION"
                break
            admitted += 1
        if reason:
            pieces.append(0xFFFD)
            refusal = refusal or (reason, i, admitted)
        else:
            value = lead & (0x7F >> length)
            for octet in data[i + 1 : i + length]:
                value = value << 6 | octet & 0x3F
            pieces.append(value)
        i += admitted
    replaced = "".join(map(chr, pieces))
    units = sum(2 if c > 0xFFFF else 1 for c in pieces)
    text = None if refusal else replaced
    return Decoded(text, refusal, replaced, len(pieces), units, tuple(starts))


def width(c: int) -> int:
    """The octets of a code point's UTF-8, a lone surrogate three, as U+FFFD."""
    return 1 if c < 0x80 else 2 if c < 0x800 else 3 if c < 0x10000 else 4


def index_by_starts(starts: list[int], end: int, fmt: str, index: int) -> dict:
    """The answer of an index format from where each code point starts in the format's unit and
    where the text ends; an index inside a character answers the character it falls in."""
    bounds = [*starts, end]
    if fmt in (UTF16_OF_CODE_POINT, OCTET_OF_CODE_POINT):
        return {"accepted": bounds[index]} if 0 <= index <= len(starts) else OUT_OF_RANGE
    if not 0 <= index <= end:
        return OUT_OF_RANGE
    if index == end:
        return {"accepted": len(starts)}
    return {"accepted": max(i for i, start in enumerate(starts) if start <= index)}


def escape_by_table(code_points: list[int]) -> str:
    out = []
    for c in code_points:
        if any(first <= c <= last for first, last in ESCAPED):
            out.append(f"\\u{c:04X}" if c <= 0xFFFF else f"\\u{{{c:X}}}")
        else:
            out.append(chr(c))
    return "".join(out)


def quote_by_table(code_points: list[int]) -> str:
    more = "..." if len(code_points) > BOUND else ""
    return '"' + escape_by_table(code_points[:BOUND]) + more + '"'


def utf16_units(code_points: list[int]) -> list[int]:
    """A text's UTF-16 units, a lone surrogate one unit as itself."""
    units = []
    for c in code_points:
        if c > 0xFFFF:
            units += [0xD800 | (c - 0x10000) >> 10, 0xDC00 | (c - 0x10000) & 0x3FF]
        else:
            units.append(c)
    return units


def is_high(unit: int) -> bool:
    return 0xD800 <= unit <= 0xDBFF


def is_low(unit: int) -> bool:
    return 0xDC00 <= unit <= 0xDFFF


def step_by_units(units: list[int], fmt: str, index: int) -> dict:
    """A step's answer from the text's units: forward, the unit at ``index`` and a low surrogate
    after it before the end; back, the unit before ``index`` and a high surrogate before that at or
    after the start. The index is never rounded to a pair's start."""
    if fmt in FORWARD:
        if not 0 <= index < len(units):
            return OUT_OF_RANGE
        high, low = units[index], units[index + 1] if index + 1 < len(units) else None
        paired = is_high(high) and low is not None and is_low(low)
        after = index + (2 if paired else 1)
    else:
        if not 0 < index <= len(units):
            return OUT_OF_RANGE
        low, high = units[index - 1], units[index - 2] if index >= 2 else None
        paired = is_low(low) and high is not None and is_high(high)
        after = index - (2 if paired else 1)
    if fmt in (CODE_POINT_AT, CODE_POINT_BEFORE):
        single = high if fmt == CODE_POINT_AT else low
        return {"accepted": 0x10000 + ((high - 0xD800) << 10) + low - 0xDC00 if paired else single}
    return {"accepted": after}


HEX = "0123456789ABCDEF"


def name_by_digits(c: int) -> dict:
    if not 0 <= c <= 0x10FFFF:
        return OUT_OF_RANGE
    digits = ""
    while c or len(digits) < 4:
        digits, c = HEX[c & 0xF] + digits, c >> 4
    return {"accepted": "U+" + digits}


# The second means: Python's codecs and Unicode data.


def by_codecs(data: bytes) -> Decoded:
    try:
        text, refusal = data.decode("utf-8"), None
    except UnicodeDecodeError as e:
        text, refusal = None, (REASONS[e.reason], e.start, e.end - e.start)
    replaced = data.decode("utf-8", "replace")
    units = len(replaced.encode("utf-16-le")) // 2
    code_points = len(replaced.encode("utf-32-le")) // 4
    return Decoded(text, refusal, replaced, code_points, units, codec_starts(data))


def replaced_length(data: bytes) -> int:
    return len(data.decode("utf-8", "replace"))


def codec_starts(data: bytes) -> tuple[int, ...]:
    """Where each sequence and maximal subpart starts: where the prefix grows by a U+FFFD or a code
    point, since a prefix that ends within one already ends in the U+FFFD of its cut subpart."""
    counts = [replaced_length(data[:k]) for k in range(len(data) + 1)]
    return tuple(k for k in range(len(data)) if counts[k + 1] > counts[k])


def quote_by_category(text: str) -> str:
    def escaped(ch: str) -> str:
        n = ord(ch)
        reserved = any(a <= n <= b for a, b in RESERVED)
        ignorable = ignorable_by_name(unicodedata.name(ch, ""))
        if unicodedata.category(ch) in CATEGORIES or ch in '"\\' or reserved or ignorable:
            digits = format(n, "X")
            return "\\u" + (digits.rjust(4, "0") if n < 0x10000 else "{" + digits + "}")
        return ch

    return '"' + "".join(map(escaped, text[:BOUND])) + ("..." if text[BOUND:] else "") + '"'


def escape_by_quotation(text: str) -> str:
    """The escape of a text as the quotations of each forty of its code points, unquoted."""
    return "".join(quote_by_category(text[i : i + BOUND])[1:-1] for i in range(0, len(text), BOUND))


def step_by_codecs(text: str, fmt: str, index: int) -> dict:
    """A step's answer by Python's UTF-16 codec: the units from ``index``, or before it, decoded."""
    data = text.encode("utf-16-le", "surrogatepass")
    if fmt in FORWARD:
        if index < 0 or not data[2 * index :]:
            return OUT_OF_RANGE
        ch = data[2 * index : 2 * index + 4].decode("utf-16-le", "surrogatepass")[0]
    else:
        if index < 0 or not data[: 2 * index] or 2 * index > len(data):
            return OUT_OF_RANGE
        ch = data[max(0, 2 * index - 4) : 2 * index].decode("utf-16-le", "surrogatepass")[-1]
    size = len(ch.encode("utf-16-le", "surrogatepass")) // 2
    if fmt in (CODE_POINT_AT, CODE_POINT_BEFORE):
        return {"accepted": ord(ch)}
    return {"accepted": index + size if fmt == NEXT_INDEX else index - size}


def name_by_python(c: int) -> dict:
    try:
        ch = chr(c)
    except (ValueError, OverflowError):
        return OUT_OF_RANGE
    return {"accepted": f"U+{ord(ch):04X}"}


def first_unencodable(text: str) -> int | None:
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as e:
        return e.start
    return None


def index_by_codecs(value: str | bytes, fmt: str, index: int) -> dict:
    """The answer of an index format by Python's codecs: a text's prefix encoded in UTF-16, and
    UTF-16 units decoded back, a pair cut in half decoding to its lone high surrogate; octets'
    prefixes decoded with ``errors="replace"``, whose count grows only where a code point starts."""
    if isinstance(value, str):
        if fmt == UTF16_OF_CODE_POINT:
            if not 0 <= index <= len(value):
                return OUT_OF_RANGE
            return {"accepted": len(value[:index].encode("utf-16-le", "surrogatepass")) // 2}
        units = value.encode("utf-16-le", "surrogatepass")
        if not 0 <= index <= len(units) // 2:
            return OUT_OF_RANGE
        head = units[: 2 * index].decode("utf-16-le", "surrogatepass")
        return {"accepted": len(head) if value.startswith(head) else len(head) - 1}
    counts = [replaced_length(value[:k]) for k in range(len(value) + 1)]
    if fmt == OCTET_OF_CODE_POINT:
        if not 0 <= index <= counts[-1]:
            return OUT_OF_RANGE
        return {"accepted": max(k for k, count in enumerate(counts) if count == index)}
    if not 0 <= index <= len(value):
        return OUT_OF_RANGE
    if index == len(value) or counts[index + 1] > counts[index]:
        return {"accepted": counts[index]}
    return {"accepted": counts[index] - 1}


# Cases


def agree(what, first, second):
    if first != second:
        raise SystemExit(f"{what}: the scan answers {first!r}, Python's codecs {second!r}")
    return first


def decoded(data: bytes) -> Decoded:
    return agree(data.hex(" "), scan(data), by_codecs(data))


def is_lone(c: int) -> bool:
    return 0xD800 <= c <= 0xDFFF


def marks(case: dict) -> list[str]:
    """The capabilities of this hub's own that a case marks, as ``../cases/README.md``'s The
    capabilities states each: a step, which reads UTF-16 indexes; ``first-lone-surrogate``, of a
    text that may hold one; an option below 0."""
    out = []
    if case.get("format") in STEPS:
        out.append("utf16_steps")
    if case.get("format") == "first-lone-surrogate":
        out.append("first_lone_surrogate")
    options = case.get("options")
    if isinstance(options, dict) and any(type(v) is int and v < 0 for v in options.values()):
        out.append("negative_options")
    return out


class Writer:
    """Collects the cases of the suite, each answer computed as the module's docstring says."""

    def __init__(self):
        self.families: list[lc.Family] = []
        self.counters: dict[str, int] = {}

    def family(self, name: str, about: str) -> list[dict]:
        cases: list[dict] = []
        self.families.append(lc.Family(name, about, cases))
        return cases

    def add(self, cases: list[dict], group: str, fmt: str, subject: dict, answer: dict,
            options: dict | None = None) -> None:  # fmt: skip
        family = self.families[-1].name
        key = f"{family}.{group}.{fmt}"
        self.counters[key] = self.counters.get(key, 0) + 1
        case = {"id": f"{key}.{self.counters[key]}", "format": fmt}
        if options:
            case["options"] = options
        case.update(subject)
        case.update(answer)
        cases.append(case)

    def octets(self, cases: list[dict], group: str, data: bytes, formats=OCTET_FORMATS) -> None:
        """The cases of octets, each format of ``formats`` asked of them. Octets that are UTF-8
        are written as the text they encode, as the contract requires."""
        d = decoded(data)
        subject = {"input": d.text} if d.text is not None else {"octets": data.hex()}
        for fmt in formats:
            if fmt == "utf8-text":
                if d.text is not None:
                    answer = {"accepted": d.text}
                else:
                    reason, index, _ = d.refusal
                    answer = {"refused": {"reason": reason, "index": index}}
            elif fmt == "utf8-maximal-subpart":
                answer = {"accepted": d.refusal[2] if d.refusal else 0}
            elif fmt == "code-points":
                answer = {"accepted": d.code_points}
            elif fmt == "utf16-units":
                answer = {"accepted": d.units}
            elif fmt == "quotation":
                pieces = [ord(c) for c in d.replaced]
                first = quote_by_table(pieces)
                answer = {"accepted": agree(data.hex(" "), first, quote_by_category(d.replaced))}
            elif fmt == "escape":
                pieces = [ord(c) for c in d.replaced]
                second = escape_by_quotation(d.replaced)
                answer = {"accepted": agree(data.hex(" "), escape_by_table(pieces), second)}
            else:
                raise ValueError(fmt)
            self.add(cases, group, fmt, subject, answer)

    def text(self, cases: list[dict], group: str, value, formats) -> None:
        """The cases of a text, given as a string or as its code points."""
        cps = lc.code_points(value)
        s = "".join(map(chr, cps))
        subject = {"input": lc.text(cps)}
        lone = any(map(is_lone, cps))
        for fmt in formats:
            if fmt == "code-points":
                n = agree(fmt, len(cps), len(s.encode("utf-32-le", "surrogatepass")) // 4)
            elif fmt == "utf8-octets":
                n = agree(fmt, sum(map(width, cps)), len(s.encode("utf-8", "surrogatepass")))
            elif fmt == "utf16-units":
                if lone:
                    raise ValueError("a text holding a lone surrogate has no octets to read")
                n = agree(fmt, sum(2 if c > 0xFFFF else 1 for c in cps),
                          len(s.encode("utf-16-le")) // 2)  # fmt: skip
            elif fmt == "first-lone-surrogate":
                at = next((i for i, c in enumerate(cps) if is_lone(c)), None)
                at = agree(fmt, at, first_unencodable(s))
                n = {} if at is None else {"index": at}
            elif fmt == "quotation":
                n = agree(fmt, quote_by_table(cps), quote_by_category(s))
            elif fmt == "escape":
                n = agree(fmt, escape_by_table(cps), escape_by_quotation(s))
            else:
                raise ValueError(fmt)
            self.add(cases, group, fmt, subject, {"accepted": n})

    def bound(self, cases: list[dict], group: str, fmt: str, value, limit: int) -> None:
        """The case of a bound: whether the count of ``value``, a text or octets, is more than
        ``limit`` or fewer than it."""
        if isinstance(value, bytes):
            d = decoded(value)
            count = d.code_points
            subject = {"input": d.text} if d.text is not None else {"octets": value.hex()}
        else:
            cps = lc.code_points(value)
            s = "".join(map(chr, cps))
            if fmt.startswith("code-points"):
                count = agree(fmt, len(cps), len(s.encode("utf-32-le", "surrogatepass")) // 4)
            else:
                count = agree(fmt, sum(map(width, cps)), len(s.encode("utf-8", "surrogatepass")))
            subject = {"input": lc.text(cps)}
        if fmt in MORE:
            options, answer = {MORE[fmt]: limit}, count > limit
        else:
            options, answer = {FEWER[fmt]: limit}, count < limit
        self.add(cases, group, fmt, subject, {"accepted": answer}, options)

    def indexes(self, cases: list[dict], group: str, value, formats, which: str,
                first: bool = False) -> None:  # fmt: skip
        """The cases of each format of ``formats`` asked of ``value``, a text or octets, at each
        index ``which`` names: ``at`` every index from 0 to the end that stands before a character
        or at the end, ``inside`` every one that stands inside a character, and ``out`` -1, the
        length plus 1 and the extremes of a 32-bit index; where ``first``, only the indexes of the
        first character."""
        if isinstance(value, bytes):
            d = decoded(value)
            octets = d.text is None
            subject = {"octets": value.hex()} if octets else {"input": d.text}
            text = d.replaced if octets else d.text
        else:
            cps = lc.code_points(value)
            text, octets = "".join(map(chr, cps)), False
            subject = {"input": lc.text(cps)}
        cps = [ord(c) for c in text]
        for fmt in formats:
            if fmt in TEXT_INDEXES:
                if isinstance(value, bytes):
                    raise ValueError(f"{fmt} reads a text alone")
                sizes = [2 if c > 0xFFFF else 1 for c in cps]
                starts = [sum(sizes[:i]) for i in range(len(cps))]
                end, given = sum(sizes), text
            else:
                if any(map(is_lone, cps)):
                    raise ValueError("a text holding a lone surrogate has no octets to read")
                given = value if isinstance(value, bytes) else text.encode("utf-8")
                if octets:
                    starts, end = list(d.starts), len(value)
                else:
                    starts = [sum(map(width, cps[:i])) for i in range(len(cps))]
                    end = sum(map(width, cps))
            length = len(starts) if fmt in (UTF16_OF_CODE_POINT, OCTET_OF_CODE_POINT) else end
            chosen = (-1, length + 1, -(2**31), 2**31 - 1) if which == "out" else range(length + 1)
            if first:
                stop = 1 if fmt in (UTF16_OF_CODE_POINT, OCTET_OF_CODE_POINT) else [*starts, end][1]
                chosen = [index for index in chosen if index < stop]
            for index in chosen:
                answer = agree(f"{fmt} of {subject} at {index}",
                               index_by_starts(starts, end, fmt, index),
                               index_by_codecs(given, fmt, index))  # fmt: skip
                inside = 0 <= index < end and index not in starts and fmt in UNIT_INDEXES
                if which == "out" or inside == (which == "inside"):
                    self.add(cases, group, fmt, subject, answer, {"index": index})

    def name(self, cases: list[dict], group: str, code_point: int) -> None:
        """The case of a code point's name, which reads no text: its input is the empty text."""
        answer = agree(f"{CODE_POINT_NAME} of {code_point}", name_by_digits(code_point),
                       name_by_python(code_point))  # fmt: skip
        self.add(cases, group, CODE_POINT_NAME, {"input": ""}, answer, {"code_point": code_point})

    def steps(self, cases: list[dict], group: str, value, which: str) -> None:
        """The cases of each step asked of a text at each index ``which`` names: ``at`` every index
        the step reads from that is no pair's middle, ``inside`` each pair's middle, and ``out``
        each index the step refuses of -1, 0, the end, the end plus 1 and the extremes of a 32-bit
        index."""
        cps = lc.code_points(value)
        units = utf16_units(cps)
        s, subject = "".join(map(chr, cps)), {"input": lc.text(cps)}
        n = len(units)
        middles = {i for i in range(1, n) if is_high(units[i - 1]) and is_low(units[i])}
        for fmt in STEPS:
            if which == "out":
                chosen = [i for i in sorted({*EXTREMES_32, -1, 0, n, n + 1})
                          if "refused" in step_by_units(units, fmt, i)]  # fmt: skip
            else:
                chosen = range(n) if fmt in FORWARD else range(1, n + 1)
            for index in chosen:
                answer = agree(f"{fmt} of {subject} at {index}", step_by_units(units, fmt, index),
                               step_by_codecs(s, fmt, index))  # fmt: skip
                if which == "out" or (index in middles) == (which == "inside"):
                    self.add(cases, group, fmt, subject, answer, {"index": index})


def families() -> tuple[list[lc.Family], list[lc.Family]]:
    w = Writer()
    table_3_7(w)
    truncation(w)
    overlong(w)
    surrogates(w)
    past_last(w)
    f5_ff(w)
    positions(w)
    replacement_character(w)
    lengths(w)
    lone_surrogates(w)
    bounds(w)
    choice_negative_limit(w)
    choice_lone_surrogate_octets(w)
    choice_quotation(w)
    choice_byte_order_mark(w)
    sampled(w)
    utf16_indexes(w)
    octet_indexes(w)
    out_of_range_indexes(w)
    choice_inside_character(w)
    sampled_indexes(w)
    code_point_names(w)
    steps(w)
    out_of_range_steps(w)
    choice_step_inside_pair(w)
    sampled_steps(w)
    choice_escape(w)
    return w.families, []


# The families of octets


def second_octets(lead: int) -> list[int]:
    """The second octets at each edge of the lead's range in Table 3-7, and either side of it."""
    low, high = next(r[2] for r in TABLE_3_7 if r[0] <= lead <= r[1])
    edges = {0x7F, 0x80, low - 1, low, high, high + 1, 0xBF, 0xC0}
    return sorted(e for e in edges if 0x7F <= e <= 0xC0)


def table_3_7(w: Writer) -> None:
    cases = w.family(
        "table-3-7",
        "Each octet that leads a sequence or does not, 00 to FF, with the octets after it at each"
        " edge of the range Unicode's Table 3-7 gives them, and either side of it.",
    )
    for octet in range(0x80):
        w.octets(cases, "ascii", bytes([octet]), ("utf8-text",))
    w.octets(cases, "ascii-run", bytes(range(0x80)))
    for lead in range(0x80, 0x100):
        group = f"{lead:02x}"
        if not 0xC2 <= lead <= 0xF4:
            w.octets(cases, group, bytes([lead]))
            w.octets(cases, group, bytes([lead, 0x80]))
            continue
        length = 2 if lead < 0xE0 else 3 if lead < 0xF0 else 4
        low, high = next(r[2] for r in TABLE_3_7 if r[0] <= lead <= r[1])
        for second in second_octets(lead):
            fills = (0x80, 0xBF) if low <= second <= high and length > 2 else (0x80,)
            for fill in fills:
                w.octets(cases, group, bytes([lead, second] + [fill] * (length - 2)))
        for at in range(2, length):
            for octet in (0x7F, 0x80, 0xBF, 0xC0):
                data = [lead, low] + [0x80] * (length - 2)
                data[at] = octet
                w.octets(cases, group, bytes(data))


# A character of each row of Table 3-7, and the first and last of each length.
SEQUENCES = ["\u0080", "\u00e9", "\u07ff", "\u0800", "\u0fff", "\u20ac", "\ud55c", "\ud7ff",
             "\ue000", "\uffff", "\U00010000", GRIN, "\U00040000", "\U000fffff", "\U00100000",
             "\U0010ffff"]  # fmt: skip


def truncation(w: Writer) -> None:
    cases = w.family(
        "truncation",
        "A character of each row of Table 3-7 cut after each of its octets: at the end of the"
        " octets, before an ASCII letter, after one, and twice in a row.",
    )
    for ch in SEQUENCES:
        encoded = ch.encode()
        group = f"u{ord(ch):04x}"
        for cut in range(1, len(encoded)):
            head = encoded[:cut]
            for data in (head, head + b"A", b"A" + head, head + head, head + encoded):
                w.octets(cases, group, data)


def overlong(w: Writer) -> None:
    cases = w.family(
        "overlong",
        "Code points written in more octets than UTF-8 gives them, in two, three and four, the"
        " least and the greatest of each and those a decoder has been tricked by.",
    )
    for value in (0x00, 0x2F, 0x41, 0x7F, 0x80, 0x7FF, 0x800, 0xFFFF):
        for length in range(width(value) + 1, 5):
            data = [0x80 | (value >> 6 * k) & 0x3F for k in range(length - 2, -1, -1)]
            lead = (0xF00 >> length & 0xFF) | value >> 6 * (length - 1)
            data = bytes([lead, *data])
            group = f"{length}.u{value:04x}"
            w.octets(cases, group, data)
            w.octets(cases, group, data + b"A")
            w.octets(cases, group, b"A" + data)


def surrogates(w: Writer) -> None:
    cases = w.family(
        "surrogates",
        "Surrogate code points encoded as UTF-8 would encode a scalar value, alone, in the pairs"
        " CESU-8 writes, cut short, and the scalar values either side of them.",
    )
    for hexed in ["ed a0 80", "ed ad bf", "ed ae 80", "ed af bf", "ed b0 80", "ed bf bf",
                  "ed a0 bd ed b8 80", "ed af bf ed bf bf", "ed b0 80 ed a0 80", "ed a0",
                  "ed bf", "ed", "ed 9f bf", "ee 80 80", "ed 9f", "ed a0 80 80"]:  # fmt: skip
        data = bytes.fromhex(hexed)
        w.octets(cases, "alone", data)
        w.octets(cases, "between", b"a" + data + b"b")


def past_last(w: Writer) -> None:
    cases = w.family(
        "past-last",
        "Values past U+10FFFF in four octets, from F4 90 and from F5 to F7, and in the five and six"
        " octets of the first UTF-8, beside U+10FFFF itself.",
    )
    for hexed in ["f4 8f bf bf", "f4 90 80 80", "f4 bf bf bf", "f4 90", "f4 90 80", "f5 80 80 80",
                  "f6 80 80 80", "f7 bf bf bf", "f8 88 80 80 80", "fb bf bf bf bf",
                  "fc 84 80 80 80 80", "fd bf bf bf bf bf"]:  # fmt: skip
        data = bytes.fromhex(hexed)
        w.octets(cases, "alone", data)
        w.octets(cases, "between", b"a" + data + b"b")


def f5_ff(w: Writer) -> None:
    cases = w.family(
        "f5-ff",
        "The octets F5 to FF, which UTF-8 never holds: after a character, in runs, as the octets of"
        " a byte order mark in UTF-16 and UTF-32, and before octets that continue a sequence.",
    )
    for octet in range(0xF5, 0x100):
        one = bytes([octet])
        group = f"{octet:02x}"
        for data in (b"a" + one, one + b"a", GRIN.encode() + one, one * 3, one + b"\x80\x80\x80",
                     one + b"\xc2\x80"):  # fmt: skip
            w.octets(cases, group, data)
    for hexed in ["fe ff 00 41", "ff fe 41 00", "ff fe 00 00 41 00 00 00"]:
        w.octets(cases, "byte-order-marks", bytes.fromhex(hexed))


def positions(w: Writer) -> None:
    cases = w.family(
        "positions",
        "Octets that are no UTF-8 after characters of each width, so that the index counts their"
        " octets, and more than one fault, refused at the first.",
    )
    faults = [b"\xff", b"\x80", b"\xc0\xaf", b"\xe2\x82", b"\xe2\x82A", b"\xed\xa0\x80", b"\xf4\x90"]  # fmt: skip
    for prefix in ("A", "\u00e9", "\u20ac", GRIN, "a\u00e9\u20ac" + GRIN, "\u20ac" * 100):
        for fault in faults:
            w.octets(cases, f"after-{width(ord(prefix[0]))}", prefix.encode() + fault)
            w.octets(cases, f"between-{width(ord(prefix[0]))}", prefix.encode() + fault + b"z")
    for hexed in ["41 ff 80", "c0 ff", "e2 82 ff", "f0 9f 98 80 ed a0 80", "80 e2 82", "e2 82 e2 82",
                  "f0 9f 98 e2 82 ac f0 9f", "ed a0 80 e2 82", "41 e2 82 ac f4 90 80 80 c3",
                  "c3 a9 c3", "e2 82 ac e2 82 ac e2"]:  # fmt: skip
        w.octets(cases, "two-faults", bytes.fromhex(hexed))


def replacement_character(w: Writer) -> None:
    cases = w.family(
        "replacement-character",
        "Octets that encode U+FFFD itself, which are UTF-8, beside the characters next to it, after"
        " runs of ASCII of every length about eight, and before and after octets that are no UTF-8,"
        " so that a reader whose host's decoder writes U+FFFD for what it cannot read tells the two"
        " apart.",
    )
    fffd = "\ufffd".encode()
    for i, data in enumerate([fffd, b"a" + fffd + b"b", fffd * 3, fffd + "\ufffc\ufffe\uffff".encode(),
                              "\u00e9".encode() + fffd + GRIN.encode()]):  # fmt: skip
        w.octets(cases, f"accepted-{i + 1}", data)
    for n in range(6, 18):
        w.octets(cases, f"after-ascii-{n}", b"x" * n + fffd)
    for i, hexed in enumerate(["ef bf", "ef", "ef bf bd ff", "ff ef bf bd", "ef bf bd ed a0 80",
                               "ef bf bd ef bf", "ef bf bd 80", "78 78 78 78 78 78 78 ef bf bd c0 af"]):  # fmt: skip
        w.octets(cases, f"refused-{i + 1}", bytes.fromhex(hexed))


# The families of texts


LENGTH_TEXTS = ["", "a", "\x00", "\x7f", "\u0080", "\u00e9", "\u07ff", "\u0800", "\u20ac",
                "\ud7ff", "\ue000", "a\ufeff", "\ufffd", "\uffff", "\U00010000", GRIN,
                "\U0010ffff", "abc", "a\u00e9\u20ac" + GRIN, GRIN * 3, "\u00e9" * 40,
                "a\u00e9\u20ac" + GRIN * 2 + "z", ("x\u00e9\u20ac" + GRIN) * 250]  # fmt: skip


def lengths(w: Writer) -> None:
    cases = w.family(
        "lengths",
        "Texts of characters of each width and at each edge of a width, counted in code points,"
        " in the UTF-8 octets of the text, and in the UTF-16 units those octets decode to.",
    )
    for i, text in enumerate(LENGTH_TEXTS):
        w.text(cases, f"text-{i + 1}", text,
               ("code-points", "utf8-octets", "utf16-units", "first-lone-surrogate"))  # fmt: skip


LONE_TEXTS = [[0xD800], [0xDBFF], [0xDC00], [0xDFFF], [0x61, 0xD800], [0xD800, 0x61],
              [0x61, 0xDC00, 0x62], [0xDC00, 0xD800], [0xD800, 0xD800], [0xDFFF, 0xDFFF],
              [0x1F600, 0xDC00], [0xD800, 0x1F600], [0xD83D, 0x78], [0x78, 0xDE00],
              [0xD7FF, 0xDFFF, 0xD800, 0xE000], [0x61] * 50 + [0xDBFF] + [0x62] * 50,
              [0xE9, 0x20AC, 0x1F600, 0xDFFF], [0x1F600] * 3 + [0xD800] + [0x1F600] * 3,
              [0xDC00, 0x61, 0xD800], [0xDBFF] * 5]  # fmt: skip


def lone_surrogates(w: Writer) -> None:
    cases = w.family(
        "lone-surrogates",
        "Texts holding a surrogate that pairs with none, high or low, alone and beside letters,"
        " pairs and each other, each counted as one code point and found where it first is.",
    )
    for i, text in enumerate(LONE_TEXTS):
        group = f"text-{i + 1}"
        w.text(cases, group, text, ("code-points", "first-lone-surrogate"))
        count = len(text)
        for limit in sorted({0, count - 1, count, count + 1, 2 * count}):
            w.bound(cases, group, "code-points-more-than", text, limit)
            w.bound(cases, group, "code-points-fewer-than", text, limit)


def limits(top: int, edges: set[int], sweep: bool) -> list[int]:
    """Every limit from 0 to two past ``top`` where ``sweep``; otherwise ``edges`` and the one
    either side of each. The extremes in both, and no limit below 0."""
    chosen = set(range(top + 3)) if sweep else {e + d for e in edges for d in (-1, 0, 1)}
    return sorted(c for c in chosen | set(EXTREMES) if c >= 0)


def ceil4(n: int) -> int:
    return -(-n // 4)


BOUND_TEXTS = {"empty": "", "a": "a", "e-acute": "\u00e9", "euro": "\u20ac", "grin": GRIN,
               "ab": "ab", "mixed": "a\u00e9\u20ac" + GRIN, "grins": GRIN * 3,
               "e-acutes": "\u00e9" * 3, "euros": "\u20ac" * 4, "letters": "abcdefgh",
               "long-grins": GRIN * 20, "long-mixed": ("ab\u00e9\u20ac" + GRIN) * 60,
               "long-ascii": "a" * 300, "long-euros": "\u20ac" * 100}  # fmt: skip
BOUND_OCTETS = {"ff": "ff", "cut": "e2 82", "grin-ff": "f0 9f 98 80 ff",
                "surrogates": "ed a0 80 ed a0 80", "grins-80": "f0 9f 98 80 f0 9f 98 80 80",
                "cut-grins": "f0 9f 98 f0 9f 98 f0 9f 98", "long": " ".join(["f0 9f 98 80"] * 30 + ["ff"] * 30)}  # fmt: skip


def bounds(w: Writer) -> None:
    cases = w.family(
        "bounds",
        "Whether a text, or octets, holds more or fewer code points than a limit, and a text more"
        " or fewer UTF-8 octets, at every limit about the count, where its units alone settle it,"
        " below zero and at the extremes.",
    )
    for name, text in BOUND_TEXTS.items():
        cps = lc.code_points(text)
        units = len(text.encode("utf-16-le")) // 2
        octets = len(text.encode())
        sweep = octets <= 16
        top = max(octets, units)
        edges = {len(cps), -(-units // 2), units, ceil4(octets), octets, 0}
        for fmt in ("code-points-more-than", "code-points-fewer-than"):
            for limit in limits(top, edges, sweep):
                w.bound(cases, name, fmt, text, limit)
        edges = {octets, units, 3 * units, 0}
        for fmt in ("utf8-octets-more-than", "utf8-octets-fewer-than"):
            for limit in limits(max(octets, 3 * units), edges, sweep):
                w.bound(cases, name, fmt, text, limit)
    for name, hexed in BOUND_OCTETS.items():
        data = bytes.fromhex(hexed)
        count = decoded(data).code_points
        edges = {count, ceil4(len(data)), len(data), 0}
        for fmt in ("code-points-more-than", "code-points-fewer-than"):
            for limit in limits(len(data), edges, len(data) <= 16):
                w.bound(cases, f"octets-{name}", fmt, data, limit)


def choice_negative_limit(w: Writer) -> None:
    cases = w.family(
        "choice-negative-limit",
        "Bounds at a limit below zero, which every count is more than and none fewer than, of"
        " texts and octets, the extremes among them.",
    )
    texts = {"empty": "", "a": "a", "grin": GRIN, "mixed": "a\u00e9\u20ac" + GRIN, "lone": [0xD800]}
    for name, text in texts.items():
        for fmt in (*MORE, *FEWER):
            if fmt.startswith("utf8") and name == "lone":
                continue
            for limit in NEGATIVE:
                w.bound(cases, name, fmt, text, limit)
    for name, hexed in {"ff": "ff", "cut": "e2 82"}.items():
        for fmt in ("code-points-more-than", "code-points-fewer-than"):
            for limit in NEGATIVE:
                w.bound(cases, f"octets-{name}", fmt, bytes.fromhex(hexed), limit)


def choice_lone_surrogate_octets(w: Writer) -> None:
    cases = w.family(
        "choice-lone-surrogate-octets",
        "Texts holding a lone surrogate, which no UTF-8 encodes, counted in UTF-8 octets as the"
        " three of the U+FFFD written in its place, and bounded so.",
    )
    for i, text in enumerate(LONE_TEXTS):
        group = f"text-{i + 1}"
        w.text(cases, group, text, ("utf8-octets",))
        octets = sum(map(width, text))
        for limit in sorted({0, octets - 3, octets - 1, octets, octets + 1, 3 * len(text)}):
            w.bound(cases, group, "utf8-octets-more-than", text, limit)
            w.bound(cases, group, "utf8-octets-fewer-than", text, limit)


def edges_of_escaped() -> list[int]:
    """The first and last code point of each escaped range, and each either side of it."""
    edges = set()
    for first, last in ESCAPED:
        edges |= {first - 1, first, last, last + 1}
    return sorted(e for e in edges if 0 <= e <= 0x10FFFF)


# The quotation's texts and octets, which the escape reads too.
RESERVED_POINTS = [0x2065, *range(0xFFF0, 0xFFF9), 0xE0000, 0xE0002, 0xE001F, 0xE0080, 0xE00FF,
                   0xE0100, 0xE01EF, 0xE01F0, 0xE0FFE, 0xE0FFF]  # fmt: skip
# Written as themselves: no-break and ideographic spaces, two fillers that are not default
# ignorable (Devanagari gap, Po; Khitan small script, Mn), U+FFFD, noncharacters, a private-use
# character, the last code point, a combining accent, a grin and an apostrophe.
AS_ITSELF = [0xA0, 0x3000, 0xA8F9, 0x16FE4, 0xFFFD, 0xFFFE, 0xFFFF, 0xE000, 0x10FFFF, 0x301,
             0x1F600, 0x27]  # fmt: skip
MIXED = "\u0007\u0085\u200b\U000e0001\u2028\u2029\u115f\u3164\uffa0\u034f\ufe0f\u00e9"
ESCAPE_TEXTS = ["", "a", '"', "\\", "\"\\'", "a\nb", "tab\there", MIXED,
                [0x7, 0xD800, 0x61, 0xDC00], "\u202eevil\u202c", "\u2066x\u2069", "a\u200db",
                "\ufeffbom", "\U000e0041\U000e007f", "\U0001d173x\U0001d17a",
                "\U000110bd\U000110cd", "\U00013430", "\U0001bca0"]  # fmt: skip
BOUND_QUOTED = ["a" * 39, "a" * 40, "a" * 41, "a" * 39 + GRIN, "a" * 39 + GRIN + "b",
                "a" * 40 + GRIN, "a" * 39 + "\n", "a" * 39 + "\n" + "b", "a" * 40 + "\n",
                [0x61] * 39 + [0xD800], [0x61] * 39 + [0xD800, 0x62], [0x61] * 40 + [0xDC00],
                GRIN * 40, GRIN * 41, "\x00" * 40, "\x00" * 41, "\u20ac" * 45,
                "\u0007" + "a" * 1000, "\U000e0001" * 41]  # fmt: skip
QUOTED_OCTETS = ["ff", "61 62 ff 63", "ed a0 80 21", "e2 82 41", "c0 af", "f4 90 80 80",
                 "80 80", "e2 82", "f0 9f 98", "ed a0 bd ed b8 80", "fe ff", "c2", "41 e2 82 ac c3",
                 "e2 80 8b", "e2 80 ae", "ef bb bf", "22 5c", "0a 0d 09"]  # fmt: skip
BOUND_OCTETS_QUOTED = [b"\xff" * 39, b"\xff" * 40, b"\xff" * 41, b"a" * 39 + b"\xe2\x82",
                       b"a" * 39 + b"\xe2\x82A", b"a" * 39 + b"\xe2\x82\xff",
                       (GRIN * 40).encode() + b"\xff", (GRIN * 41).encode(), b"\xed\xa0\x80" * 14,
                       b"\xf0\x9f\x98" * 40 + b"\xff", b"\xf0\x9f\x98" * 41]  # fmt: skip
QUOTED_POOL = [0x22, 0x5C, 0x0A, 0x7F, 0x85, 0xAD, 0x200B, 0x2028, 0x202E, 0x2065, 0xFEFF,
               0xFFF9, 0xE0001, 0xE0100, 0xD800, 0xDC00, 0x61, 0x7A, 0xE9, 0x20AC, 0x1F600,
               0x3164]  # fmt: skip


def quoted_sample(rng: random.Random, longest: int) -> list[int]:
    """Code points drawn from the pool, no high surrogate directly before a low one."""
    cps: list[int] = []
    for _ in range(rng.randrange(longest)):
        c = rng.choice(QUOTED_POOL)
        if cps and 0xD800 <= cps[-1] <= 0xDBFF and 0xDC00 <= c <= 0xDFFF:
            c = 0x61
        cps.append(c)
    return cps


def choice_quotation(w: Writer) -> None:
    cases = w.family(
        "choice-quotation",
        "Quotations of texts and of octets: the forty code points written and the ellipsis after,"
        " each escaped range at its edges and either side, the reserved ranges, the form of an"
        " escape, and octets that are no UTF-8, each maximal subpart one U+FFFD.",
    )
    for c in edges_of_escaped():
        w.text(cases, "edges", [c], ("quotation",))
    for c in RESERVED_POINTS:
        w.text(cases, "reserved", [c], ("quotation",))
    for c in AS_ITSELF:
        w.text(cases, "as-itself", [c], ("quotation",))
    for text in ESCAPE_TEXTS:
        w.text(cases, "escapes", text, ("quotation",))
    for text in BOUND_QUOTED:
        w.text(cases, "bound", text, ("quotation",))
    for hexed in QUOTED_OCTETS:
        w.octets(cases, "octets", bytes.fromhex(hexed), ("quotation",))
    for data in BOUND_OCTETS_QUOTED:
        w.octets(cases, "octets-bound", data, ("quotation",))
    rng = random.Random(0x40)
    for _ in range(60):
        w.text(cases, "sampled", quoted_sample(rng, 60), ("quotation",))
    for _ in range(40):
        w.octets(cases, "sampled-octets", random_octets(rng), ("quotation",))


def choice_byte_order_mark(w: Writer) -> None:
    cases = w.family(
        "choice-byte-order-mark",
        "Octets that begin with EF BB BF, UTF-8's byte order mark, decoded as the U+FEFF it is and"
        " kept, alone, before a character, twice, cut short, and not at the start.",
    )
    for hexed in ["ef bb bf", "ef bb bf 41", "ef bb bf ef bb bf", "ef bb bf f0 9f 98 80", "ef bb",
                  "ef bb bf ff", "41 ef bb bf"]:  # fmt: skip
        w.octets(cases, "octets", bytes.fromhex(hexed))
    w.text(cases, "text", "\ufeffa", ("utf16-units",))
    for limit in (0, 1, 2):
        w.bound(cases, "text", "code-points-more-than", "\ufeffa", limit)
        w.bound(cases, "text", "code-points-fewer-than", "\ufeffa", limit)


# Sampled

ADVERSARIAL = [0x00, 0x41, 0x7F, 0x80, 0x8F, 0x90, 0x9F, 0xA0, 0xBF, 0xC0, 0xC1, 0xC2, 0xDF, 0xE0,
               0xE1, 0xEC, 0xED, 0xEE, 0xEF, 0xF0, 0xF1, 0xF3, 0xF4, 0xF5, 0xF7, 0xF8, 0xFF]  # fmt: skip


def random_octets(rng: random.Random) -> bytes:
    """Random octets, octets at the edges of Table 3-7, or the UTF-8 of random code points with an
    octet changed."""
    n = rng.randrange(13)
    kind = rng.randrange(3)
    if kind == 0:
        return bytes(rng.randrange(256) for _ in range(n))
    if kind == 1:
        return bytes(rng.choice(ADVERSARIAL) if rng.randrange(2) else 0x80 + rng.randrange(0x40)
                     for _ in range(n))  # fmt: skip
    cps = [rng.randrange(0x110000) for _ in range(rng.randrange(5))]
    data = bytearray("".join(chr(0x78 if is_lone(c) else c) for c in cps).encode())
    if data and rng.randrange(2):
        data[rng.randrange(len(data))] = rng.choice(ADVERSARIAL)
    return bytes(data)


def random_text(rng: random.Random) -> list[int]:
    cps: list[int] = []
    for _ in range(rng.randrange(16)):
        kind = rng.randrange(6)
        if kind == 0:
            c = rng.randrange(0x80)
        elif kind == 1:
            c = rng.randrange(0x80, 0x800)
        elif kind == 2:
            c = rng.randrange(0x800, 0x10000)
        elif kind == 3:
            c = rng.randrange(0x10000, 0x110000)
        elif kind == 4:
            c = rng.choice([0xD800, 0xDBFF, 0xDC00, 0xDFFF, 0xD83D, 0xDE00])
        else:
            c = rng.choice([0x7F, 0x80, 0x7FF, 0x800, 0xFFFF, 0x10000, 0x10FFFF, 0xFFFD])
        if cps and 0xD800 <= cps[-1] <= 0xDBFF and 0xDC00 <= c <= 0xDFFF:
            c = 0x41
        cps.append(c)
    return cps


def sampled(w: Writer) -> None:
    cases = w.family(
        "sampled",
        "Octets and texts drawn at random from a fixed seed: octets of any value, at the edges of"
        " Table 3-7, and the UTF-8 of random characters with an octet changed; texts of each width,"
        " lone surrogates among them; each counted, judged and bounded about its count.",
    )
    rng = random.Random(0x1F600)
    for _ in range(200):
        data = random_octets(rng)
        w.octets(cases, "octets", data)
        count = decoded(data).code_points
        limit = max(0, count + rng.choice([-1, 0, 1]))
        w.bound(cases, "octets", "code-points-more-than", data, limit)
        w.bound(cases, "octets", "code-points-fewer-than", data, limit)
    for _ in range(200):
        cps = random_text(rng)
        lone = any(map(is_lone, cps))
        formats = ("code-points", "first-lone-surrogate")
        if not lone:
            formats += ("utf8-octets", "utf16-units")
        w.text(cases, "texts", cps, formats)
        limit = max(0, len(cps) + rng.choice([-1, 0, 1]))
        w.bound(cases, "texts", "code-points-more-than", cps, limit)
        w.bound(cases, "texts", "code-points-fewer-than", cps, limit)
        if not lone:
            limit = max(0, sum(map(width, cps)) + rng.choice([-1, 0, 1]))
            w.bound(cases, "texts", "utf8-octets-more-than", cps, limit)
            w.bound(cases, "texts", "utf8-octets-fewer-than", cps, limit)


# The families of indexes

INDEX_TEXTS = {"empty": "", "ascii": "index", "e-acute": "\u00e9", "euro": "\u20ac", "grin": GRIN,
               "widths": "a\u00e9\u20ac" + GRIN, "first": GRIN + "ab", "middle": "a" + GRIN + "b",
               "last": "ab" + GRIN, "grins": GRIN * 3,
               "edges": "\x7f\u0080\u07ff\u0800\uffff\U00010000\U0010ffff",
               "mixed": "z" + GRIN + "\u00e9a\u20ac" + GRIN}  # fmt: skip
INDEX_LONE = [[0xD800], [0xDFFF], [0x61, 0xD800, 0x62], [0xDC00, 0xD800], [0xD800, 0xD800],
              [0xDBFF, 0x1F600], [0x1F600, 0xDC00], [0xD83D, 0x61, 0xDE00],
              [0xE9, 0xDFFF, 0x20AC, 0x1F600, 0xD800]]  # fmt: skip
# Octets that are no UTF-8, alone and between characters: subparts of one octet each, a subpart of
# two before a letter, a subpart of three cut at the end, and an overlong form of two subparts.
INDEX_FAULTS = {"ed-a0-80": "ed a0 80", "e2-82-41": "e2 82 41", "f0-9f-98": "f0 9f 98",
                "c0-af": "c0 af"}  # fmt: skip


# A first character that is a fault: octets that begin no sequence, maximal subparts of one, two
# and three octets, and a lone surrogate of each half.
FAULT_FIRST_OCTETS = {"80": "80 41", "bf": "bf 41", "c0-af": "c0 af", "ed-a0-80": "ed a0 80",
                      "f0-9f-98": "f0 9f 98", "e2-82-41": "e2 82 41"}  # fmt: skip
FAULT_FIRST_TEXTS = {"dc00": [0xDC00, 0x61], "d800": [0xD800, 0x61]}


def fault_first(w: Writer, cases: list[dict], formats, which: str) -> None:
    for name, text in FAULT_FIRST_TEXTS.items():
        if set(formats) & set(TEXT_INDEXES):
            w.indexes(cases, f"first-{name}", text, TEXT_INDEXES, which, first=True)
    for name, hexed in FAULT_FIRST_OCTETS.items():
        if set(formats) & set(OCTET_INDEXES):
            data = bytes.fromhex(hexed)
            w.indexes(cases, f"first-{name}", data, OCTET_INDEXES, which, first=True)


def index_octets() -> dict[str, bytes]:
    out = {}
    for name, hexed in INDEX_FAULTS.items():
        out[name] = bytes.fromhex(hexed)
        out[f"between-{name}"] = "\u00e9".encode() + bytes.fromhex(hexed) + GRIN.encode()
    out["all"] = bytes.fromhex(" ".join(INDEX_FAULTS.values()))
    return out


def utf16_indexes(w: Writer) -> None:
    cases = w.family(
        "utf16-indexes",
        "The UTF-16 index of each code-point index of a text and the code-point index of each UTF-16"
        " index before a character, the end among them, of characters of each width, supplementary"
        " characters first, between and last, and lone surrogates, first among them.",
    )
    for name, text in INDEX_TEXTS.items():
        w.indexes(cases, name, text, TEXT_INDEXES, "at")
    for i, text in enumerate(INDEX_LONE):
        w.indexes(cases, f"lone-{i + 1}", text, TEXT_INDEXES, "at")
    fault_first(w, cases, TEXT_INDEXES, "at")


def octet_indexes(w: Writer) -> None:
    cases = w.family(
        "octet-indexes",
        "The octet index of each code-point index of a text's UTF-8, or of octets that are no"
        " UTF-8, and the code-point index of each octet index that starts a sequence or a maximal"
        " subpart, the end among them, each maximal subpart one code point, first among them.",
    )
    for name, text in INDEX_TEXTS.items():
        w.indexes(cases, name, text, OCTET_INDEXES, "at")
    for name, data in index_octets().items():
        w.indexes(cases, f"octets-{name}", data, OCTET_INDEXES, "at")
    fault_first(w, cases, OCTET_INDEXES, "at")


def out_of_range_indexes(w: Writer) -> None:
    cases = w.family(
        "out-of-range-indexes",
        "Each index format at -1, at one past the end, and at the extremes of a 32-bit index, of"
        " the empty text, of texts of each width, of a lone surrogate and of octets that are no"
        " UTF-8.",
    )
    for name in ("empty", "ascii", "grin", "mixed"):
        w.indexes(cases, name, INDEX_TEXTS[name], (*TEXT_INDEXES, *OCTET_INDEXES), "out")
    w.indexes(cases, "lone", [0x61, 0xD800], TEXT_INDEXES, "out")
    for name in ("e2-82-41", "f0-9f-98"):
        w.indexes(cases, f"octets-{name}", bytes.fromhex(INDEX_FAULTS[name]), OCTET_INDEXES, "out")


def choice_inside_character(w: Writer) -> None:
    cases = w.family(
        "choice-inside-character",
        "An index that stands inside a character, answered with the character it falls in:"
        " between the halves of a surrogate pair, and at each octet within a sequence of two, three"
        " and four octets and within a maximal subpart, a first character among them, of the texts"
        " and octets the index families read.",
    )
    for name, text in INDEX_TEXTS.items():
        w.indexes(cases, name, text, (*TEXT_INDEXES, *OCTET_INDEXES), "inside")
    for i, text in enumerate(INDEX_LONE):
        w.indexes(cases, f"lone-{i + 1}", text, TEXT_INDEXES, "inside")
    for name, data in index_octets().items():
        w.indexes(cases, f"octets-{name}", data, OCTET_INDEXES, "inside")
    texts, octets = sampled_index_subjects()
    for text in texts:
        formats = TEXT_INDEXES if any(map(is_lone, text)) else (*TEXT_INDEXES, *OCTET_INDEXES)
        w.indexes(cases, "sampled", text, formats, "inside")
    for data in octets:
        w.indexes(cases, "sampled-octets", data, OCTET_INDEXES, "inside")
    fault_first(w, cases, (*TEXT_INDEXES, *OCTET_INDEXES), "inside")


def sampled_index_subjects() -> tuple[list[list[int]], list[bytes]]:
    rng = random.Random(0x2194)
    return [random_text(rng) for _ in range(20)], [random_octets(rng) for _ in range(20)]


def sampled_indexes(w: Writer) -> None:
    cases = w.family(
        "sampled-indexes",
        "Texts and octets drawn at random from a fixed seed, lone surrogates and maximal subparts"
        " among them, each converted at every index before a character and at the end.",
    )
    texts, octets = sampled_index_subjects()
    for text in texts:
        formats = TEXT_INDEXES if any(map(is_lone, text)) else (*TEXT_INDEXES, *OCTET_INDEXES)
        w.indexes(cases, "texts", text, formats, "at")
    for data in octets:
        w.indexes(cases, "octets", data, OCTET_INDEXES, "at")


# The families of code points: a name, and stepping by one

NAMED = [0x0, 0x41, 0x7F, 0x80, 0xFF, 0x100, 0x7FF, 0x800, 0xABC, 0xFFF, 0x1000, 0xABCD, 0xD7FF,
         0xD800, 0xDBFF, 0xDC00, 0xDFFF, 0xE000, 0xFFFD, 0xFFFF, 0x10000, 0x1F600, 0xABCDE,
         0xFFFFF, 0x100000, 0x10FFFF, -1, -2, 0x110000, 0x110001, 0x1000000, -(2**31),
         2**31 - 1]  # fmt: skip


def code_point_names(w: Writer) -> None:
    cases = w.family(
        "code-point-names",
        "A code point written as U+ and at least four upper-case hexadecimal digits: the least,"
        " each edge of a width, the surrogates and the greatest, and below 0, past U+10FFFF and at"
        " the extremes of a 32-bit integer, refused.",
    )
    for c in NAMED:
        w.name(cases, "code-points" if 0 <= c <= 0x10FFFF else "out-of-range", c)


# Lone halves at the start, in the middle and at the end, beside pairs and each other.
STEP_LONE = [*INDEX_LONE, [0xD800, 0x61], [0xDC00, 0x61], [0x61, 0xDC00, 0x62], [0x61, 0xDC00],
             [0x61, 0xD800], [0xDBFF, 0x10FFFF], [0x10FFFF, 0xDFFF],
             [0xDC00, 0x1F600, 0xD800]]  # fmt: skip


def step_subjects() -> list[tuple[str, object]]:
    return [*INDEX_TEXTS.items(), *((f"lone-{i + 1}", t) for i, t in enumerate(STEP_LONE))]


def steps(w: Writer) -> None:
    cases = w.family(
        "steps",
        "The code point at and before each UTF-16 index of a text, and the index after and before"
        " it, at every index but a pair's middle: ASCII, characters of each width, pairs first,"
        " between and last, and lone surrogates of each half at each place.",
    )
    for name, text in step_subjects():
        w.steps(cases, name, text, "at")


def out_of_range_steps(w: Writer) -> None:
    cases = w.family(
        "out-of-range-steps",
        "Each step at an index it refuses, of -1, 0, the end, one past it and the extremes of a"
        " 32-bit index: of the empty text, of texts of each width and of lone surrogates.",
    )
    for name in ("empty", "ascii", "grin", "mixed", "first", "last"):
        w.steps(cases, name, INDEX_TEXTS[name], "out")
    for name, text in {"high": [0xD800], "low": [0xDC00], "halves": [0xDC00, 0xD800]}.items():
        w.steps(cases, f"lone-{name}", text, "out")


def step_samples() -> list[list[int]]:
    rng = random.Random(0x10FFFF)
    return [random_text(rng) for _ in range(30)]


def choice_step_inside_pair(w: Writer) -> None:
    cases = w.family(
        "choice-step-inside-pair",
        "Each step at the index between a surrogate pair's halves, which reads the half it meets as"
        " itself and is not rounded to the pair's start, of the texts the step families read.",
    )
    for name, text in step_subjects():
        w.steps(cases, name, text, "inside")
    for text in step_samples():
        w.steps(cases, "sampled", text, "inside")


def sampled_steps(w: Writer) -> None:
    cases = w.family(
        "sampled-steps",
        "Texts drawn at random from a fixed seed, lone surrogates and pairs among them, each"
        " stepped at every index but a pair's middle.",
    )
    for text in step_samples():
        w.steps(cases, "texts", text, "at")


def choice_escape(w: Writer) -> None:
    cases = w.family(
        "choice-escape",
        "Escapes of texts and of octets, as a quotation writes them with no quotes and no bound:"
        " each escaped range at its edges and either side, the reserved ranges, code points written"
        " as themselves, texts past forty code points, and octets that are no UTF-8.",
    )
    for c in edges_of_escaped():
        w.text(cases, "edges", [c], ("escape",))
    for c in RESERVED_POINTS:
        w.text(cases, "reserved", [c], ("escape",))
    for c in AS_ITSELF:
        w.text(cases, "as-itself", [c], ("escape",))
    for text in ESCAPE_TEXTS:
        w.text(cases, "escapes", text, ("escape",))
    for text in [*BOUND_QUOTED, "a" * 81, "\x00" * 100, [0xDC00] * 45, ("\u202e" + GRIN) * 30]:
        w.text(cases, "long", text, ("escape",))
    for hexed in QUOTED_OCTETS:
        w.octets(cases, "octets", bytes.fromhex(hexed), ("escape",))
    for data in BOUND_OCTETS_QUOTED:
        w.octets(cases, "octets-long", data, ("escape",))
    rng = random.Random(0x5C)
    for _ in range(40):
        w.text(cases, "sampled", quoted_sample(rng, 100), ("escape",))
    for _ in range(30):
        w.octets(cases, "sampled-octets", random_octets(rng), ("escape",))


def main() -> None:
    lc.main_write(HERE, families)


if __name__ == "__main__":
    main()
