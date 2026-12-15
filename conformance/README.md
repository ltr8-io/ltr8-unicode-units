# Conformance

The same questions asked of every port, and the answers held to each other and to the Unicode
Standard. It is what "the ports agree" means.

Half of it is written: the stated cases. [`cases/`](cases/) holds texts, octets and their answers in
JSON, with the contract a port's reader is written to in [`cases/README.md`](cases/README.md); and
[`tools/`](tools/) writes and checks them. The hub's CI checks the cases and the tools. Each
port runs the suite in its own CI, by a test of its own, its reader, at the hub commit it pins. The
comparison of ports, with its entry point and its adapters, is not written. This page says what the
whole is held to.

## What it is held to

- **One entry point**, run from this directory against the ports as they stand in their sibling
  directories, or where an environment variable names another place.
- **Three endings.** `0` where the ports differ only as `docs/differences.md` says, `1` where they
  differ otherwise, and `2` where no comparison could be made: a port that does not build, an
  adapter that failed. An ending of `2` is never reported as agreement.
- **An adapter a port**, in the port's language, that calls the port's public surface and nothing
  else. Its contract is written here: how it is invoked, what it reads and what it writes. A new
  port's adapter is written from that contract alone.
- **Cases with stated answers**, taken from the Unicode Standard's Table 3-7 and section 3.9 where
  they give them. A comparison of ports alone cannot find a mistake every port shares.
- **Every answer can be stated.** Each case is a text or a sequence of octets, a question, and the
  answer, or the reason and the index of the refusal. A refusal's message is each port's own and
  is not compared, and holds nothing of the input (the cases README, What a refusal holds).
- **A deliberate difference is a rule that names its entry** of `docs/differences.md`, allows that
  difference and nothing wider, and is added with the entry in one change.
- **It runs in CI**: the comparison here, against each port's `main`, once it is written, and each
  port's reader in that port's CI, on the oldest runtime the port admits and on the newest released
  line.
- **A check of the suite itself**: a difference planted in a port's answers is shown to be
  reported.

## A difference

Two ports that differ are not settled here: the suite says where, and the Unicode Standard says
who. Where the answer is the library's own choice, as the `choice-` families are, the owner does.

## What it does not show

A behaviour outside its cases. See the issues labelled `conformance`.
