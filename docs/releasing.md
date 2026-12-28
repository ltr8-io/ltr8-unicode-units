# Releasing

A release is of a port's version, to its language's registry, by the steps in that port's
`CLAUDE.md`. A minor or major version is released in every port; a patch in one. What is common is
here, and so is how the five differ.

## The project version

- **The ports agree on `MAJOR.MINOR`, and the patch is each port's own.** Every port at `1.0.x` has
  the same surface and gives the answers of the suite at `1.0`, but for the differences
  [`differences.md`](differences.md) lists, and every reader passing the cases at the commit
  released. The project version is that `MAJOR.MINOR`.
- **A minor or major version is released in every port together.** It changes what a caller sees: a
  feature, a member of a closed set, or an answer the suite asks for. A port with nothing to change
  still releases the number.
- **A patch is one port's.** It is a fix to a defect against the suite, to the cost or to the build,
  or packaging its language alone needs that breaks no dependent, such as a Cargo feature that is on
  by default. It changes nothing of the surface and no answer the suite asks for. It is released in
  that port alone and moves no other port's number.
- **The conformance suite at `MAJOR.MINOR` is this repository at the tag `vMAJOR.MINOR.0`**, with
  the list of differences as it stands there. The hub's patch stays 0, and a patch moves no hub tag.
- **A prerelease is a port's own** and claims no alignment with the others. Its spelling is its
  ecosystem's: `-SNAPSHOT` in Maven, `1.0.0-rc.0` on npm, `1.0.0rc1` and `1.0.0.dev0` on PyPI.
- **A new port joins at the current `MAJOR.MINOR`, with a patch of its own: normally 0, and higher
  where its registry already holds that number.** It does so once its reader passes the suite.

## Versions, and where each port stands

