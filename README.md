<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/branding/patchharbor-logo-dark.svg">
    <img src="assets/branding/patchharbor-logo.svg" alt="PatchHarbor – Patch-Paket logo" width="680">
  </picture>
</p>

# PatchHarbor

[![Latest GitHub release](https://img.shields.io/github/v/release/cdoehn/patchharbor)](https://github.com/cdoehn/patchharbor/releases/latest)
[![Tests for the displayed Main commit](https://raw.githubusercontent.com/cdoehn/patchharbor/test-status/tests.svg)](https://github.com/cdoehn/patchharbor/actions/workflows/acceptance-tests.yml?query=branch%3Amain)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](#installation)
[![MIT license](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Platforms: Linux and Windows](https://img.shields.io/badge/platforms-Linux%20%7C%20Windows-lightgrey)](#installation)

**PatchHarbor lets a coding assistant work on a Git repository without giving it
access to your machine.** Send a snapshot, review the proposed files and script,
then run the approved task locally. Return the resulting files and logs to the
assistant, even if a test failed halfway through.

| What you need | What to send | How to create it |
| --- | --- | --- |
| Start a chat or refresh a lost workspace | **State Bundle** with the current working tree and instructions | `patchharbor bundle` |
| Propose a change or run a diagnostic | **Task Bundle** with one entrypoint, optional files and the exact target state | `patchharbor pack` |
| Continue from the actual outcome | **Result Bundle** with the resulting working tree and run evidence | `patchharbor execute` |

Only a Task runs code. PatchHarbor checks the repository ID, commit and working
state. It cannot authenticate the author or sandbox the entrypoint. Review the
script **and** payload before execution. Anyone who can write eligible Tasks to
a watched Exchange can cause code to run with the watcher's permissions.

## Installation

Choose **one** installation route. Full installations provide `patchharbor` and
`patchharbor-watcher`. Installing either command leaves the watcher stopped
unless you already started one yourself. Core-PYZ contains only Core.

Use CPython **3.10+** and Git for repository operations. Install Bash or
PowerShell to match the scripts you intend to run. Inspect, Pack and validation
against a file need neither a local checkout nor a shell. Examples use Bash
unless marked PowerShell. Use [published releases](https://github.com/cdoehn/patchharbor/releases)
for downloads. If reading ahead of a release, use a version that has actually
been published and follow its matching documentation.

### Ubuntu APT

For **Ubuntu 22.04, 24.04 or 26.04 on amd64**, use the
[signed archive on GitHub Pages](https://cdoehn.github.io/patchharbor/).
All three use `stable main`. The DEB includes the CLI, watcher, system Python
API, Bash completion and both manpages. It uses Ubuntu's Python and Git.

Install the prerequisites and check the [public key](https://cdoehn.github.io/patchharbor/patchharbor.asc)
against the full primary fingerprint in the [release notes](https://github.com/cdoehn/patchharbor/releases/latest).
The following block stops on a mismatch. It limits trust to this APT source.

```bash
(
  set -euo pipefail
  sudo apt update
  sudo apt install ca-certificates curl gnupg
  keydir=$(mktemp -d)
  trap 'rm -rf "$keydir"' EXIT
  curl -fsSLo "$keydir/patchharbor.asc" https://cdoehn.github.io/patchharbor/patchharbor.asc
  expected=BEF14168CC85077E248114893AF5AE19364AB26F
  actual=$(gpg --batch --homedir "$keydir" --with-colons --show-keys "$keydir/patchharbor.asc" |
    awk -F: '$1=="pub" {want=1} $1=="fpr" && want {print $10; want=0}')
  if [[ "$actual" != "$expected" ]]; then
    echo "Unexpected PatchHarbor signing key" >&2
    exit 1
  fi
  gpg --batch --homedir "$keydir" --dearmor -o "$keydir/patchharbor.gpg" "$keydir/patchharbor.asc"
  sudo install -Dm644 "$keydir/patchharbor.gpg" /usr/share/keyrings/patchharbor.gpg
  echo 'deb [arch=amd64 signed-by=/usr/share/keyrings/patchharbor.gpg] https://cdoehn.github.io/patchharbor/ stable main' |
    sudo tee /etc/apt/sources.list.d/patchharbor.list
  sudo apt update
  sudo apt install --no-install-recommends patchharbor
  /usr/bin/patchharbor --version
)
```

Run `apt-cache policy patchharbor` to check the selected version and origin.
Read `man patchharbor` or `man patchharbor-watcher` offline.

### Offline DEB

If you want one system package without adding a source, download it with a
current GitHub CLI on a connected machine. Run the following in a fresh directory.
Transfer the verified file to the target. Installation needs no network when
the Ubuntu dependencies are already present.

```bash
gh release download v2.0.5 --repo cdoehn/patchharbor \
  --pattern patchharbor_2.0.5-1_amd64.deb --pattern SHA256SUMS
sha256sum --check --ignore-missing SHA256SUMS
gh attestation verify ./patchharbor_2.0.5-1_amd64.deb --repo cdoehn/patchharbor
```

After both checks succeed, install the same bytes on the target.

```bash
sudo apt install --no-install-recommends ./patchharbor_2.0.5-1_amd64.deb
```

### pipx and uv

For a single user, install the full release wheel with either
[pipx](https://pipx.pypa.io/stable/) or [uv](https://docs.astral.sh/uv/concepts/tools/).
Use the wheel URL directly. You do not need a package index entry for PatchHarbor.

```bash
wheel=https://github.com/cdoehn/patchharbor/releases/download/v2.0.5/patchharbor-2.0.5-py3-none-any.whl
pipx install "$wheel"
pipx ensurepath
```

For uv, use the following commands instead.

```bash
uv tool install https://github.com/cdoehn/patchharbor/releases/download/v2.0.5/patchharbor-2.0.5-py3-none-any.whl
uv tool update-shell
```

For **all Linux users** via pipx, the explicit [shared paths](https://pipx.pypa.io/stable/how-to/configure-paths.html#install-for-all-users)
also work with pipx versions that lack `--global`. Keep these environment
settings for later management of this installation.

```bash
sudo env PIPX_HOME=/opt/pipx PIPX_BIN_DIR=/usr/local/bin \
  PIPX_MAN_DIR=/usr/local/share/man \
  pipx install "https://github.com/cdoehn/patchharbor/releases/download/v2.0.5/patchharbor-2.0.5-py3-none-any.whl"
```

To build from source instead, use `pipx install "git+https://github.com/cdoehn/patchharbor.git@v2.0.5"`.
Replace the tag with `@dev` for a development build. Source builds require Git
and build dependencies. To verify the exact published wheel first, download it
along with `SHA256SUMS`, check the digest and install its local path.

### Windows

Use a virtual environment to keep both launchers together. The Python launcher
below selects Python 3.12. Choose an installed, supported CPython version.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install "https://github.com/cdoehn/patchharbor/releases/download/v2.0.5/patchharbor-2.0.5-py3-none-any.whl"
.\.venv\Scripts\patchharbor.exe --version
.\.venv\Scripts\patchharbor-watcher.exe --help
```

Use these full paths or activate the environment before following the remaining
examples. A native Windows entrypoint can use Windows PowerShell or PowerShell 7.
On Linux, `python3 -m venv .venv` and `.venv/bin/python -m pip install "$wheel"`
give the same isolated installation.

### Standalone Core

Download `patchharbor-2.0.5.pyz` and `SHA256SUMS` from the same release. Compare
the file's SHA-256 with a trusted digest before running it.

```bash
sha256sum --check --ignore-missing SHA256SUMS
python3 -I -S -B ./patchharbor-2.0.5.pyz --help
```

Use that Python invocation in place of `patchharbor` for Core commands. It
runs without installing packages. For a copy of the Core you already have,
use `patchharbor runtime export`. Watcher modes require a full install.

### Update or remove

Let an active Execute finish and stop the watcher before switching versions.
Use the same manager and location that installed the commands.

| Installation | Update | Remove |
| --- | --- | --- |
| APT | `sudo apt update` then `sudo apt install --only-upgrade patchharbor` | `sudo apt remove patchharbor` |
| Local DEB | Install the next verified DEB with `sudo apt install ./FILE.deb` | `sudo apt remove patchharbor` |
| pipx | `pipx install --force "$wheel"` with the new URL and original environment | `pipx uninstall patchharbor` with that environment |
| uv | `uv tool install --reinstall "$wheel"` with the new URL | `uv tool uninstall patchharbor` |
| venv | Run its Python with `-m pip install --upgrade "$wheel"` | Run it with `-m pip uninstall patchharbor` |

Use `sudo apt-mark hold patchharbor` to freeze the installed DEB and
`sudo apt-mark unhold patchharbor` to allow upgrades again. Removing a package
leaves personal registry data, repositories, Exchanges and exported runtimes in
place. To retire the archive too, remove only its source list and keyring shown
above and refresh APT.

Reopen the shell after PATH changes. On Bash use `type -a patchharbor patchharbor-watcher`
and `hash -r`. On PowerShell use `Get-Command patchharbor,patchharbor-watcher -All`.
A user installation can shadow `/usr/bin/patchharbor`. Check `patchharbor --version`
and the watcher's launch path before restarting it.

**After a product update, create a new State Bundle.** State, Task and Result
must match the running product version and current formats exactly. Packages
are never migrated. A Debian revision alone does not change the product version.

The installed CLI is the complete, English operator manual:

```sh
patchharbor --help
patchharbor help workflow
patchharbor help installation
patchharbor COMMAND --help
```

## Development and integration

The [development index](docs/development/README.md) contains specifications,
architecture, plans, testing and release procedures. The
[Python API contract](docs/development/python-api.md) describes integrations.
The generated `CHAT_INSTRUCTIONS.md` inside each reference bundle is the handoff
contract for that particular repository state; its source template is maintained
under `docs/development/templates`.

Licensed under the [MIT License](LICENSE).
