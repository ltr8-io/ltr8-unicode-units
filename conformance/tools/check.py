"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files, and
that the suite and the disputed cases are as ``write_cases.py`` writes them. It also works out every
answer of the suite again, by means of its own that share no code with the writer's two (The third
means, below). Exits 1 on any fault, naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked. It works out every answer of that
directory again, as it does the hub's.

Beside the contract it holds these rules of this hub's README: a case of a bound holds its limit,
and a case of an index format or a step its index; a case of ``code-point-name`` holds its code
point, and the empty text as its input; a case of a format that reads octets alone holds no text
that has none; an ``octets`` case holds octets that are not UTF-8; each refusal of ``utf8-text`` has
a case of ``utf8-maximal-subpart`` of the same octets, its id the same but for the format; the
family ``choice-inside-character`` holds exactly the cases whose index falls inside a character; and
the family ``choice-step-inside-pair`` exactly the cases of a step whose index falls between a
surrogate pair's halves. The capabilities of the hub's own are those ``write_cases.marks`` marks,
counted against the README's table.

No format of this hub writes a value as text, so no format is given a ``write``, and the shared
checker judges no write: the suite holds no ``value`` case, and the contract's check refuses one.

The third means. Octets are read by the definition of UTF-8 and not by a table of its octets: a
lead octet's high bits give its sequence's length, and a run of octets from it is the prefix of a
well-formed sequence where some scalar value of that length's range, not a surrogate and not
encoded in fewer octets, is encoded beginning with it. A maximal subpart is the longest such run;
the text a reader makes has one U+FFFD for each. A text's octets are its code points encoded bit by
bit, a lone surrogate as the three octets a surrogate's bits give, which are as many as U+FFFD's.
Quotations and escapes are written by the table of escaped code points that the README of the
directory checked states, read from it here, so that the README and its cases are held to each
other. Indexes are counted by walking the text's characters, steps by its UTF-16 units made from
each code point's bits, and a code point's name by Python's own formatting.
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ltr8cases as lc  # noqa: E402
import write_cases  # noqa: E402

LIMIT = lc.an_int(-lc.LARGEST)
BOUNDS = {
    "code-points-more-than": ("max", True),
    "code-points-fewer-than": ("min", True),
    "utf8-octets-more-than": ("max", False),
    "utf8-octets-fewer-than": ("min", False),
}
INDEX = lc.an_int(-(2**31), 2**31 - 1)
# Each index format, and whether it reads octets.
INDEXES = {
    "utf16-index-of-code-point": False,
    "code-point-index-of-utf16": False,
    "octet-index-of-code-point": True,
    "code-point-index-of-octet": True,
}
INSIDE = "choice-inside-character"
STEPS = ("code-point-at", "code-point-before", "next-code-point-index", "previous-code-point-index")
INSIDE_PAIR = "choice-step-inside-pair"
NAME = r"U\+([0-9A-F]{4}|[1-9A-F][0-9A-F]{4}|10[0-9A-F]{4})"
OCTETS_ALONE = (
    "utf16-units", "utf8-text", "utf8-maximal-subpart", "octet-index-of-code-point",
    "code-point-index-of-octet",
)  # fmt: skip
UTF8 = {"INVALID_START": True, "INVALID_CONTINUATION": True, "TRUNCATED": True}

