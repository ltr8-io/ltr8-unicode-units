# ltr8-unicode-units — the project hub

This repository is the hub of ltr8-unicode-units, one library in several languages that measures
and judges text in Unicode's units, code points, UTF-8 octets and UTF-16 units, and quotes text for
a caller's message. It holds what the ports share and none of them owns, and the project is managed
from here: its issues, its conformance suite and its versions, for every port. `README.md` is the
account anyone arriving from a port reads, and its table is the record of what is released.
`CONTRIBUTING.md` is the rule for third parties. This file is how to work here.

A session here manages the ports. It keeps them answering alike, holds what they share, keeps the
issues of every port, and gives a port's work to a worker. It writes no port's code itself.

The documentation of the ltr8 libraries is published at https://ltr8.io. Another agent tracks
this repository for changes and updates the website from them, so what is on `main` here is the
website's source. The manager does not edit the website: what the website should say is written
here.

Every port has released 1.0.0: the Java, the TypeScript, the Python, the Go and the Rust. The
conformance suite's stated cases are written, in `conformance/cases/`, and each port's own test, its
reader, asks them at a commit of this hub that the port pins. On every port's `main`, not
released, the reader reads version 3 of the case format, at this hub's `840fa68`. The Java and the
TypeScript each have a reader of their own. The Python, the Go and the Rust read the suite with the
reader shared by the ports of their language, kept in the ltr8-datetime port (`tests/hub/` in
Python, `hubsuite/` in Go, `tests/reader/` in Rust), with an adapter of each port's own. The
comparison of ports is not written. The library holds no Unicode data that changes between
versions: graphemes, normalization and case belong to ltr8-unicode-identifier. Every other ltr8
library comes to depend on this one for the length of a text. The quotation is a caller's tool,
and no refusal uses it.

## The ports

Each is its own repository, a sibling directory of this one, with its own `CLAUDE.md`, build,
history and release steps. Its issues are here.

| Port       | Directory                        | Repository                           | Package                                    |
| ---------- | -------------------------------- | ------------------------------------ | ------------------------------------------ |
| Java       | `../ltr8-unicode-units-java`       | `ltr8-io/ltr8-unicode-units-java`       | `io.ltr8:ltr8-unicode-units`, Maven Central |
| TypeScript | `../ltr8-unicode-units-typescript` | `ltr8-io/ltr8-unicode-units-typescript` | `@ltr8/unicode-units`, npm                  |
| Python     | `../ltr8-unicode-units-python`     | `ltr8-io/ltr8-unicode-units-python`     | `ltr8-unicode-units`, PyPI                  |
| Go         | `../ltr8-unicode-units-go`         | `ltr8-io/ltr8-unicode-units-go`         | `ltr8.io/unicode-units`, a Go module        |
| Rust       | `../ltr8-unicode-units-rust`       | `ltr8-io/ltr8-unicode-units-rust`       | `ltr8-unicode-units`, crates.io             |

A new port's directory is `../ltr8-unicode-units-<language>` and its repository
`ltr8-io/ltr8-unicode-units-<language>`. `docs/adding-a-port.md` is what the writer of a port is
sent to.

## What is here, and what is not

| Here                                                            | In a port                                  |
| --------------------------------------------------------------- | ------------------------------------------ |
| `conformance/cases/` — the stated cases and their contract      | its reader, at a commit it pins            |
| `conformance/tools/` — the writer and the checker of the cases  | its own tests                              |
| `docs/surface.md` — each question's name in each language       | its public surface and its README          |
| `docs/differences.md` — where ports differ on purpose           | its design, in its `CLAUDE.md`             |
| `docs/adding-a-port.md`                                         | how its build does it                      |
| `docs/releasing.md` — the rules every release keeps             | its release steps and its registry         |
| `.claude/skills/port-work`, `.claude/skills/conformance`        | the checks before a pull request there     |
| the issues, for every port, with their labels and milestones    | none: its repository takes no issues       |
| `CONTRIBUTING.md` — the rule for third parties                  | a `CONTRIBUTING.md` that points here       |

## The rules

- **No port is the reference.** The Unicode Standard is: Table 3-7 and section 3.9 of chapter 3
  for UTF-8 and its maximal subparts. Two ports that differ are settled by reading the standard,
  and the reading is quoted in the issue. Never by which port is older, or published, or in the
  majority. Where the answer is the library's own choice, as the `choice-` families are, the owner
  settles it.
- **All work goes through a pull request**, here and in every port. Nothing is committed to `main`
  directly, and `main` is protected so that it takes only a pull request. Here it requires no
  status check yet: the checks `Python 3.12` and `Python 3.15` are to be required by the owner.
