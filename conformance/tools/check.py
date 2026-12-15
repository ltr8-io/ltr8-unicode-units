"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files, and
that the suite and the disputed cases are as ``write_cases.py`` writes them. Exits 1 on any fault,
naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.

Beside the contract it holds five rules of this hub's README: a case of a bound holds its limit,
and a case of an index format its index; a case of a format that reads octets alone holds no text
that has none; each refusal of ``utf8-text`` has a case of ``utf8-maximal-subpart`` of the same
octets, its id the same but for the format; and a refusal for ``INSIDE_CHARACTER`` is in the family
``choice-inside-character``, which holds no other case.
"""

from __future__ import annotations

import argparse
import json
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
# Each index format: whether it reads octets, and whether an index can stand inside a character.
INDEXES = {
    "utf16-index-of-code-point": (False, False),
    "code-point-index-of-utf16": (False, True),
    "octet-index-of-code-point": (True, False),
    "code-point-index-of-octet": (True, True),
}
INSIDE = "choice-inside-character"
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
                reasons={"OUT_OF_RANGE": False} | ({"INSIDE_CHARACTER": True} if inside else {}),
                value=lc.an_int(),
            )
            for name, (octets, inside) in INDEXES.items()
        },
    }
)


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
            fmt = case.get("format")
            by_id[str(case.get("id"))] = case
            if fmt in BOUNDS and BOUNDS[fmt][0] not in case.get("options", {}):
                faults.append(f"{where}: a bound with no {BOUNDS[fmt][0]}")
            if fmt in INDEXES and "index" not in case.get("options", {}):
                faults.append(f"{where}: an index format with no index")
            refused = case.get("refused")
            inside = isinstance(refused, dict) and refused.get("reason") == "INSIDE_CHARACTER"
            if inside != (path.stem == INSIDE):
                faults.append(f"{where}: {INSIDE} has each refusal inside a character, no more")
            if fmt in OCTETS_ALONE and lc.holds_code_points(case.get("input")):
                faults.append(f"{where}: {fmt} reads octets alone, and the input has none")
            accepted = case.get("accepted")
            if fmt == "first-lone-surrogate" and isinstance(accepted, dict) and "index" in accepted:
                cps = lc.code_points(case.get("input", ""))
                if not (accepted["index"] < len(cps) and lc.is_surrogate(cps[accepted["index"]])):
                    faults.append(f"{where}: the index is of no lone surrogate of the input")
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
    faults = hub_faults(cases)
    for fault in faults:
        print(fault)
    try:
        lc.main_check(SPEC, cases, None if args.cases else write_cases.families)
    except SystemExit as e:
        sys.exit(1 if faults or e.code else 0)


if __name__ == "__main__":
    main()
