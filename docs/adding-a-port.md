# Adding a port

A port is the library in another language: the same questions, answered in that language's idiom.

A new port is written from this repository: the contract,
[`conformance/cases/README.md`](../conformance/cases/README.md), the cases beside it,
[`surface.md`](surface.md) and [`differences.md`](differences.md). No port is the reference, and no
answer is taken from another port's code. A question that these do not answer is an issue here, and
is answered here for every port. How a port's repository is set up, and the lessons of the ports
before it, are ltr8-io-standards' `docs/port-setup.md`; what Python, Go and Rust answer for
themselves, and what the owner decided for them, is its `docs/unicode-units-ports.md`.

## Before any code

1. **An issue here, labelled `new port`.**
2. **What does the platform give?** List what the language's standard library answers of each
   question: a strict UTF-8 decoder and what its refusal holds, the counts of code points and UTF-16
   units, a step over code points, a code point's name, and the tables of General_Category and of
   default ignorable code points. A port answers with its host's own wherever it is faster and
   answers alike, as [`surface.md`](surface.md), The host's own, says, and its own scan elsewhere.
   What ltr8-io-standards' plan says of Python, Go and Rust was run, and is to be run again at the
   versions the port admits. It is the port's first design decision and goes in its `CLAUDE.md`.
3. **How it refuses.** A read of UTF-8 refuses with a typed error that carries one of the three
   reasons, the index of the sequence's first octet and the length of its maximal subpart. An index
   format, a step and a code point's name refuse with `OUT_OF_RANGE` and no index. A language that
   raises has a typed exception, and one that does not returns the error: a `Result` in Rust, an
   `error` in Go. The reason, the index and the length are the contract between ports; the message
   is the port's own, and holds nothing of the input (the cases README, What a refusal holds).
4. **What a text is**, and what an index counts: UTF-16 units, code points or octets. The contract
   states each index in code points, and a reader converts the case's into its port's unit.
5. **The names**, in the language's idiom, as a column of [`surface.md`](surface.md). The questions
   are fixed; a method, a function or a type is the language's choice. A row may name the host's own
   expression, where the host answers the question exactly, and the port then exports nothing for
   it.
6. **What it cannot ask**, as the capabilities it declares, and what differs and why, each an entry
   of [`differences.md`](differences.md).

## The repository

`ltr8-io/ltr8-unicode-units-<language>`, which exists for each of the five languages with the
siblings' settings: public, Apache-2.0, issues off, the creation of pull requests restricted to
collaborators, and `main` protected once its first checks have run. It holds:

- a `CLAUDE.md` of its own: its build, the checks before a pull request, its conventions, its
  invariants each with the test that holds it, and its release steps. It says the port is managed
  from here. A worker on the port reads that and not this repository's.
- no runtime dependency. Every other ltr8 library comes to depend on this one.
- a `README.md` with the siblings' sections, Issues and contributions and the Licence's copyright
  line among them, and a `CONTRIBUTING.md` that points here.
- the `LICENSE` every ltr8 repository carries, and a `NOTICE`.
- a `CHANGELOG.md`, of what each version changed for its users. It names no version until the owner
  has agreed one.
- CI on the oldest runtime the package admits and on the newest released line.

## Joining the suite

The port has a test that reads every case of [`conformance/cases/`](../conformance/cases/) and asks
it of the library, its reader. [`conformance/cases/README.md`](../conformance/cases/README.md) is
all that its author needs.

- It reads the suite at a commit of this repository, pinned by its full SHA in the port. A script of
  the port fetches it, in CI as on a desk. A suite that was not fetched fails the test.
- It asks each case through every read the port has of it: the whole and the range, the raising and
  the one answered without raising, of a text and of octets.
- It skips no case but those of a capability the port declares it lacks, each a row of
  [`differences.md`](differences.md), Capability declarations, and asserts how many it runs and
  skips for each declaration.
- A wrong answer planted in a copy of the cases is shown to fail it. `ltr8cases.py plant` makes the
  copy, and the README's section The tools has the command.
- Its own tests prove each comparison it makes, by a planted wrong answer of each kind in place of
  the port's, which it fails (the README, A reader's own tests). A comparison that no planted answer
  fails compares nothing. Of the kinds the contract lists, this suite's cases state the verdict, the
  reason, the index, the kind of the refusal, a syntax refusal of UTF-8 or `OUT_OF_RANGE`, and the
  value read. They state no constraint, count, bound, text written or write, since no question of
  this library refuses for a length or writes a value ([`surface.md`](surface.md), Writing), so a
  reader of this suite makes none of those comparisons.
- The port's own tests hold what no case states:
  - **the bounds read no further than they need**: a text whose length settles a bound is answered
    reading no character of it, and any other is read no further than the answer needs, held by a
    count of what was read and not by a clock;
  - **each message compared whole**, of each reason of UTF-8 and of `OUT_OF_RANGE`, to the letter;
  - **a refusal holds nothing of the input**: by every path that refuses, no message holds a
    character or an octet of the text or octets refused, and no refusal has a cause;
  - **a range that cuts a sequence**: a range whose start or end falls inside a sequence of UTF-8,
    or between a surrogate pair's halves, is judged as the octets or units within it alone, and
    what stands outside it changes no answer;
  - **the host's path and the scan both asked**, where a port has a fallback: every case through
    each, as [`surface.md`](surface.md), The host's own, says;
  - **allocation, where the language measures it**: what each call allocates beyond the value it
    answers, held to the figure the port's README states as a ceiling: the test fails only when a
    call allocates more, never less, and a call that allocates nothing is held to exactly zero.

A port is one of the ports when its reader passes every case it is asked, and every difference is
an entry of `differences.md`. The comparison of ports that
[`conformance/README.md`](../conformance/README.md) describes is not written, and a new port writes
no adapter for it.

## Joining the project

1. Its column in [`surface.md`](surface.md), as the port is, and its row in `differences.md`'s
   Capability declarations.
2. A release candidate through a trusted publisher where the registry has one, with no token stored
   anywhere, approved by the owner. A Go module has no candidate: its tag is as public and as
   lasting as a release's.
3. The release that aligns it, on the owner's word. No version is set until the owner sets one, and
   the five ports release this library at one `MAJOR.MINOR`, each with a patch of its own.