- **A pull request of code is assessed by an agent that did not write it.** The assessor is given
  the project and the pull request and nothing else: not the writer's session, and not the
  manager's brief or conclusions. Code is everything but prose: sources, tests, the build, the
  workflows, the scripts and the suite. A pull request of documentation alone, the Markdown files
  of a repository, needs no assessment.
- **The manager merges every pull request**, when its assessment is clean and CI is green for its
  head commit. A finding goes back to the writer, and the pull request is assessed again.
- **Only a release waits for the owner's word**: its version, its tag, and its publishing. No
  version is set anywhere, in a manifest or a document, until the owner has agreed that it is
  ready to be released. A commit to a branch waits for nothing.
- **Merged branches are cleaned up after the issue is closed.** Once an issue is closed, the
  branches merged for it are deleted, on GitHub and in the local clones, here and in each port.
  The merge commit keeps a branch's history on `main`.
- **Publishing to a registry is the owner's own act**: a Central deployment published, an npm
  stage approved, a PyPI deployment approved, a crate published, a Go tag pushed. No agent takes
  it.
- **A worker does not inherit a port's context from here.** A session in this directory loads this
  file, not the port's. A worker given a port's work is told, first, to read that port's
  `CLAUDE.md` in full, and is held to it. The `/port-work` skill is the brief.
- **A difference is deliberate only when it is written down**: an entry of `docs/differences.md`,
  and, where it changes an answer, a rule in the suite naming the entry. Both in one change.
- **What a port publishes is permanent.** Read `docs/releasing.md` before any step of a release.

## What the owner decided for this library

`ltr8-io-standards`' `docs/unicode-units-ports.md`, What the owner decided, has the thirteen, with
their reasons. In short:

1. Ill-formed octets count as this library counts them, one code point for each maximal subpart,
   everywhere.
2. The standards' own limits stay in octets (a label's 63, a name's 253, a local part's 64), and
   Punycode's 256 counts code points.
3. What code points do to the defaults' reasons, and to the upper bound in octets, is reviewed when
   the libraries take their dependency on this one.
4. The suite has five capabilities a port may declare lacking: `octets`, `lone_surrogates`,
   `utf16_steps`, `first_lone_surrogate` and `negative_options`. The decision added the hub's own
   three: the steps over UTF-16 indexes, the first lone surrogate of a text that cannot hold one,
   and an option below zero. Version 3 of the case format has since added two capabilities of an
   answer, `write_reasons` and `count`, which no case of this suite marks and no port declares.
5. A row of `docs/surface.md` may name the host's own expression, and the port then exports
   nothing for it.
6. A refusal holds nothing of the input, in every ltr8 library. `quote` stays the caller's tool,
   and no refusal uses it.
7. Python answers a high surrogate followed by a low one as its own two code points, and
   `docs/differences.md` says so.
8. No library is released, and no version set, until the owner says so.
9. Rust's names in octets, such as ltr8-number-rust's `Limit::Bytes`, are raised with the owner
   before 1.0.0.
10. A Go `string` that is not UTF-8 is answered as the contract says: `utf8-octets` is `len(s)`,
    and each maximal subpart counts one code point and one UTF-16 unit. A later version may
    revisit it.
11. A refusal's message states the reason, the index and the length, in every port.
12. Every port's README links back to TSON in its Origin section.
13. Each port goes to 1.0.0, one library at a time, when the owner says so.

Beside these, the owner has decided for every ltr8 library, and this one keeps: a length of text
counts in code points, through this library; a negative limit is answered and not refused; a byte
order mark is kept; and no class of a Java library implements `Serializable`.

## What a refusal holds

A refusal holds nothing of the input, in every ltr8 library. The rule is the case format's
contract, in `conformance/cases/README.md` (Judging a case), and this library's own section there,
What a refusal holds, points to it. The reasons are `INVALID_START`, `INVALID_CONTINUATION` and
`TRUNCATED`, with the index of the sequence's first octet and the length of its maximal subpart,
and `OUT_OF_RANGE` with no index, for an index format, a step or a code point's name. The reason,
the index and the length are the contract between ports. The message is each port's own. The
quotation is the caller's tool, one set of escapes the same in every port at one version, and a
minor release may change it. Each port's own test shows that no path that refuses puts the input in
its message or its cause.

## Issues

- Issues live here only. Issues are switched off on every port's repository; a report about any
  port, or about the project, is filed at https://github.com/ltr8-io/ltr8-unicode-units/issues.
- An issue is labelled with the ports it affects, and links the pull request that fixes it in
  each. The labels, each with its description on GitHub:

  | Label              | Description                                            |
  | ------------------ | ------------------------------------------------------ |
  | `port: java`       | Affects the Java port                                  |
  | `port: typescript` | Affects the TypeScript port                            |
  | `port: python`     | Affects the Python port                                |
  | `port: go`         | Affects the Go port                                    |
  | `port: rust`       | Affects the Rust port                                  |
  | `all ports`        | Affects every port                                     |
  | `conformance`      | The conformance suite or a disagreement between ports  |
  | `hub`              | The hub itself: its documents, its process             |
  | `new port`         | A port to another language                             |

