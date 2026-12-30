# ltr8-unicode-units

ltr8-unicode-units measures and judges text in Unicode's units -- code points, UTF-8 octets and
UTF-16 units -- and quotes it for messages, in several languages.

Every port has released 1.0.0: the Java, the TypeScript, the Python, the Go and the Rust, each in
its own repository. This repository is the project's hub, and holds
what the ports share and none of them owns: the issues, the conformance suite, the questions each
port answers and the versions, for every language. The documentation of the ltr8 libraries is
published at https://ltr8.io.

## What the library answers

- **A text is counted in code points, UTF-8 octets and UTF-16 units**, and held to a bound in
  either of the first two.
- **UTF-8 is judged strictly**, by Table 3-7 and section 3.9 of the Unicode Standard: a refusal
  names one of three reasons, the index of the sequence's first octet and the length of its maximal
  subpart. Each ill-formed subpart counts as one code point.
- **An index is converted** between code points and UTF-16 units or octets, and a text is stepped
  through a code point at a time.
- **A code point is named** `U+` and its hexadecimal digits.
- **Text is quoted for a caller's message**, with one set of escapes, the same in every port at one
  version.
- **A refusal holds nothing of the input**: a reason, an index and a length or count, so that it is
  safe to log.

The library holds no Unicode data that changes between versions. Graphemes, normalization and case
belong to ltr8-unicode-identifier. [`docs/surface.md`](docs/surface.md) gives each question and its
name in each language, and [`docs/differences.md`](docs/differences.md) where the ports differ on
purpose.

## The ports

| Port       | Repository                                                                                | Package                               | Released | Minimum runtime |
| ---------- | ----------------------------------------------------------------------------------------- | ------------------------------------- | -------- | --------------- |
| Java       | [ltr8-unicode-units-java](https://github.com/ltr8-io/ltr8-unicode-units-java)             | `io.ltr8:ltr8-unicode-units`          | 1.0.0    | Java 21         |
| TypeScript | [ltr8-unicode-units-typescript](https://github.com/ltr8-io/ltr8-unicode-units-typescript) | `@ltr8/unicode-units`                 | 1.0.0    | Node 24         |
| Python     | [ltr8-unicode-units-python](https://github.com/ltr8-io/ltr8-unicode-units-python)         | `ltr8-unicode-units`                  | 1.0.0    | Python 3.11     |
| Go         | [ltr8-unicode-units-go](https://github.com/ltr8-io/ltr8-unicode-units-go)                 | `ltr8.io/unicode-units`               | 1.0.1    | Go 1.26         |
| Rust       | [ltr8-unicode-units-rust](https://github.com/ltr8-io/ltr8-unicode-units-rust)             | `ltr8-unicode-units`                  | 1.0.1    | Rust 1.85       |

This table is the record of what is released, and is changed with each release. Each port's
README says how to install and use it.

Each port's first implementation is an issue here: the Java's
[#9](https://github.com/ltr8-io/ltr8-unicode-units/issues/9), the TypeScript's
[#7](https://github.com/ltr8-io/ltr8-unicode-units/issues/7), the Python's
[#16](https://github.com/ltr8-io/ltr8-unicode-units/issues/16), the Go's
[#15](https://github.com/ltr8-io/ltr8-unicode-units/issues/15) and the Rust's
[#12](https://github.com/ltr8-io/ltr8-unicode-units/issues/12). A new port is written from
[docs/adding-a-port.md](docs/adding-a-port.md), and [docs/releasing.md](docs/releasing.md) says how
each port is released.

## Versions

The ports agree on `MAJOR.MINOR`, and the patch is each port's own. Every port at `1.0.x` has the
same surface and gives the answers of the conformance suite at `1.0`, but for the differences
[`docs/differences.md`](docs/differences.md) lists, and every port's reader passing the cases at the
commit released. A minor or major version changes what a caller sees, and is released in every port
together: a port with nothing to change still releases the number. A patch is one port's, a fix that
changes nothing of the surface and no answer the suite asks for, and moves no other port's number. A
prerelease is a port's own, spelled as its ecosystem spells one, and claims no alignment with the
other ports. A new port joins at the current `MAJOR.MINOR`, with a patch of its own: normally 0, and
higher where its registry already holds that number. It does so once its reader passes the suite.
The conformance suite at `MAJOR.MINOR` is this repository at the tag `vMAJOR.MINOR.0`, and a patch
moves no tag here.

The first project version is 1.0.0, and every port has released it. This repository is tagged
`v1.0.0` at `ed0605f`, the commit every port released it against. On their `main`, not released,
the readers of all five ports read version 3 of the case format, and each pins this repository's
`840fa68`. The Java's and the TypeScript's readers are each port's own. The Python's, the Go's and
the Rust's are the reader shared by the ports of their language, kept in the ltr8-datetime port,
with an adapter of the port's own.

## Conformance

The conformance suite is kept here, under [`conformance/`](conformance/README.md). It is what "the
ports agree" means. Its stated cases are in [`conformance/cases/`](conformance/cases/), with the
contract a port's reader is held to, and each port's own test asks every case at a commit of this
repository that the port pins. The comparison of ports is not written yet.

## No port is the reference

The Unicode Standard is. A port is right where it answers as the standard says, and two ports that
disagree are settled by reading the standard, never by which was written first or which is
published. The suite finds the disagreement; it does not say who is wrong.

## Reporting a problem

A report about any port, or about the project, is filed at
[ltr8-io/ltr8-unicode-units/issues](https://github.com/ltr8-io/ltr8-unicode-units/issues). The
ports' own repositories take no issues.

## Contributing

The ports must answer alike, so a change is made by the project across every port at once, from an
issue here. Pull requests from third parties are not accepted, in this repository or in any port:
you contribute by filing an issue. [CONTRIBUTING.md](CONTRIBUTING.md) says how.

## Origin

ltr8-unicode-units was written for [TSON](https://tson.io) (Typed Schema Object Notation), whose
implementations import it. It knows nothing of TSON and is useful without it.

## Licence

Copyright (c) 2026, [Litterat Pty Ltd](https://litterat.io).

Apache License 2.0; see [LICENSE](LICENSE).
