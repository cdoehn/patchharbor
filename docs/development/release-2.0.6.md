# PatchHarbor 2.0.6 release preparation

## What changes

The [README](../../README.md) is the complete English guide for first use and
daily operation. It covers installation, a quickstart for an existing checkout,
a tutorial in a new repository, every public command and option, automation and
recovery. The installed help remains available offline. The APT landing page
links directly to the instructions for checking the signing key and configuring
the package source before installing PatchHarbor.

[Specification § 4.4](specification/SPECIFICATION.md) keeps both guides aligned.
A parser comparison covers the Core and watcher command signatures. A separate
isolated workflow exercises a first Task, dry run, real execution, log inspection
and continuation from the resulting reference.

## Version boundary

Upgrade the CLI, watcher and any embedded runtime together. Finish outstanding
work with the matching version first. After updating, create a fresh State with
`patchharbor bundle` and rebuild outstanding Tasks from that reference. A
2.0.5 State, Task or Result cannot serve as a 2.0.6 package. Existing Git
repositories and working files remain in place. The command grammar, JSON
formats, signing key and watcher startup policy stay unchanged.

## Publication checks

Follow the [release sequence](release-runtime.md) and [APT procedure](debian-release.md).
Require local full-suite evidence, both acceptance runs and the prepared package
proofs for one commit. Verify the following original files against their public
downloads before reporting completion.

- `patchharbor-2.0.6.pyz`
- `patchharbor-2.0.6-py3-none-any.whl`
- `patchharbor-2.0.6.tar.gz`
- `patchharbor_2.0.6-1_amd64.deb`
- `runtime-manifest.json`
- `SHA256SUMS`

Verify the Main test badge, Pages installation link, public signing key,
signed APT metadata, package index, package bytes and installed behavior on
all three supported Ubuntu profiles. Preserve the actual run IDs, hashes,
attestations and download evidence with the release records.