- `all ports` stands in place of the per-port labels. It means every port in the README's table
  when the fix is released, a port added meanwhile included.
- A milestone is a minor or major version, titled `MAJOR.MINOR.0`. An issue that a patch of one
  port fixes is labelled with that port and sits in no milestone; it closes when that port
  releases the patch. A milestone made before the rule, such as `1.0.1`, keeps its name.
  The milestone `1.0.0` is not yet made, and is made for the release.
- An issue of code that names ports is closed when its fix is released in every port it names,
  not when a pull request merges: a consumer has the fix only once it is published. A port's
  commits and pull request name the issue as `Refs ltr8-io/ltr8-unicode-units#N`, never with a
  closing keyword (`Closes`, `Fixes`), which would close it at the merge.
- An issue of documentation or configuration is closed as soon as its change is done: on `main`
  in every repository it names, whatever its labels. A README, another document, a setting of a
  repository or of its CI waits for no release.
- An issue that names no port (`hub`, `conformance`) is closed when the change that settles it is
  on `main` here. A `new port` issue is closed when the port has released the project version.
- The outstanding work is the open issues and nothing else: no repository keeps a backlog file.

## A change, from issue to release

1. The issue here: the defect or the goal, with its reduction, labelled with the ports it affects,
   in the milestone of the project version that will ship it. A difference between ports quotes
   the Unicode Standard where it settles it.
2. Where the defect is one of an answer, the case that shows it, added to the suite
   (`conformance/tools/write_cases.py`) and so to each port's own test.
3. The change merged here first. Each port pins the commit of this hub that it reads, by its full
   SHA, so a case reaches a port when a pull request there moves the pin: `SUITE_PIN` in the Java
   and the Python, and `HUB_PIN` in `scripts/fetch-references.sh` of the TypeScript, the Go and the
   Rust.
4. A pull request in each port affected, each made on a branch by a worker (`/port-work`), by that
   port's own `CLAUDE.md`. Each names the issue, and the issue links each.
5. Each pull request of code is assessed by an agent that did not write it (`/port-work`, The
   assessment). A finding goes back to the writer.
6. The manager merges each pull request whose assessment is clean and whose CI is green for its
   head commit, as a merge commit. Each reader is run again on the merged `main` branches.
7. The release of a minor or major version in every port, each by that port's own Releasing section,
   on the owner's word for that version of that port. A port with nothing to change releases it too.
   A patch is released in its port alone. `docs/releasing.md` is the rule.
8. `README.md`'s table names the version each port has released, and this repository is tagged
   `vMAJOR.MINOR.0`, for a minor or major version.
9. Each issue the release settles is closed, and the branches merged for it are deleted. An issue
   of documentation or configuration does not come this far: it is closed when its last pull
   request is merged, and its branches are deleted then.

## A change here

A change to this repository goes through a pull request too. `conformance/` and `.github/` are
code, and a pull request that touches one is assessed. The documents and the skills are
documentation. Before the pull request is opened:

1. **`python3 conformance/tools/write_cases.py --check` and `python3 conformance/tools/check.py`**,
   for a change to a case, the writer or the contract. A case is added in `write_cases.py`, at the
   end of its group, and the families written again; no id moves. An answer is worked out from the
   standard and never taken from a port. Where a port answers otherwise, the case is right until
   the standard says it is not.
2. **`ruff check conformance/tools` and `ruff format --check conformance/tools`**, for a change to
   a tool.
3. **A new case is asked of the ports it reaches**: before the pull request merges, a port is run
   against it on a branch whose pin names the hub's commit (`/conformance`).
4. **A rule for a difference and its entry in `docs/differences.md` are one change**, each naming
   the other, and the rule allows no more than the entry says.
5. **`README.md`, `docs/surface.md` and `docs/differences.md` say what is so.** A port's name, an
   answer, a capability declared, a release and a count of cases each change them.
6. **The open issues are swept** (`gh issue list`): one the change settles is named in the commit,
   and one it makes false is edited.
7. **Prose is in the present tense and wrapped at 100 characters**, and nothing added names a
   person, a credential or a machine's own path.

The commit ends `Closes #N` where the issue names no port (`hub`, `conformance`) and the change
settles it, and `Refs #N` where it names ports. A CI result is matched to the head commit's SHA
before it is believed: `gh pr checks` can answer with an earlier commit's run. The merge is
`gh pr merge <n> --merge`.

## Versions