All five ports have released 1.0.0, each by the owner's word for that port. The first project
version is therefore released in every port. The Go and the Rust have since released the patch
1.0.1, on 2026-12-16 (#31, #30). What each port holds, read from its repository:

| Port       | Latest | Its tag, at         | On `main` now                                  |
| ---------- | ------ | ------------------- | ---------------------------------------------- |
| Java       | 1.0.0  | `v1.0.0`, `8c3c953` | `1.0.1-SNAPSHOT`, the next development version |
| TypeScript | 1.0.0  | `v1.0.0`, `d75ffea` | `1.0.1-rc.0`, the next prerelease              |
| Python     | 1.0.0  | `v1.0.0`, `c6f7e1b` | `1.0.1.dev0`, the next development version     |
| Go         | 1.0.1  | `v1.0.1`, `04c9fdc` | none: a module's version is its tag            |
| Rust       | 1.0.1  | `v1.0.1`, `65b3f66` | `1.0.1`                                        |

The Java's 1.0.1, which removes Java serialization, waits on main for the owner's word.

The Java is on Maven Central, the TypeScript on npm, the Python on PyPI and the Rust on crates.io,
by the owner's report; this repository asks no registry. The Rust's 1.0.0 and 1.0.1 were published
by the owner by hand. A later version of a port is the owner's word for that version of that port,
and sets nothing before it.

Still to come:

- The Rust's next version comes through a trusted publisher and a `release.yml`, neither of which
  is made yet.
- The milestone's closing (After, below).

This repository is tagged `v1.0.0` at `ed0605f`, on the owner's word of 2026-12-16: the commit every
port released 1.0.0 against, written to version 2 of the case format. The Python, the Go and the
Rust pin it still. The Java's reader and the TypeScript's read version 3 on their `main`, not
released: the Java's at this hub's `54c448c`, since ltr8-io/ltr8-unicode-units-java#19, and the
TypeScript's at `65c48a5`, since ltr8-io/ltr8-unicode-units-typescript#14. The cases have not
changed since; the contract's wording and the shared tools have.

## The rules every port keeps

- **A release waits for the owner's word**, for that version of that port, and the word for one
  port is not the word for the next. It is the one thing in the project that does.
- **A published version is permanent**, in every registry, and so is a Go module's tag.
- **Only the owner publishes.** What an agent does ends before the registry holds anything, or at
  a version it holds and shows to nobody: a Java bundle made and left for the owner to upload, a
  staged version on npm, a build waiting at the `pypi` environment.
- **Where nothing holds a version, the owner's approval comes before it is sent.** crates.io makes a
  version public at once, and a Go module has no registry: its tag `vX.Y.Z` is the release, pushing
  it is the owner's own act. A minor or major version is tagged only when every port is ready to
  release it, and a patch when that port is ready itself.
- **No credential is stored in a repository**, and none is printed or exported into a shell.
- **A release is of a tagged commit on `main`**, `v<version>`, whose CI passed.

## Before the release

1. Every issue in the version's milestone has its fix merged in each port it names. The milestone
   `1.0.0` is not yet made, and is made for the release.
2. Each port's reader passes the cases at the hub commit it pins, and every port pins one commit
   of this hub's `main`, the same in all five.
3. Every difference is an entry of [`differences.md`](differences.md).
4. [`surface.md`](surface.md) has the names the version fixes. Before a port's first version its
   names are free; after it, a rename is a major version.
5. The change before the tag gives each port's changelog section its version and day, and takes
   from its README that nothing is released.

## The release, port by port

Each by its own Releasing section, on the owner's word for that version of that port.

### Java: Maven Central

The release is one signed archive, which the owner uploads. A pull request sets `version` in
`build.gradle.kts`, and its merge commit is tagged `v<version>`. On that tag
`./gradlew centralBundle` makes `build/central/ltr8-unicode-units-<version>-central-bundle.zip`,
the jars, the POM and the module metadata, each with its signature and checksums, and refuses a
snapshot. The owner runs `scripts/upload-central-bundle.sh <the zip>`, with their own Central
Portal user token in `CENTRAL_TOKEN_USERNAME` and `CENTRAL_TOKEN_PASSWORD`. Central validates the
bundle and holds it, and the owner publishes the held deployment in the Central Portal. Nothing
else publishes it. A pull request then sets the next snapshot, as `1.0.1-SNAPSHOT` now is. The
port's CI needs
`scripts/fetch-suite.sh` before `./gradlew build`, and so does a build on a desk.

### TypeScript: npm

The first version was staged by the owner, signed in to npm, since a package that does not exist
has no trusted publisher. That is done. The step after it is the owner's making the workflow the
package's trusted publisher, and it is not recorded here as done:

```bash
npm trust github @ltr8/unicode-units --file release.yml \
  --repo ltr8-io/ltr8-unicode-units-typescript --allow-stage-publish
```

After that, a pull request sets the version in `package.json` and `package-lock.json`, and its
merge commit is tagged `v<version>`. Pushing the tag runs `.github/workflows/release.yml`. It
refuses a tag that is not the version `package.json` states, a commit that is not on `main`, and an
npm older than 11.15.0, runs the CI steps, and ends with `npm stage publish --provenance`, under
`latest`, or `next` for a prerelease. npm holds the version and shows it to nobody. The owner
approves it, with `npm stage approve <stage-id>` or on npmjs.com, under their second factor.

### Python: PyPI

Trusted publishing, with no token. Before the first tag the owner made the environment `pypi` in the
port's repository, with themselves as required reviewer and the tags `v*` alone admitted, and a
pending trusted publisher on PyPI: owner `ltr8-io`, repository `ltr8-unicode-units-python`, workflow
`release.yml`, environment `pypi`. Both are done. A pull request sets `version` in PEP 440's
spelling; the first also removed the classifier `Private :: Do Not Upload` and gave the README its
install line. Its merge commit is tagged `v<version>`. The tag runs `release.yml`: it refuses a tag
that is not the version or not on `main`, checks and builds on Python 3.11, and the job that uploads
waits at the environment for the owner's approval. Approving it publishes. A pull request then sets
the next development version.

### Rust: crates.io

The owner published the first version by hand, with a token of their own: crates.io has no pending
publisher, so trusted publishing starts from the second version, set by the owner in the crate's
settings. That is still to come, with the port's `release.yml`, which is not made yet. A published
crate is public at once and holds nothing for a review. Another crate that depends on
this one by `git` cannot be published, so this crate is published before any that depends on it.

### Go: a tag

A tag is the release: it is public and lasting the moment it is pushed, and the module proxy keeps
what it is asked for. There is no registry, no upload and no workflow. No tag is made until every
port of the project is ready to release that version, and pushing it is the owner's own act. The
Go's `v1.0.0` is made. The module is `ltr8.io/unicode-units`, and https://ltr8.io/unicode-units/
serves the `go-import` tag that points it at `ltr8-io/ltr8-unicode-units-go`. Until the first tag
the port's CI set `GOPRIVATE` to `github.com/ltr8-io/*,ltr8.io/*`, so that nothing was asked of the
proxy; it was taken out after the release, on 2026-12-17. The change before the
tag gives the changelog's section its version and day, and takes from the README that nothing is
released, with the `go get` line in its place. A tag is never moved or used again.

## The order, and what the owner does at each stop

1. ltr8-unicode-units is released before the libraries that depend on it, in all five ports, at one
   version, and it is. The other libraries follow in any order.
2. The owner says that a version is ready, for each port. Each port's release pull request is made
   and merged by the manager, and a port's version is set by it, on that word and no earlier.
3. The stops, as the first release went:
   1. **Java**: the bundle is made on the tag by `./gradlew centralBundle`. The owner uploads it
      with their own Central Portal token, and publishes the held deployment in the Central
      Portal. Done for 1.0.0.
   2. **TypeScript**: the owner stages the first version signed in and approves it. Done for
      1.0.0. The owner makes the workflow the trusted publisher, and approves each later stage.
   3. **Python**: the owner makes the `pypi` environment and the pending publisher once, which is
      done, and approves the deployment at the environment, each version.
   4. **Rust**: the owner publishes the first version by hand. Done for 1.0.0.
   5. **Go**: the owner pushes the tag, for a minor or major version once every port of the
      project is ready to release it, and for a patch when the Go port is ready itself. Done for
      1.0.0.
4. Where one port stops, no other is tagged on the strength of it: the word for one port is not
   the word for the next.

## After

1. `README.md`'s table names the version each port has released.
2. This repository is tagged `vMAJOR.MINOR.0` for a minor or major version, on the owner's word. A
   patch moves no tag here.
3. Each issue of the milestone is closed, and the milestone with them. The milestone is made
   first. Those are the issues of code: an issue of documentation or configuration was closed when
   its change was on `main`.
4. The branches merged for those issues are deleted, on GitHub and in the local clones, here and
   in each port.