SPEC = lc.Spec(
    {
        "code-points": lc.Format("code-points", octets=True, value=lc.an_int()),
        "utf8-octets": lc.Format("utf8-octets", value=lc.an_int()),
        "utf16-units": lc.Format("utf16-units", octets=True, value=lc.an_int()),
        **{
            name: lc.Format(name, octets=octets, whether=True, options={option: LIMIT})
            for name, (option, octets) in BOUNDS.items()
        },
        "first-lone-surrogate": lc.Format(
            "first-lone-surrogate",
            value=lc.an_object({"index": lc.an_int()}, frozenset({"index"})),
        ),
        "utf8-text": lc.Format("utf8-text", octets=True, reasons=UTF8, value=lc.a_string()),
        "utf8-maximal-subpart": lc.Format(
            "utf8-maximal-subpart", octets=True, value=lc.an_int(0, 3)
        ),
        "quotation": lc.Format("quotation", octets=True, value=lc.a_string()),
        **{
            name: lc.Format(
                name,
                octets=octets,
                options={"index": INDEX},
                reasons={"OUT_OF_RANGE": False},
                value=lc.an_int(),
            )
            for name, octets in INDEXES.items()
        },
        "code-point-name": lc.Format(
            "code-point-name",
            options={"code_point": INDEX},
            reasons={"OUT_OF_RANGE": False},
            value=lc.a_string(NAME),
        ),
        **{
            name: lc.Format(
                name,
                options={"index": INDEX},
                reasons={"OUT_OF_RANGE": False},
                value=lc.an_int(0, 0x10FFFF) if name.startswith("code-point") else lc.an_int(),
            )
            for name in STEPS
        },
        "escape": lc.Format("escape", octets=True, value=lc.a_string()),
    },
    marks=write_cases.marks,
)

# The third means: this checker's own working of every answer.

QUOTED = 40  # the code points a quotation writes before its `...`
REFUSED = {"refused": {"reason": "OUT_OF_RANGE"}}
# The scalar values each length of a sequence encodes in its shortest form.
SHORTEST = {2: (0x80, 0x7FF), 3: (0x800, 0xFFFF), 4: (0x10000, 0x10FFFF)}
ESCAPED_TABLE = "| Escaped | What they are |"
CODE_POINT = re.compile(r"U\+([0-9A-F]{4,6})(?: to U\+([0-9A-F]{4,6}))?")


def leading_ones(octet: int) -> int:
    ones = 0
    while ones < 8 and octet & (0x80 >> ones):
        ones += 1
    return ones


def sequence_length(lead: int) -> int:
    """The octets of the sequence ``lead`` begins, by its high bits; 0 where it begins none."""
    ones = leading_ones(lead)
    return 1 if ones == 0 else ones if 2 <= ones <= 4 else 0


def begins_a_sequence(run: bytes, length: int) -> bool:
    """Whether some scalar value encoded in ``length`` octets, in its shortest form, is encoded
    beginning with ``run``: every octet after the lead is 10xxxxxx, and the values the run leaves
    open are an interval that meets that length's range outside the surrogates."""
    if any(leading_ones(octet) != 1 for octet in run[1:]):
        return False
    value = run[0] & (0xFF >> (length + 1))
    for octet in run[1:]:
        value = value << 6 | octet & 0x3F
    open_bits = 6 * (length - len(run))
    least, most = value << open_bits, (value << open_bits) | ((1 << open_bits) - 1)
    low, high = max(least, SHORTEST[length][0]), min(most, SHORTEST[length][1])
    return low <= high and not (low >= 0xD800 and high <= 0xDFFF)


def read_octets(data: bytes) -> tuple[list[int], list[int], tuple[str, int, int] | None]:
    """The code points of the text octets decode to, a U+FFFD for each maximal subpart; the octet
    each starts at; and the first refusal, as its reason, its index and its subpart's length."""
    points: list[int] = []
    starts: list[int] = []
    refusal = None
    at = 0
    while at < len(data):
        starts.append(at)
        length = sequence_length(data[at])
        if length == 1:
            points.append(data[at])
            at += 1
            continue
        run = 0
        while length and run < length and at + run < len(data):
            if not begins_a_sequence(data[at : at + run + 1], length):
                break
            run += 1
        if length and run == length:
            value = data[at] & (0xFF >> (length + 1))
            for octet in data[at + 1 : at + length]:
                value = value << 6 | octet & 0x3F
            points.append(value)
            at += length
            continue
        if run == 0:
            reason, run = "INVALID_START", 1
        elif at + run == len(data):
            reason = "TRUNCATED"
        else:
            reason = "INVALID_CONTINUATION"
        refusal = refusal or (reason, at, run)
        points.append(0xFFFD)
        at += run
    return points, starts, refusal


