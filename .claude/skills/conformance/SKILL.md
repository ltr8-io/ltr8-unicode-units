---
name: conformance
description:
  Hold the ports of ltr8-unicode-units to each other and to the Unicode Standard, and deal with
  what the suite finds - check the cases, run each port's reader, read a failure, reduce a
  difference, settle it by the standard, and get it fixed in the port that is wrong or listed as
  deliberate. Use when asked whether the ports agree or are aligned, before a merge that touches
  an answer the ports share, before a port's release, when a port is added, or when a port's
  behaviour is in doubt.
---

# Hold the ports to each other

`conformance/README.md` says what the suite is held to, and `conformance/cases/README.md` is the
contract. The stated cases are written, and each port's own test, its reader, asks them at the hub
commit the port pins. The comparison of ports is not written: section 5 is for when it is. Until
then a run is each port's reader, and a report says which commit of the hub each port pinned.

## 1. Run it

The suite itself, here:

```bash
python3 conformance/tools/write_cases.py --check   # the families are what the writer writes
python3 conformance/tools/check.py                 # the contract, the formats, the answers
ruff check conformance/tools && ruff format --check conformance/tools
```

A port's reader, in the port's directory, by its `CLAUDE.md`. The suite is fetched first: the
Java's `scripts/fetch-suite.sh` before `./gradlew build`, and the others'
`scripts/fetch-references.sh`. The Java's pin is `SUITE_PIN`, and the other four's is `HUB_PIN` in
that script. A reader runs **the port as it stands in its working tree**, so say which commit each
was at and whether its tree was clean.

To run a port against a case not yet on `main`: commit the change here on its branch, and push it,
since the TypeScript, the Go and the Rust fetch the commit from GitHub. The Java and the Python
read the sibling checkout of this hub where it holds the commit. Then, in the port, on a working
branch, set the pin to that commit's full SHA, fetch, and run the port's tests. The pin that
merges is a commit of this hub's `main`.

Report the commit each port pinned, the runtime each ran on, the count of cases each reader ran and
skipped for each capability it declares, and every failure.

## 2. A difference

1. **Reduce it.** Find the shortest text or octets that still differ. Ask each port directly,
   outside its reader, to rule the reader out.
2. **Read the standard**: Table 3-7 and section 3.9 of the Unicode Standard, the definition of the
   maximal subpart. Quote it. Fetch the text; do not answer from memory, and do not answer from what
   a port's comments say the standard says. Where the answer is the library's own choice (the
   `choice-` families), it is the owner's.
3. **Decide which port is wrong**, or that both are. Not by which is older, published, or agreed
   with by a third.
4. **Record it**: an issue here, with the reduction, each answer and the quotation, labelled
   `conformance` and with each port that is wrong.
5. **Get it fixed** in each port that is wrong: the work given to a worker with `/port-work`, and
   a pull request there that names this issue. The fix's test is the reduction, shown to fail
   without the fix.
6. **Run the readers again** on the branches before the merge, and on `main` after it.

## 3. A difference that is right

Where the difference is a language's idiom, or a host's own answer, it is deliberate only once
written down, in one change:

- an entry of `docs/differences.md`: what differs, why, whether it changes an answer;
- where a port cannot answer a case at all, a capability it declares lacking, with the row of the
  table in `docs/differences.md` and the mark on the cases that need it;
- where it changes an answer, a rule in the suite naming the entry, allowing that difference and
  nothing wider.

A rule or a declaration is never added to make a run pass.

## 4. A case

A defect the suite missed, found some other way, becomes a case with its stated answer: added in
`conformance/tools/write_cases.py`, at the end of its group, so that no id moves, with the families
written again and `check.py` passing. Its answer is worked out from the standard and never copied
from a port. The suite then holds every port to it, once the port's pin moves to a commit that has
it.

That the suite catches a wrong answer is shown by `ltr8cases.py plant --kind answer --out DIR`,
which writes a copy with wrong answers that a reader must fail and `check.py --cases DIR` must
report, since it works out every answer again, and `--kind layout`, which writes a copy with
breaches that `check.py --cases DIR` must report.

## 5. A new reader or a comparison

A new port's reader is written from `conformance/cases/README.md` alone (`docs/adding-a-port.md`,
Joining the suite). It is done when it passes every case it is asked, and a wrong answer planted in
a copy is shown to fail it.

The comparison of ports, with an adapter a port, is not written. When it is, `conformance/README.md`
gives its contract, and a new adapter is done when the comparison passes against the other ports
and a planted difference in its output is reported.