- The ports agree on `MAJOR.MINOR`, and the patch is each port's own, by the owner's ruling of
  2026-12-16. Every port at `1.0.x` has the same surface and gives the answers of the conformance
  suite at `1.0`, but for the differences `docs/differences.md` lists, and every reader passing the
  cases at the commit released. The project version is that `MAJOR.MINOR`.
- A minor version, or a major one, changes what a caller sees: a feature, a member of a closed set,
  or an answer the suite asks for. It is released in every port together, and a port with nothing to
  change still releases the number.
- A patch is one port's: a fix to a defect against the suite, to the cost or to the build, or
  packaging its language alone needs that breaks no dependent, such as a Cargo feature that is on by
  default. It changes nothing of the surface and no answer the suite asks for. It is released in
  that port alone and moves no other port's number.
- A Go port is tagged with a minor or major version only when every port is ready, and with a patch
  when it is ready itself.
- The conformance suite at `MAJOR.MINOR` is this repository at the tag `vMAJOR.MINOR.0`. The hub's
  patch stays 0, and a patch moves no hub tag.
- A prerelease is a port's own and carries no claim of alignment. Its spelling differs by
  ecosystem: `-SNAPSHOT` in Maven, `1.0.0-rc.0` on npm, `1.0.0rc1` and `1.0.0.dev0` on PyPI.
- A new port joins at the current `MAJOR.MINOR`, with a patch of its own: normally 0, and higher
  where its registry already holds that number. It does so once its reader passes the suite.
- Where things stand is `README.md`'s table: the first project version is 1.0.0, released by every
  port. This repository is tagged `v1.0.0` on the owner's word. A later version is set in a port
  only when the owner says so.

## Contributions

Pull requests from third parties are not accepted, here or in any port: a change is made by the
project across every port at once, from an issue here. `CONTRIBUTING.md` says so to third parties,
and GitHub's setting that restricts pull-request creation to collaborators enforces it.

## Commands

```bash
python3 conformance/tools/write_cases.py --check   # the families are what the writer writes
python3 conformance/tools/check.py                 # the contract, the formats, the answers
ruff check conformance/tools && ruff format --check conformance/tools
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR   # a copy with wrong answers
gh issue list --milestone 1.0.0                    # once the milestone is made, for the release
gh pr list -R ltr8-io/ltr8-unicode-units-java      # a port's open pull requests
git branch -r --merged origin/main                 # in a repository: branches to delete once closed
```

A port's checks are its own `CLAUDE.md`'s. The Java needs `scripts/fetch-suite.sh` before
`./gradlew build`, and the Python's test run needs its `scripts/fetch-suite.sh` first; the
TypeScript's, the Go's and the Rust's need `scripts/fetch-references.sh` first. Each fetches the
commit the port pins. The Java's script and the Python's read it from the sibling checkout of this
hub where that holds the commit, and otherwise from GitHub; the TypeScript's, the Go's and the
Rust's always fetch it from GitHub.

## Working here

- **A change starts here and ends here.** The difference or the goal is an issue here; each
  port's change is that port's, by a worker; each reader is run on the branches before a merge,
  and again on the merged `main` branches.
- **What comes back from a worker is a claim.** Its result is verified by running it, and its
  code is read by an assessor who did not write it, before the manager merges.
- **A port's change that a consumer can see** is reported to the owner with the consumers known
  to import it. The TSON implementations import these libraries; their repositories are other
  people's work, and what they must change is told to the owner, not done from here.
- **`README.md`'s table is kept true**: a port's release changes it in the same change.

## Conventions

- Prose says what is so now: present tense, no dates, no "used to", no "no longer". A comment says
  why, never what. An edit deletes what it makes untrue.
- Markdown is wrapped at 100 characters, tables excepted.
- `conformance/cases/*.json`, but for `README.md`, is written by `write_cases.py`, never by hand.
- `conformance/tools/ltr8cases.py`, `ruff.toml` and the contract between the markers of
  `conformance/cases/README.md` are ltr8-io-standards', copied byte for byte. A change to them is
  made there.
- A reader asks the port's public surface and nothing else.
- Nothing here names a person, a credential, or a machine's own paths beyond the sibling
  directories.
- Plain voice: short declarative sentences, no marketing, no emoji.
- No literal control character in any file, nor a BOM, NEL, LS or PS: an escape where one must be
  shown.
- Every repository carries the project's copyright line, `Copyright (c) 2026, Litterat Pty Ltd.`,
  in its `NOTICE` and in its README's Licence section, where the company's name links to
  https://litterat.io. Every README says the documentation is published at https://ltr8.io.
- Every repository carries the same `LICENSE`, the one every ltr8 project carries, committed
  `100644`.
- What is true is verified by running it before it is written down: a version from the registry
  or the build file, a link by following it, a figure from a run.
