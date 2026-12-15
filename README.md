# ltr8-unicode-units

ltr8-unicode-units measures and judges text in Unicode's units -- code points, UTF-8 octets and
UTF-16 units -- and quotes it for messages, in several languages.

The Java and TypeScript ports are written and in review in their own repositories, the Rust port
is being written, and the Python and Go ports follow. Nothing is released. This repository is the
project's hub, and holds what the ports share and none of them owns: the issues, the conformance
suite, the questions each port answers and the versions, for every language. The documentation of
the ltr8 libraries is published at https://ltr8.io.

## The ports

| Port       | Repository                                                                                |
| ---------- | ----------------------------------------------------------------------------------------- |
| Java       | [ltr8-unicode-units-java](https://github.com/ltr8-io/ltr8-unicode-units-java)             |
| TypeScript | [ltr8-unicode-units-typescript](https://github.com/ltr8-io/ltr8-unicode-units-typescript) |
| Python     | [ltr8-unicode-units-python](https://github.com/ltr8-io/ltr8-unicode-units-python)         |
| Go         | [ltr8-unicode-units-go](https://github.com/ltr8-io/ltr8-unicode-units-go)                 |
| Rust       | [ltr8-unicode-units-rust](https://github.com/ltr8-io/ltr8-unicode-units-rust)             |

The Java's first implementation is
[ltr8-unicode-units-java#2](https://github.com/ltr8-io/ltr8-unicode-units-java/pull/2) and
[#3](https://github.com/ltr8-io/ltr8-unicode-units-java/pull/3), and the TypeScript's
[ltr8-unicode-units-typescript#2](https://github.com/ltr8-io/ltr8-unicode-units-typescript/pull/2),
each in review. The Rust's is being written. The Python and Go ports hold no code yet. A new port
is written from [docs/adding-a-port.md](docs/adding-a-port.md).

## Reporting a problem

A report about any port, or about the project, is filed at
[ltr8-io/ltr8-unicode-units/issues](https://github.com/ltr8-io/ltr8-unicode-units/issues). The
ports' own repositories take no issues.

## Contributing

The ports must answer alike, so a change is made by the project across every port at once, from an
issue here. Pull requests from third parties are not accepted, in this repository or in any port:
you contribute by filing an issue. [CONTRIBUTING.md](CONTRIBUTING.md) says how.

## Licence

Copyright (c) 2026, [Litterat Pty Ltd](https://litterat.io).

Apache License 2.0; see [LICENSE](LICENSE).