def encode(point: int) -> bytes:
    """A code point's UTF-8, bit by bit; a surrogate's bits give three octets, as U+FFFD's do."""
    if point < 0x80:
        return bytes([point])
    length = 2 if point < 0x800 else 3 if point < 0x10000 else 4
    lead = (0xF00 >> length) & 0xFF | point >> 6 * (length - 1)
    rest = [0x80 | point >> 6 * k & 0x3F for k in range(length - 2, -1, -1)]
    return bytes([lead, *rest])


def units_of(point: int) -> list[int]:
    """A code point's UTF-16 units: a supplementary character's two halves, any other itself."""
    if point < 0x10000:
        return [point]
    offset = point - 0x10000
    return [0xD800 + (offset >> 10), 0xDC00 + (offset & 0x3FF)]


def escaped_set(readme: Path) -> list[tuple[int, int]]:
    """The code points a quotation escapes, by the README's table under The quotation: the first
    and last of each range its rows' first cells name."""
    ranges = []
    within = False
    for line in readme.read_text(encoding="utf-8").splitlines():
        if line == ESCAPED_TABLE:
            within = True
        elif within and not line.startswith("|"):
            break
        elif within and not set(line) <= set("|-: "):
            first_cell = line.strip("|").split("|")[0]
            for first, last in CODE_POINT.findall(first_cell):
                ranges.append((int(first, 16), int(last or first, 16)))
    return ranges


def escape(points: list[int], escaped: list[tuple[int, int]]) -> str:
    out = []
    for point in points:
        if any(first <= point <= last for first, last in escaped):
            digits = f"{point:X}"
            out.append("\\u" + (digits.zfill(4) if point <= 0xFFFF else "{" + digits + "}"))
        else:
            out.append(chr(point))
    return "".join(out)


def character_at(sizes: list[int], index: int) -> int | None:
    """The character a unit index falls in or begins, by walking the characters' sizes; the count
    of characters at the end; None where the index is outside the text."""
    if index < 0:
        return None
    start = 0
    for number, size in enumerate(sizes):
        if index < start + size:
            return number
        start += size
    return len(sizes) if index == start else None


def step(units: list[int], fmt: str, index: int) -> dict:
    """A step's answer from the text's UTF-16 units, read from ``index`` and never rounded."""
    forward = fmt in ("code-point-at", "next-code-point-index")
    if forward and not 0 <= index < len(units):
        return REFUSED
    if not forward and not 1 <= index <= len(units):
        return REFUSED
    pair = units[index : index + 2] if forward else units[max(index - 2, 0) : index]
    whole = len(pair) == 2 and 0xD800 <= pair[0] < 0xDC00 and 0xDC00 <= pair[1] < 0xE000
    if not whole:
        pair = pair[:1] if forward else pair[-1:]
    point = 0x10000 + (pair[0] - 0xD800) * 0x400 + pair[1] - 0xDC00 if whole else pair[0]
    if fmt in ("code-point-at", "code-point-before"):
        return {"accepted": point}
    return {"accepted": index + len(pair) if forward else index - len(pair)}


