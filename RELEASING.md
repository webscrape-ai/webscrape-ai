# Release the SDKs

All SDKs share [one version](sdk/VERSION). A release starts when a maintainer merges a
version PR from `release/sdk-X.Y.Z` into `main` in this repository. Merging an API sync,
pushing an ordinary commit or closing a PR without merging leaves the registries alone.

## Prepare the release

Use a clean checkout with Python 3.10+, Git and an authenticated GitHub CLI with write access.
Pick a stable version higher than the current one. Review compatibility and include migration
instructions for breaking changes. Major versions from 2 onward require a new Go module path.

```bash
bash scripts/release-pr.sh X.Y.Z
```

Replace `X.Y.Z` with the version number. The command creates a branch from the latest
`origin/main`, updates package versions and install examples, pushes the branch and opens
a PR. To preview changes locally, use `python3 sdk/release.py --prepare X.Y.Z` on a scratch
branch. Run `python3 sdk/release.py` to check all versions without writing any files.

## Review and merge

1. Review the API changes since the last release. Check the PR diff, version and upgrade notes.
2. Wait for SDK checks. Release PRs also build the distributable packages without uploading them.
3. Merge when ready to publish. Use a squash or merge commit if the PR has several commits.
4. Open [Release SDKs](https://github.com/webscrape-ai/webscrape-ai/actions/workflows/release.yml).
   It verifies the merged commit, tests all five SDKs, tags the tested commit and starts
   each enabled publisher. The run summary links to the individual publisher runs.
   Check each publisher for the actual upload result.

Go becomes available through its Git tag. The other publishers run separately so a failure
on one registry does not cancel another. A successful dispatch only confirms the publisher
started. Never move a public release tag or reuse a published version for changed code.

## Registry setup

Use GitHub repository variables for the switches below. Store credentials in Actions secrets.
The GitHub owner and repository are both `webscrape-ai`. Configure trusted publishing
with the exact workflow filename and environment shown below.

| Registry | Release tag | Workflow | Environment |
| --- | --- | --- | --- |
| [PyPI](https://pypi.org/project/webscrape-ai/) | `python-vX.Y.Z` | `publish-python.yml` | `pypi` |
| [npm](https://www.npmjs.com/package/webscrape-ai) | `node-vX.Y.Z` | `publish-node.yml` | `npm` |
| [crates.io](https://crates.io/crates/webscrape-ai) | `rust-vX.Y.Z` | `publish-rust.yml` | `crates-io` |
| [Go](https://pkg.go.dev/github.com/webscrape-ai/webscrape-ai/sdk/go) | `sdk/go/vX.Y.Z` | `publish-go.yml` | None |
| [Maven Central](https://central.sonatype.com/) | `java-vX.Y.Z` | `publish-java.yml` | `maven-central` |

- **Python** uses [PyPI trusted publishing](https://docs.pypi.org/trusted-publishers/using-a-publisher/).
- **Node.js** uses [npm trusted publishing](https://docs.npmjs.com/trusted-publishers/)
  when configured. Allow direct publishing. Otherwise supply a valid `NPM_TOKEN` with
  write access to this package and permission to publish non-interactively.
  An environment secret takes precedence over a repository secret of the same name.
- **Rust** uses `CARGO_REGISTRY_TOKEN` with permission to publish updates to
  `webscrape-ai`. To switch to [trusted publishing](https://crates.io/docs/trusted-publishing),
  authorize the workflow on crates.io and set `CRATES_TRUSTED_PUBLISHING=true`.
- **Go** needs no registry credentials. The workflow checks the module proxy after tagging.
- **Java** is opt-in. Verify the `ai.webscrape` namespace, publish the signing key's public
  half and generate a [Central Portal user token](https://central.sonatype.org/publish/generate-portal-token/).
  Set `MAVEN_CENTRAL_USERNAME`, `MAVEN_CENTRAL_PASSWORD`, `MAVEN_GPG_PRIVATE_KEY`
  (ASCII-armored) and `MAVEN_GPG_PASSPHRASE` before enabling `MAVEN_CENTRAL_ENABLED=true`.
  The next release includes Maven Central.

## Recover a partial release

Check the registry for the exact version before retrying. If the upload succeeded,
avoid another upload. If a publisher failed before upload, fix its credentials and
re-run that failed job in Actions. If dispatch failed, re-run just the failed dispatch
jobs. They accept an existing tag only when it points to the same commit. If the code
needs a fix, merge it and prepare a higher version.
