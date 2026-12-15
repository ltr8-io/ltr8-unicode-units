# Releasing

A release is of the project version, in every port: each port's to its language's registry, by
the steps in that port's `CLAUDE.md`. What is common is here, and so is how the five differ.

## The project version

- **There is one project version, `X.Y.Z`.** The same version means the same answers in every
  port, but for the differences [`differences.md`](differences.md) lists, and every reader passing
  the cases at the commit released.
- **A release is cut across all ports together.** A port with nothing to change still releases
  that number, and a fix that touches one port alone still moves the project's version.
- **The conformance suite at project version `X.Y.Z` is this repository at the tag `vX.Y.Z`**,
  with the list of differences as it stands there.
- **A prerelease is a port's own** and claims no alignment with the others. Its spelling is its
  ecosystem's: `-SNAPSHOT` in Maven, `1.0.0-rc.0` on npm, `1.0.0rc1` and `1.0.0.dev0` on PyPI.
- **A new port joins at the current project version**, once its reader passes the suite.

## Versions, and where each port stands

The owner sets each port's 1.0.0 one port at a time, when the owner says so, and no port's version
is set on another's word. What each port holds:

| Port       | What its build holds                                              | On its registry |
| ---------- | ----------------------------------------------------------------- | --------------- |
| Java       | `version = "1.0.0"` in `build.gradle.kts`, set and tagged       | being published |
| TypeScript | `"version": "1.0.0"` in `package.json`, set and tagged         | 1.0.0           |
| Python     | `0.0.0.dev0` in `pyproject.toml`, and `Private :: Do Not Upload`  | no              |
| Go         | none: a module's version is its tag                               | no tag          |
| Rust       | `0.0.0` and `publish = false` in `Cargo.toml`                     | no              |

The TypeScript's 1.0.0 is released: its `package.json` holds it, its changelog has the section
`1.0.0`, and its tag `v1.0.0` is on the merge commit of the pull request that set it. The Java's
1.0.0 is set in the same way, with its README naming `io.ltr8:ltr8-unicode-units:1.0.0`, and is
being published on Maven Central. The others set theirs by the release's pull request, on the
owner's word for that port, and each one's changelog names no version until then.

## The rules every port keeps

- **A release waits for the owner's word**, for that version of that port, and the word for one
  port is not the word for the next. It is the one thing in the project that does.
- **A published version is permanent**, in every registry, and so is a Go module's tag.
- **Only the owner publishes.** What an agent does ends before the registry holds anything, or at
  a version it holds and shows to nobody: a Java bundle made and left for the owner to upload, a
  staged version on npm, a build waiting at the `pypi` environment.
- **Where nothing holds a version, the owner's approval comes before it is sent.** crates.io makes
  a version public at once, and a Go module has no registry: its tag `vX.Y.Z` is the release,
  pushing it is the owner's own act, and none is made until every port is ready to release that
  version.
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
`build.gradle.kts`, and its merge commit is tagged `v<version>`; the Java's 1.0.0 is at this point,
with the bundle not yet made. On that tag
`./gradlew centralBundle` makes `build/central/ltr8-unicode-units-<version>-central-bundle.zip`,
the jars, the POM and the module metadata, each with its signature and checksums, and refuses a
snapshot. The owner runs `scripts/upload-central-bundle.sh <the zip>`, with their own Central
Portal user token in `CENTRAL_TOKEN_USERNAME` and `CENTRAL_TOKEN_PASSWORD`. Central validates the
bundle and holds it, and the owner publishes the held deployment in the Central Portal. Nothing
else publishes it. A pull request then sets the next snapshot. The port's CI needs
`scripts/fetch-suite.sh` before `./gradlew build`, and so does a build on a desk.

### TypeScript: npm

The first version is staged by the owner, signed in to npm, since a package that does not exist has
no trusted publisher. The owner then makes the workflow the package's trusted publisher:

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

Trusted publishing, with no token. Before the first tag the owner makes the environment `pypi` in
the port's repository, with themselves as required reviewer and the tags `v*` alone admitted, and a
pending trusted publisher on PyPI: owner `ltr8-io`, repository `ltr8-unicode-units-python`,
workflow `release.yml`, environment `pypi`. A pull request sets `version` in PEP 440's spelling,
and, the first time, removes the classifier `Private :: Do Not Upload` and gives the README its
install line; its merge commit is tagged `v<version>`. The tag runs `release.yml`: it refuses a tag
that is not the version or not on `main`, checks and builds on Python 3.11, and the job that
uploads waits at the environment for the owner's approval. Approving it publishes. A pull request
then sets the next development version.

### Rust: crates.io

The owner publishes the first version by hand, with a token of their own: crates.io has no pending
publisher, so trusted publishing starts from the second version, set by the owner in the crate's
settings. The port has no `release.yml` yet, and its Releasing section says the steps are not
written. `Cargo.toml` holds `0.0.0` and `publish = false` until the owner agrees a version. A
published crate is public at once and holds nothing for a review. Another crate that depends on
this one by `git` cannot be published, so this crate is published before any that depends on it.

### Go: a tag

A tag is the release: it is public and lasting the moment it is pushed, and the module proxy keeps
what it is asked for. There is no registry, no upload and no workflow. No tag is made until every
port of the project is ready to release that version, and pushing it is the owner's own act. The
module is `ltr8.io/unicode-units`, and https://ltr8.io/unicode-units/ serves the `go-import` tag
that points it at `ltr8-io/ltr8-unicode-units-go`. The port's CI sets `GOPRIVATE` to
`github.com/ltr8-io/*,ltr8.io/*`, so that nothing is asked of the proxy before the first tag. The
change before the tag gives the changelog's section its version and day, and takes from the README
that nothing is released, with the `go get` line in its place. A tag is never moved or used again.

## The order, and what the owner does at each stop

1. ltr8-unicode-units is released before the libraries that depend on it, in all five ports, at one
   version. The other libraries follow in any order.
2. The owner says that the version is ready, for each port. Each port's release pull request is
   made and merged by the manager, and a port's version is set by it, on that word and no earlier.
3. In order of the stops:
   1. **Java**: the bundle is made on the tag by `./gradlew centralBundle`. The owner uploads it
      with their own Central Portal token, and publishes the held deployment in the Central
      Portal.
   2. **TypeScript**: the owner stages the first version signed in and approves it, makes the
      workflow the trusted publisher, and approves each later stage.
   3. **Python**: the owner makes the `pypi` environment and the pending publisher once, and
      approves the deployment at the environment.
   4. **Rust**: the owner publishes the first version by hand.
   5. **Go**: the owner pushes the tag, once every port of the project is ready to release that
      version.
4. Where one port stops, no other is tagged on the strength of it: the word for one port is not
   the word for the next.

## After

1. `README.md`'s table names the version each port has released.
2. This repository is tagged `vX.Y.Z`, on the owner's word.
3. Each issue of the milestone is closed, and the milestone with them. The milestone is made
   first. Those are the issues of code: an issue of documentation or configuration was closed when
   its change was on `main`.
4. The branches merged for those issues are deleted, on GitHub and in the local clones, here and
   in each port.