def answer(case: dict, escaped: list[tuple[int, int]]) -> dict:
    """The answer this checker works out for a case, as the case would state it."""
    fmt, options = case["format"], case.get("options", {})
    if "octets" in case:
        points, starts, refusal = read_octets(bytes.fromhex(case["octets"]))
        data_length = len(case["octets"]) // 2
    else:
        points = lc.code_points(case["input"])
        data = b"".join(map(encode, points))
        # A format that reads octets alone reads the input's UTF-8, and no other reads octets.
        starts, refusal = read_octets(data)[1:] if fmt in OCTETS_ALONE else ([], None)
        data_length = len(data)
    if fmt == "code-points":
        return {"accepted": len(points)}
    if fmt == "utf16-units":
        return {"accepted": sum(len(units_of(p)) for p in points)}
    if fmt == "utf8-octets":
        return {"accepted": sum(len(encode(p)) for p in points)}
    if fmt in BOUNDS:
        option, _ = BOUNDS[fmt]
        count = len(points) if fmt.startswith("code-points") else len(b"".join(map(encode, points)))
        return {"accepted": count > options[option] if option == "max" else count < options[option]}
    if fmt == "first-lone-surrogate":
        lone = [i for i, p in enumerate(points) if 0xD800 <= p <= 0xDFFF]
        return {"accepted": {"index": lone[0]} if lone else {}}
    if fmt == "utf8-text":
        if refusal:
            return {"refused": {"reason": refusal[0], "index": refusal[1]}}
        return {"accepted": lc.text(points)}
    if fmt == "utf8-maximal-subpart":
        return {"accepted": refusal[2] if refusal else 0}
    if fmt == "quotation":
        more = "..." if len(points) > QUOTED else ""
        return {"accepted": '"' + escape(points[:QUOTED], escaped) + more + '"'}
    if fmt == "escape":
        return {"accepted": escape(points, escaped)}
    if fmt == "code-point-name":
        point = options["code_point"]
        return {"accepted": f"U+{point:04X}"} if 0 <= point <= 0x10FFFF else REFUSED
    index = options["index"]
    if fmt == "utf16-index-of-code-point":
        if not 0 <= index <= len(points):
            return REFUSED
        return {"accepted": sum(len(units_of(p)) for p in points[:index])}
    if fmt == "code-point-index-of-utf16":
        found = character_at([len(units_of(p)) for p in points], index)
        return REFUSED if found is None else {"accepted": found}
    if fmt == "octet-index-of-code-point":
        if not 0 <= index <= len(points):
            return REFUSED
        return {"accepted": [*starts, data_length][index]}
    if fmt == "code-point-index-of-octet":
        sizes = [b - a for a, b in itertools.pairwise([*starts, data_length])]
        found = character_at(sizes, index)
        return REFUSED if found is None else {"accepted": found}
    if fmt in STEPS:
        return step([u for p in points for u in units_of(p)], fmt, index)
    raise ValueError(f"no format {fmt}")


def stated(case: dict) -> dict:
    """The case's answer, a text as its code points so that its two ways of writing agree."""
    if "accepted" in case:
        value = case["accepted"]
        return {"accepted": lc.code_points(value) if lc.text_fault(value) is None else value}
    return {"refused": case.get("refused")}


def answer_faults(cases_dir: Path) -> list[str]:
    """Every case's answer, worked out again and held to the one it states."""
    faults = []
    readme = cases_dir / "README.md"
    escaped = escaped_set(readme) if readme.exists() else []
    if not escaped:
        faults.append("README.md: no table of the code points a quotation escapes")
    for path in lc.family_files(cases_dir):
        try:
            data = json.loads(path.read_bytes())
            cases = data["cases"]
        except (ValueError, TypeError, KeyError):
            continue  # the contract's check names it
        for case in cases if isinstance(cases, list) else []:
            where = f"{path.name}: case {case.get('id', '?') if isinstance(case, dict) else '?'}"
            try:
                worked = answer(case, escaped)
                if "accepted" in worked and lc.text_fault(worked["accepted"]) is None:
                    worked = {"accepted": lc.code_points(worked["accepted"])}
                if json.dumps(worked, sort_keys=True) != json.dumps(stated(case), sort_keys=True):
                    faults.append(f"{where}: worked out again, the answer is {worked}")
            except Exception as e:  # a case of any shape is named, never raised
                faults.append(f"{where}: its answer cannot be worked out again ({e!r})")
    return faults


def is_inside(case: dict) -> bool:
    """Whether a case's index, in UTF-16 units or octets, falls inside a character of its input."""
    fmt, index = case.get("format"), case.get("options", {}).get("index")
    if fmt not in ("code-point-index-of-utf16", "code-point-index-of-octet"):
        return False
    if type(index) is not int:
        return False
    if "octets" in case:
        data = bytes.fromhex(case["octets"])
        starts, end = read_octets(data)[1], len(data)
    else:
        cps = lc.code_points(case.get("input", ""))
        unit = lc.utf16_index if fmt == "code-point-index-of-utf16" else lc.utf8_index
        starts, end = [unit(cps, i) for i in range(len(cps))], unit(cps, len(cps))
    return 0 <= index < end and index not in starts


