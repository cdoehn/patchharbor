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

## Quickstart

Already have a Git checkout with at least one commit? From that checkout, choose
an **Exchange** directory outside all registered repositories. This is the folder
for snapshots, approved Tasks and Results. The setup commands are local to this
checkout. If it is already configured, start with `patchharbor configure show`.

```bash
patchharbor --version
patchharbor register
patchharbor configure exchange-directory "$HOME/PatchHarbor-Exchange"
patchharbor configure show
patchharbor bundle
```

1. **Send the State.** Open the returned ZIP privately and check what you are
   about to share. It includes staged and unstaged changes and non-ignored
   untracked files. Give it to the assistant with a concrete request such as
   “Read CHAT_INSTRUCTIONS.md, fix the failing parser test and return one Task
   Bundle. Run the tests locally through the entrypoint. Do not push.”
2. **Review the Task.** Keep it outside the watched directory while you inspect
   the proposed script and files. Verify its full hash against the one you
   received through a trusted channel. Choose manual execution or a watcher.
3. **Run it manually** with the actual path in place of `task.zip`. Proceed
   only if the previous step succeeded and you trust the changes.

```bash
patchharbor inspect "$HOME/Downloads/task.zip"
patchharbor validate "$HOME/Downloads/task.zip" --repository .
patchharbor execute --dry-run "$HOME/Downloads/task.zip"
patchharbor execute "$HOME/Downloads/task.zip"
```

4. **Return the Result from the real run.** A dry run may also produce a ZIP.
   Check the run ID and `dry_run` in `logs/run.json`. Send the actual Result
   back, including failures, so that the next Task uses the files that now exist.

For automatic operation, publish only the reviewed, complete Task to the Exchange
and let the watcher run it once. Do not manually execute
it in parallel. For a new chat or a lost workspace, run `patchharbor bundle`
again. A new State captures today's files without recreating a lost run log.

## Tutorial

**Change a greeting and verify what ran.** This self-contained example uses
Bash, Git, Python 3 and a full installation. You play both sides of the
exchange. Keep the same terminal for all four steps. Each run gets a new
temporary project. Leave the watcher stopped during this exercise.

### 1. Capture a clean starting point

```bash
demo=$(mktemp -d)
mkdir "$demo/contents"
git init -q "$demo/project"
cd "$demo/project"
printf 'Hello\n' > greeting.txt
git add greeting.txt
git -c user.name="Demo" -c user.email=demo@example.invalid commit -qm "Initial greeting"

patchharbor register
patchharbor configure exchange-directory "$demo/exchange"
patchharbor context --json
patchharbor bundle --json > "$demo/state.json"
state=$(python3 -c 'import json,sys; print(json.load(sys.stdin)["result"]["state_bundle_path"])' < "$demo/state.json")
printf 'State: %s\n' "$state"
```

The context should report `dirty: false`. Keep the JSON and Task contents
outside the checkout. Creating them inside it would change the very state the
Task needs to match.

### 2. Prepare the replacement and its check

The assistant normally performs this step in its own workspace using the
State ZIP. Here the payload replaces a tracked file. The entrypoint checks
the installed file in the target checkout.

```bash
printf 'Hello from PatchHarbor\n' > "$demo/contents/greeting.txt"
cat > "$demo/contents/run.sh" <<'SCRIPT'
#!/usr/bin/env bash
# PATCHHARBOR
set -eu
grep -Fx 'Hello from PatchHarbor' greeting.txt
SCRIPT

task="$demo/greeting.zip"
patchharbor pack "$demo/contents" --reference-bundle "$state" \
  --entrypoint run.sh --mode run.sh=0755 --output "$task"
patchharbor inspect "$task" --json
patchharbor validate "$task" --reference-bundle "$state"
```

Look for `run.sh` as the entrypoint and `greeting.txt` as a payload. The reference
check establishes that the proposal is for the State you supplied. The ZIP is
still outside the Exchange.

### 3. Check the live target and run the Task

```bash
patchharbor validate "$task" --repository .
patchharbor execute --dry-run "$task"
git diff --exit-code -- greeting.txt
```

The dry run leaves the greeting untouched. The diff should be empty. If a
check fails, stop and diagnose the mismatch with `patchharbor help troubleshooting`. Otherwise run

```bash
patchharbor execute "$task" --json > "$demo/execution.json"
git diff -- greeting.txt
```

The diff now replaces `Hello` with `Hello from PatchHarbor`. The script only
checked the new contents, so the change remains available to review in Git.

### 4. Read the actual Result

```bash
python3 - "$demo/execution.json" <<'PY'
import json, sys, zipfile
from pathlib import Path

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
result = report["result"]
print("Exit:", report["process_exit_code"], "Primary:", result["primary_result"])
print("Result:", result["result_bundle"], "Replay:", result["attempt_persistence"])
path = result["result_bundle"]["path"]
if path:
    with zipfile.ZipFile(path) as archive:
        run = json.loads(archive.read("logs/run.json"))
        print("Run:", run["run_id"], "Dry run:", run["dry_run"])
        if "logs/execution.log" in archive.namelist():
            print(archive.read("logs/execution.log").decode("utf-8", "replace"))
PY
```

Expect exit code `0`, `entrypoint_started` true, `dry_run` false and the new
greeting in the execution log. Use that Result as the reference for a follow-up
Task. If you commit or edit the files yourself first, create a fresh State.

When finished, run `patchharbor unregister "$demo/project"` to remove the demo
from your registry. Run `cd -` to leave the checkout. The files remain under
`$demo` for inspection.

## Development and integration

The [development index](docs/development/README.md) contains specifications,
architecture, plans, testing and release procedures. The
[Python API contract](docs/development/python-api.md) describes integrations.
The generated `CHAT_INSTRUCTIONS.md` inside each reference bundle is the handoff
contract for that particular repository state; its source template is maintained
under `docs/development/templates`.

Licensed under the [MIT License](LICENSE).