def is_inside_pair(case: dict) -> bool:
    """Whether a step's index falls between the halves of a surrogate pair of its input."""
    index = case.get("options", {}).get("index")
    if case.get("format") not in STEPS or type(index) is not int:
        return False
    cps = lc.code_points(case.get("input", ""))
    starts = {lc.utf16_index(cps, i) for i in range(len(cps))}
    return 0 < index < lc.utf16_index(cps, len(cps)) and index not in starts


def case_faults(case: dict, where: str, stem: str) -> list[str]:
    faults = []
    fmt = case.get("format")
    options = case.get("options", {})
    if fmt in BOUNDS and BOUNDS[fmt][0] not in options:
        faults.append(f"{where}: a bound with no {BOUNDS[fmt][0]}")
    if (fmt in INDEXES or fmt in STEPS) and "index" not in options:
        faults.append(f"{where}: {fmt} with no index")
    if fmt == "code-point-name" and "code_point" not in options:
        faults.append(f"{where}: {fmt} with no code_point")
    if fmt == "code-point-name" and case.get("input") != "":
        faults.append(f"{where}: {fmt} reads no text, and its input is the empty text")
    if is_inside(case) != (stem == INSIDE):
        faults.append(f"{where}: {INSIDE} has each index inside a character, no more")
    if is_inside_pair(case) != (stem == INSIDE_PAIR):
        faults.append(f"{where}: {INSIDE_PAIR} has each step inside a pair, no more")
    if fmt in OCTETS_ALONE and lc.holds_code_points(case.get("input")):
        faults.append(f"{where}: {fmt} reads octets alone, and the input has none")
    if (
        isinstance(case.get("octets"), str)
        and read_octets(bytes.fromhex(case["octets"]))[2] is None
    ):
        faults.append(f"{where}: its octets are UTF-8, and are stated as the text they encode")
    accepted = case.get("accepted")
    if fmt == "first-lone-surrogate" and isinstance(accepted, dict) and "index" in accepted:
        cps = lc.code_points(case.get("input", ""))
        if not (accepted["index"] < len(cps) and lc.is_surrogate(cps[accepted["index"]])):
            faults.append(f"{where}: the index is of no lone surrogate of the input")
    return faults


def hub_faults(cases_dir: Path) -> list[str]:
    """The README's rules the contract leaves to the hub."""
    faults = []
    by_id: dict[str, dict] = {}
    for path in lc.family_files(cases_dir):
        try:
            data = json.loads(path.read_bytes())
        except ValueError:
            continue  # the contract's check names it
        for case in data.get("cases", []) if isinstance(data, dict) else []:
            if not isinstance(case, dict):
                continue
            where = f"{path.name}: case {case.get('id', '?')}"
            by_id[str(case.get("id"))] = case
            try:
                faults += case_faults(case, where, path.stem)
            except Exception as e:  # a case of any shape is named, never raised
                faults.append(f"{where}: the README's rules cannot be held to it ({e!r})")
    for cid, case in by_id.items():
        if case.get("format") == "utf8-text" and "refused" in case:
            twin = by_id.get(cid.replace(".utf8-text.", ".utf8-maximal-subpart.", 1))
            if not twin or twin.get("octets", twin.get("input")) != case.get("octets"):
                faults.append(f"{cid}: no case of utf8-maximal-subpart of the same octets")
    return faults


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    faults = hub_faults(cases) + answer_faults(cases)
    for fault in faults[:200]:
        print(fault)
    if len(faults) > 200:
        print(f"... and {len(faults) - 200} more of the hub's rules and answers")
    # The shared check is given the hub's faults, so that its last line counts them with its own.
    try:
        lc.main_check(SPEC, cases, None if args.cases else write_cases.families, faults)
    except SystemExit as e:
        sys.exit(1 if faults or e.code else 0)


if __name__ == "__main__":
    main()
