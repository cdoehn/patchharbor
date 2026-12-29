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
| Start a chat or refresh a lost workspace | **State Bundle** with the current working tree and instructions | [`patchharbor bundle`](#cmd-bundle) |
| Propose a change or run a diagnostic | **Task Bundle** with one entrypoint, optional files and the exact target state | [`patchharbor pack`](#cmd-pack) |
| Continue from the actual outcome | **Result Bundle** with the resulting working tree and run evidence | [`patchharbor execute`](#cmd-execute) |

Of these three bundles, only a Task runs code. PatchHarbor checks the repository ID, commit and working
state. It cannot authenticate the author or sandbox the entrypoint. Review the
script **and** payload before execution. Anyone who can write eligible Tasks to
a watched Exchange can cause code to run with the watcher's permissions.

## Contents

1. [Installation](#installation) · [Ubuntu APT](#ubuntu-apt) · [DEB](#offline-deb) · [pipx and uv](#pipx-and-uv) · [Windows](#windows) · [Core-PYZ](#standalone-core)
2. [Quickstart](#quickstart) for an existing repository
3. [Tutorial](#tutorial) from a new repository to a verified Result
4. [Operator’s guide](#operations) · [Watcher](#watcher-operation) · [Monitor](#monitor-keys) · [Limits](#size-limits)
5. [Command reference](#command-reference) with examples, arguments and options
6. [Automation and troubleshooting](#automation) · [JSON](#json-output) · [Exit codes](#exit-codes) · [Recovery](#recovery)
7. [Development and integration](#development-and-integration)

## Installation

Choose **one** installation route. Full installations provide `patchharbor` and
`patchharbor-watcher`. Installation does not start or enable a watcher. Core-PYZ
contains only Core.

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
gh release download v2.0.6 --repo cdoehn/patchharbor \
  --pattern patchharbor_2.0.6-1_amd64.deb --pattern SHA256SUMS
sha256sum --check --ignore-missing SHA256SUMS
gh attestation verify ./patchharbor_2.0.6-1_amd64.deb --repo cdoehn/patchharbor
```

After both checks succeed, install the same bytes on the target.

```bash
sudo apt install --no-install-recommends ./patchharbor_2.0.6-1_amd64.deb
```

### pipx and uv

For a single user, install the full release wheel with either
[pipx](https://pipx.pypa.io/stable/) or [uv](https://docs.astral.sh/uv/concepts/tools/).
Use the wheel URL directly. You do not need a package index entry for PatchHarbor.

```bash
wheel=https://github.com/cdoehn/patchharbor/releases/download/v2.0.6/patchharbor-2.0.6-py3-none-any.whl
pipx install "$wheel"
pipx ensurepath
```

For uv, use the following commands instead.

```bash
uv tool install https://github.com/cdoehn/patchharbor/releases/download/v2.0.6/patchharbor-2.0.6-py3-none-any.whl
uv tool update-shell
```

For **all Linux users** via pipx, the explicit [shared paths](https://pipx.pypa.io/stable/how-to/configure-paths.html#install-for-all-users)
also work with pipx versions that lack `--global`. Keep these environment
settings for later management of this installation.

```bash
sudo env PIPX_HOME=/opt/pipx PIPX_BIN_DIR=/usr/local/bin \
  PIPX_MAN_DIR=/usr/local/share/man \
  pipx install "https://github.com/cdoehn/patchharbor/releases/download/v2.0.6/patchharbor-2.0.6-py3-none-any.whl"
```

To build from source instead, use `pipx install "git+https://github.com/cdoehn/patchharbor.git@v2.0.6"`.
Replace the tag with `@dev` for a development build. Source builds require Git
and build dependencies. To verify the exact published wheel first, download it
along with `SHA256SUMS`, check the digest and install its local path.

### Windows

Use a virtual environment to keep both launchers together. The Python launcher
below selects Python 3.12. Choose an installed, supported CPython version.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install "https://github.com/cdoehn/patchharbor/releases/download/v2.0.6/patchharbor-2.0.6-py3-none-any.whl"
.\.venv\Scripts\patchharbor.exe --version
.\.venv\Scripts\patchharbor-watcher.exe --help
```

Use these full paths or activate the environment before following the remaining
examples. A native Windows entrypoint can use Windows PowerShell or PowerShell 7.
On Linux, `python3 -m venv .venv` and `.venv/bin/python -m pip install "$wheel"`
give the same isolated installation.

### Standalone Core

Download `patchharbor-2.0.6.pyz` and `SHA256SUMS` from the same release. Compare
the file's SHA-256 with a trusted digest before running it.

```bash
sha256sum --check --ignore-missing SHA256SUMS
python3 -I -S -B ./patchharbor-2.0.6.pyz --help
```

Use that Python invocation in place of `patchharbor` for Core commands. It
runs without installing packages. For a copy of the Core you already have,
use [runtime export](#cmd-runtime-export). Watcher modes require a full install.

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
   task="$HOME/Downloads/task.zip"
   patchharbor inspect "$task" &&
     patchharbor validate "$task" --repository . &&
     patchharbor execute --dry-run "$task"
   ```

   Review the checks, then run the same file once.

   ```bash
   patchharbor execute "$task"
   ```

4. **Return the Result from the real run.** A dry run may also produce a ZIP.
   Check the run ID and `dry_run` in `logs/run.json`. Send the actual Result
   back, including failures, so that the next Task uses the files that now exist.

For automatic operation, publish only the reviewed, complete Task to the Exchange
and let the [watcher](#watcher-operation) run it once. Do not manually execute
it in parallel. For a new chat or a lost workspace, run `patchharbor bundle`
again. A new State captures the current files without recreating a lost run log.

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
check fails, stop and [diagnose the mismatch](#recovery). Otherwise run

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

<a id="operations"></a>
## Operator’s guide

### Repositories, chats and Exchanges

Each physical checkout has its own ID, even when two clones share the same Git
history. Registration writes `.patchharbor/id` and `.patchharbor/config.json`,
updates the user registry and adds a local Git exclusion. It leaves the project's
`.gitignore` alone. Register a new clone separately. If a checkout really moved,
register it at its new location after the old path is gone.

The Exchange is a folder outside registered checkouts. It can be shared across
projects. Routing uses the Task's full identity, base commit and state
fingerprint. Avoid using a shared writable download directory for automatic
execution. Publish an approved file by renaming it from a staging location on
the same filesystem, after the complete download has finished. A rename across
filesystems can become a copy.

- **Existing chat** — Supply the latest Result, including any work retained
  after a failure. The assistant can prepare a correction against that exact state.
- **New chat or changed checkout** — Supply a fresh State. It includes a snapshot,
  `CHAT_INSTRUCTIONS.md`, `environment.json` and two [handoff tools](#handoff-tools).
  The ZIP omits Git history and ignored untracked files. Tracked secrets and
  ordinary untracked files can still be present. Review the ZIP before sharing.
- **Manual execution** — Keep the Task private and pass its path explicitly.
  If you omit the path, the current registered checkout scopes discovery.
- **Automatic execution** — Give one watcher access to the configured Exchanges.
  Failed, unchanged Tasks are skipped on subsequent automatic scans. A manual
  retry still requires the correct state. Successful Tasks remain replay-protected.

<details>
<summary>Existing registration without a local configuration</summary>

If you have confirmed that this is an older, intact registration with a missing
local configuration, let running jobs finish and stop the watcher. Keep the
existing ID, registry and replay evidence. Create only the missing
`.patchharbor/config.json` in that checkout with the following content.

```json
{
  "format_version": 1,
  "exchange_directory": null,
  "bundle_suffix": "",
  "archive_directory": "PatchHarbor-Archive"
}
```

Run `patchharbor configure exchange-directory DIRECTORY`, set any desired
suffix or archive preference and review `patchharbor configure show`. Never
overwrite an existing configuration to fix a registration conflict. No global
settings or older bundles are imported.

</details>

### Watcher operation

Choose **one** controller for the registered checkouts. Use a second terminal
for the read-only monitor. Starting a watcher can execute eligible Tasks.

| Storage | Foreground command | Timing |
| --- | --- | --- |
| Local Linux or Windows filesystem | `patchharbor-watcher` | Waits for five quiet seconds after filesystem events. |
| CIFS or unreliable filesystem events | `patchharbor watcher poll` | Checks immediately, then waits four seconds after a check finishes. |
| Shared storage with a custom delay | `patchharbor-watcher poll -i 2.5` | Waits 2.5 seconds after each completed check, including long Tasks. |

Linux event mode uses inotify. Windows uses native notifications. Git-only
changes do not trigger an Exchange scan. Event mode does not silently switch to
polling. Stop foreground operation with Ctrl+C. On Android or Termux use manual
Execute.

For a **Linux systemd user service**, install and inspect the event-mode unit
first. Confirm that `ExecStart` points to the intended installation.

```bash
patchharbor-watcher --install-systemd-user-unit
systemctl --user daemon-reload
systemctl --user cat patchharbor-watcher.service
```

Enable the service only when you want automatic execution. The installer does
not enable it. These commands start it, check its state and read recent logs.

```bash
systemctl --user enable --now patchharbor-watcher.service
systemctl --user status patchharbor-watcher.service
journalctl --user -u patchharbor-watcher.service -n 50
```

Use `systemctl --user stop patchharbor-watcher.service` to stop the service now
or `systemctl --user disable --now patchharbor-watcher.service` to also disable
future starts. The generated unit uses events. For CIFS, run the polling
command explicitly instead of enabling that unit.

### Monitor keys

Open `patchharbor monitor` in a terminal of at least 60 columns and 15 rows.
The watcher status and five lines of activity keep the current step in context.
Green checks mark success, red crosses mark failure and a cyan spinner marks
work in progress. Purple entries are possible next steps. Gray means waiting or
unknown. Times are local. Long IDs start with six visible characters.

| Key | Action |
| --- | --- |
| `1` … `7` | Choose overview, exchanges, bundles, history, logs, live or live logs. |
| `l` (lowercase L) | Jump to an active operation and its repository. |
| Tab | Move between the repository list, details and content when present. |
| ↑ / ↓ or `k` / `j` | Select an item or scroll the focused pane. |
| Page Up / Page Down | Move by eight rows. |
| `/`, Enter, Esc | Search the focused list, accept the filter or cancel editing. |
| `a` / `s` | Include the archive or reverse the ordering. |
| `v` / `g` | Toggle complete IDs or Git details. |
| `r` / `?` / `q` | Refresh, toggle key help or close this viewer. |

The monitor reports observable operations and available labels, including
the repository, bundle number and entrypoint when known. A forecast cannot
tell you what an arbitrary script will commit. Stale data or a missing log is
not proof that a process stopped. Other viewers keep their own filters.

### Files and entrypoints

Use a private contents directory. Pack creates `task.json` and the reserved
`PATCHHARBOR_META` resources. Put only the entrypoint and intended payload
inside. Payload files are written **before** the entrypoint starts in the
registered repository. Ship a diff for the script to apply if you need control
over when each change lands. For several commits, let the script apply, check
and commit each state in turn. A later failure leaves earlier changes intact.

- Use relative paths with `/`, ASCII letters, digits, dot, underscore and
  hyphen. The limits are 128 characters per component and 512 per path.
  Avoid case collisions, device names, trailing dots, `..`, `.git`,
  `.patchharbor`, symlinks, reparse points and special files.
- A UTF-8 script needs a complete line exactly equal to `# PATCHHARBOR`.
  Use `#!/usr/bin/env bash`, `#!powershell.exe` or `#!pwsh` as the first line
  to select an installed interpreter. Without a shebang the default is Bash on
  POSIX and Windows PowerShell on Windows. The file extension does not select
  the interpreter. See `patchharbor help scripts` for every accepted spelling.
- New files default to `0644`. Explicit modes cannot request special bits or
  group/other write access. Existing regular files retain ordinary permissions.
  Windows ACLs are separate from archive permission bits.

### Size limits

| Resource | Default |
| --- | --- |
| Input bundle, generated Task or single content item | 256 MiB |
| Expanded ZIP data or reconstructed snapshot | 512 MiB |
| Outer ZIP entries / stored repository files | 250,012 / 250,000 |
| Pack scan, including directories and the root | 10,000 filesystem nodes |
| Individual handoff resource | 128 KiB |
| Embedded Core-PYZ | 16 MiB archive, 32 MiB expanded, 1,000 entries, 1 MiB recipe |

`--force` lifts byte and count budgets **for one explicit invocation**.
Use it separately at each step that needs it. Allow enough memory and disk
space. Hashes, path rules, format, version, binding, replay, locks and output
collision checks still apply. The watcher, monitor and `fs run` keep their
own limits. A Task cannot turn on this option for its recipient.

## Command reference

Choose a task below. Each link leads to the command's syntax, effects and a
working example. Replace example paths and uppercase values with your own.
Square brackets mark optional arguments. A vertical bar separates alternatives.
Common display options are listed [once for both programs](#cmd-core).

| Task | Commands |
| --- | --- |
| Discover | [`patchharbor`](#cmd-core) · [`help`](#cmd-help) |
| Connect a checkout | [`register`](#cmd-register) · [`registry`](#cmd-registry) · [`registry list`](#cmd-registry-list) · [`unregister`](#cmd-unregister) · [`context`](#cmd-context) |
| Configure the Exchange | [`configure`](#cmd-configure) · [`exchange-directory`](#cmd-configure-exchange-directory) · [`bundle-suffix`](#cmd-configure-bundle-suffix) · [`archive-dir`](#cmd-configure-archive-dir) · [`show`](#cmd-configure-show) |
| Exchange work | [`bundle`](#cmd-bundle) · [`pack`](#cmd-pack) · [`inspect`](#cmd-inspect) · [`validate`](#cmd-validate) · [`execute`](#cmd-execute) · [`apply`](#cmd-apply) |
| Watch and observe | [`watcher`](#cmd-watcher) · [`watcher poll`](#cmd-watcher-poll) · [`patchharbor-watcher`](#cmd-standalone) · [`patchharbor-watcher poll`](#cmd-standalone-poll) · [`monitor`](#cmd-monitor) |
| Export Core | [`runtime`](#cmd-runtime) · [`runtime export`](#cmd-runtime-export) |
| Run a standalone script | [`fs`](#cmd-fs) · [`fs run`](#cmd-fs-run) |
| Work in a chat | [`pyz_bootstrap.py` and `chat_output.py`](#handoff-tools) |

### Discovery and common options

<a id="cmd-core"></a>
#### `patchharbor`

**Usage** `patchharbor [OPTIONS] COMMAND ... | patchharbor --version`

Start with `patchharbor --help`. Groups require a subcommand. Use the exact
option name, as abbreviated long options are rejected. Common options can go
before the command or at the command level. Put each command's own options after
its name.

| Option | Scope and effect |
| --- | --- |
| `-h`, `--help` | Both programs, at any level. Show syntax and available commands or options, then exit without performing the operation. |
| `--plain` | Both programs. Request undecorated, colorless console output. For a single noninteractive monitor snapshot use `--once`. |
| `--no-color` | Both programs. Turn off color while retaining the human display. `NO_COLOR` also disables color. |
| `-v`, `--verbose` | Core at any level. Show available internal activity such as Git, file and ZIP operations. The requested operation still runs. This is different from the interactive monitor key `v`. |
| `--version` | Core root only. Print the installed product version and exit. |

```bash
patchharbor --version
patchharbor --plain --help
patchharbor -v context
patchharbor --no-color configure show
```

`--json` and `--force` are available only on the commands that list them.
JSON uses full identifiers and machine-readable data. Force applies the
[resource override](#size-limits) once, without disabling integrity checks.

<a id="cmd-help"></a>
#### `patchharbor help`

**Usage** `patchharbor help [TOPIC]`

Read the installed manual without opening a repository. The default topic is
`workflow`. Use `patchharbor help --help` for the topic list. To see the exact
options for one command, put `--help` after that command.

| Topic | What it explains |
| --- | --- |
| `workflow` | Start a chat, exchange ZIPs and continue from a Result. |
| `installation` | Install, verify, upgrade or remove a runtime and watcher. |
| `packages` | Prepare files, set permissions and use references and size overrides. |
| `watcher` | Choose events or polling and manage the Linux user service. |
| `monitor` | Interpret the timeline, views, keys, freshness and observation limits. |
| `scripts` | Select an interpreter, mark a script and use ScriptBundles or optional messages. |
| `cache` | Understand what the disposable SQLite scan cache reuses. |
| `troubleshooting` | Interpret tool errors, diagnose a failed Task and recover safely. |

```bash
patchharbor help installation
patchharbor pack --help
patchharbor watcher poll -h
```

### Repository identity

<a id="cmd-register"></a>
#### `patchharbor register`

**Usage** `patchharbor register [REPOSITORY] [--new-id]`

Register the current checkout or the given path. Git must have a committed HEAD.
Repeated registration reuses an intact identity. Registration does not choose
an Exchange. Next run [configure show](#cmd-configure-show) inside the checkout.

| Option | Effect |
| --- | --- |
| `--new-id` | Deliberately give this instance a new UUID. This invalidates previous bindings. Do not use it to repair missing settings. |

```bash
patchharbor register ~/src/example
```

<a id="cmd-registry"></a>
#### `patchharbor registry`

**Usage** `patchharbor registry COMMAND`

Inspect the current user's registration records. The available action is
[`list`](#cmd-registry-list). Use `patchharbor registry --help` to discover it.

<a id="cmd-registry-list"></a>
#### `patchharbor registry list`

**Usage** `patchharbor registry list [--json]`

List each registered checkout, path and status (`ok`, `missing` or `conflict`).
Inspect stale entries before removing anything.

| Option | Effect |
| --- | --- |
| `--json` | Return full UUIDs, paths and registration statuses in `result.repositories`. |

```bash
patchharbor registry list --json
```

<a id="cmd-unregister"></a>
#### `patchharbor unregister`

**Usage** `patchharbor unregister REPOSITORY_OR_REPO_ID`

Remove the central mapping for one registered path or complete UUID. Six-character
display prefixes are insufficient. Local identity, configuration, Git exclusions,
files and execution evidence remain. Register again to restore the mapping.

```bash
patchharbor unregister ~/src/retired-project
```

<a id="cmd-context"></a>
#### `patchharbor context`

**Usage** `patchharbor context [REPOSITORY] [--json]`

Describe a registered checkout without writing a ZIP. Omit the path to use
the current directory. A dirty state includes changes since the base commit.

| Option | Effect |
| --- | --- |
| `--json` | Return full repository ID, physical path, base commit, dirty flag, state fingerprint and algorithm for machine use. |

```bash
patchharbor context ~/src/example --json
```

### Repository settings

<a id="cmd-configure"></a>
#### `patchharbor configure`

**Usage** `patchharbor configure COMMAND`

Manage `.patchharbor/config.json` from the registered checkout or one of its
subdirectories. There is no global Exchange fallback. Run
`patchharbor configure --help` for the four actions below.

<a id="cmd-configure-exchange-directory"></a>
#### `patchharbor configure exchange-directory`

**Usage** `patchharbor configure exchange-directory DIRECTORY`

Create the directory if needed, check its physical location and store the
resolved path. Never overlap it with a registered repository. Several
repositories may share the same Exchange.

```bash
patchharbor configure exchange-directory "$HOME/PatchHarbor-Exchange"
```

<a id="cmd-configure-bundle-suffix"></a>
#### `patchharbor configure bundle-suffix`

**Usage** `patchharbor configure bundle-suffix (SUFFIX | --clear)`

Append a literal suffix after `.zip`. For example, `.txt` produces `.zip.txt`
with unchanged ZIP contents. Use 1–32 ASCII letters, digits, dots, underscores or
hyphens, including a letter or digit. Consecutive dots, trailing dots and temporary
download extensions such as `.part` are rejected. Create a fresh State to pass
the preference to Pack.

| Option | Effect |
| --- | --- |
| `--clear` | Return to plain `.zip` filenames for new bundles. Omit the suffix argument. |

```bash
patchharbor configure bundle-suffix .txt
patchharbor configure bundle-suffix --clear
```

<a id="cmd-configure-archive-dir"></a>
#### `patchharbor configure archive-dir`

**Usage** `patchharbor configure archive-dir (NAME | --clear)`

Choose the direct Exchange subfolder for proven obsolete bundles. The default
is `PatchHarbor-Archive`. Use one portable name of up to 128 ASCII letters,
digits, dots, underscores or hyphens. Paths, reserved device names, traversal
and trailing dots are invalid. An empty name disables archiving. Age or a
filename alone does not establish that a bundle can be moved.

| Option | Effect |
| --- | --- |
| `--clear` | Disable automatic archiving. Omit `NAME`. Existing archived files stay where they are. |

```bash
patchharbor configure archive-dir Archive
patchharbor configure archive-dir --clear
```

<a id="cmd-configure-show"></a>
#### `patchharbor configure show`

**Usage** `patchharbor configure show`

Read the local config path, Exchange, suffix and archive folder.
An empty suffix or archive means the feature is disabled. A stored path alone
does not guarantee that its mount is reachable.

```bash
patchharbor configure show
```

### State, Task and Result

<a id="cmd-bundle"></a>
#### `patchharbor bundle`

**Usage** `patchharbor bundle [REPOSITORY] [--output-dir DIRECTORY] [--force] [--json]`

Capture a State Bundle from the registered checkout at `REPOSITORY` or the
current directory. It contains the base files and local changes, without
the Git history. Use this to start a conversation or refresh a stale reference.
It supplies no evidence that a previous Task ran.

| Option | Effect |
| --- | --- |
| `--output-dir DIRECTORY` | Write this State outside registered repositories, creating the directory if needed. The default is the checkout's Exchange. An override leaves its settings intact. |
| `--force` | Lift the size and file-count budgets for this capture and publication. |
| `--json` | Provide the full run ID and binding, `state_bundle_status` and `state_bundle_path`. |

```bash
patchharbor bundle ~/src/example --output-dir ~/handoffs --json
```

<a id="cmd-pack"></a>
#### `patchharbor pack`

**Usage** `patchharbor pack CONTENT_DIRECTORY --reference-bundle REFERENCE_ZIP --entrypoint PACKAGE_PATH (--output TASK_ZIP | --output-dir DIRECTORY) [--mode PACKAGE_PATH=MODE]... [--force] [--json]`

Create and validate one Task from a prepared directory. Pack reads the
[entrypoint and payload files](#files-and-entrypoints), generates the manifest
and embeds the exact reference binding. It never runs the script or overwrites
an existing target. Prepare the Task outside any watched directory.

| Option | Effect |
| --- | --- |
| `--reference-bundle REFERENCE_ZIP` | Required. Use the complete, current State or Result ZIP to supply the target binding and filename suffix. |
| `--entrypoint PACKAGE_PATH` | Required. Name one marked script inside the contents tree using a relative package path. |
| `--output TASK_ZIP` | Choose an exact new filename ending in `.zip` plus the reference suffix. Its parent must already exist outside the contents tree. |
| `--output-dir DIRECTORY` | Instead of `--output`, choose an existing directory outside the contents tree and let Pack generate the filename. Supply exactly one destination. |
| `--mode PACKAGE_PATH=MODE` | Set a four-digit octal permission such as `run.sh=0755` for a named input. Repeat for distinct paths only. See [permission rules](#files-and-entrypoints). |
| `--force` | Lift size and count limits for reading the reference, scanning contents, packing and validating this Task. |
| `--json` | Return the actual path, package ID, byte size, Task and reference hashes, validation details and warnings. |

```bash
patchharbor pack ./contents --reference-bundle ./state.zip \
  --entrypoint run.sh --mode run.sh=0755 --mode notes.txt=0600 \
  --output-dir ./out --json
```

The example assumes `run.sh` and `notes.txt` are in `contents` and `out` exists.
Use the exact path returned by Pack in the following commands.

<a id="cmd-inspect"></a>
#### `patchharbor inspect`

**Usage** `patchharbor inspect TASK_ZIP [--force] [--json]`

Read and check the structure, format, version, contents and entrypoint of one
explicit Task without executing it or opening a local checkout. Inspect the
actual script and files separately to establish whether you trust them.

| Option | Effect |
| --- | --- |
| `--force` | Allow inspection beyond the usual ZIP and content budgets. |
| `--json` | Include manifest fields, entry roles, sizes, modes, hashes, messages and warnings. |

```bash
patchharbor inspect ./task.zip --json
```

<a id="cmd-validate"></a>
#### `patchharbor validate`

**Usage** `patchharbor validate TASK_ZIP [--repository REPOSITORY | --reference-bundle REFERENCE_ZIP] [--force] [--json]`

Validate the Task without executing or publishing a Result. With no selector,
the scope is `package` and `binding_matches` is null. Choose **at most one**
selector. A successful comparison describes what was checked at that moment.
Execute checks eligibility again under lock.

| Option | Effect |
| --- | --- |
| `--repository REPOSITORY` | Compare against the live registered checkout, including its current local changes. Use `.` for the current checkout. |
| `--reference-bundle REFERENCE_ZIP` | Compare against a complete State or Result, even on a machine without the target repository. |
| `--force` | Lift this validation's resource limits, including reference reading. |
| `--json` | Return inspection details, scope, binding match, observation time and `not_checked`. |

```bash
patchharbor validate ./task.zip --reference-bundle ./state.zip
patchharbor validate ./task.zip --repository ~/src/example --json
```

<a id="cmd-execute"></a>
#### `patchharbor execute`

**Usage** `patchharbor execute [TASK_ZIP] [--dry-run] [--timeout SECONDS] [--output-dir DIRECTORY] [--force] [--json]`

An explicit Task targets the registered repository named by its manifest,
**even when you run the command in another checkout**. Without `TASK_ZIP` the
current directory selects a registered repository. PatchHarbor looks in that
repository's Exchange for the newest eligible Task by nanosecond modification
time, breaking ties by normalized filename. There is no global fallback.

PatchHarbor checks paths, integrity, binding, replay and locks before writing
payloads and starting the entrypoint. The script decides which tests, commits
or pushes to perform. A failure does not roll back earlier writes or commits.
Once the repository is resolved, Execute attempts to publish a Result even
on failure or dry run.

| Option | Effect |
| --- | --- |
| `--dry-run` | Check admission without writing payloads, starting the script, consuming a replay attempt or archiving files. A Result can still be created. |
| `--timeout SECONDS` | Set a finite positive entrypoint time limit. Fractions are allowed. The default is 10,800 seconds (three hours). Verification and Result publication can add time. |
| `--output-dir DIRECTORY` | Override only this Result's destination. It may be created outside registered repositories. Discovery still uses the configured Exchange. |
| `--force` | Lift resource budgets for this manual operation and its Result. All other checks still apply. |
| `--json` | Write the structured completion instead of streaming child output to stdout. Examine the primary outcome, publication and replay persistence separately. |

```bash
patchharbor execute ./task.zip --dry-run
patchharbor execute ./task.zip --timeout 7200 --output-dir ~/results --json
```

The hidden `--automatic` switch is reserved for internal discovery across
registered repositories. It rejects an explicit Task and `--force`. Use the
[watcher](#watcher-operation) for unattended work.

<a id="cmd-apply"></a>
#### `patchharbor apply`

**Usage** `patchharbor apply [TASK_ZIP] [--dry-run] [--timeout SECONDS] [--output-dir DIRECTORY] [--force] [--json]`

Deprecated alias for [`execute`](#cmd-execute). All arguments, options,
defaults and effects above apply. A notice goes to stderr and JSON identifies
the command as `execute`. It accepts only current Tasks. Use `execute` in new code.

```bash
patchharbor apply ./task.zip --dry-run
```


### Watchers and monitoring

<a id="cmd-watcher"></a>
#### `patchharbor watcher`

**Usage** `patchharbor watcher COMMAND`

Open `patchharbor watcher --help` to discover foreground polling. The group
requires a subcommand. Use the separate `patchharbor-watcher` launcher for
native filesystem events.

<a id="cmd-watcher-poll"></a>
#### `patchharbor watcher poll`

**Usage** `patchharbor watcher poll [-i SECONDS | --interval SECONDS | --poll-interval SECONDS]`

Check all configured Exchanges immediately, then wait between completed checks.
This foreground command requires a full installation. Checks never overlap.
Use it when notifications are unreliable, for example on CIFS.

| Option | Effect |
| --- | --- |
| `-i`, `--interval`, `--poll-interval` | Three equivalent spellings for a finite positive delay in seconds. Default 4. Fractions are allowed. |

```bash
patchharbor watcher poll --interval 2.5
```

<a id="cmd-standalone"></a>
#### `patchharbor-watcher`

**Usage** `patchharbor-watcher [--install-systemd-user-unit]`

With no arguments, listen for native events across the user's registered
Exchanges and request automatic execution after five quiet seconds. One
physical Exchange shared by several repositories is scanned once. See
[watcher operation](#watcher-operation) for service and shutdown instructions.

| Option | Effect |
| --- | --- |
| `--install-systemd-user-unit` | Linux only. Write the event-mode user unit and print its path. Does not enable or start it. Cannot be combined with `poll`. |

```bash
patchharbor-watcher
```

<a id="cmd-standalone-poll"></a>
#### `patchharbor-watcher poll`

**Usage** `patchharbor-watcher poll [-i SECONDS | --interval SECONDS | --poll-interval SECONDS]`

Launch the [same foreground polling loop](#cmd-watcher-poll) directly. The
first check is immediate. The three interval spellings have the same default
of four seconds and accept the same positive fractional values. Run one of
these launchers at a time.

```bash
patchharbor-watcher poll -i 6
```

<a id="cmd-monitor"></a>
#### `patchharbor monitor`

**Usage** `patchharbor monitor [--repo SELECTOR] [--exchange DIRECTORY] [--view VIEW] [--archive] [--match TEXT] [--artifact-match TEXT] [--interval SECONDS] [--query-timeout SECONDS] [--once] [--json]`

Open a read-only terminal viewer or request a snapshot. Observation never
starts a watcher, executes a Task or reserves an attempt. See the
[keyboard guide](#monitor-keys) for interactive use.

| Option | Effect |
| --- | --- |
| `--repo SELECTOR` | Limit observation to one full registered UUID or physical repository root path. |
| `--exchange DIRECTORY` | Keep repositories configured for this exact Exchange directory. |
| `--view VIEW` | Choose the initial screen. The default is `overview`. The table below lists every view. |
| `--archive` | Include the selected repository's configured archive in artifact discovery. |
| `--match TEXT` | Filter the displayed repository list by a case-insensitive substring of its path or ID. |
| `--artifact-match TEXT` | Match a substring of the artifact name, SHA-256, repository ID or run ID. |
| `--interval SECONDS` | Refresh the interactive repository view every 1–3,600 seconds. Default 5. This is separate from the watcher's polling delay. |
| `--query-timeout SECONDS` | Limit an individual query to 0.1–60 seconds. Default 10. Slow or failed sources can appear stale. |
| `--once` | Print one observation and exit. Required without a terminal. |
| `--json` | With `--once`, emit a machine-readable monitor snapshot instead of the terminal display. |

| View | What to look for |
| --- | --- |
| `overview` | Repository registrations, Exchange state and current activity. |
| `exchanges` | Shared directories and their availability. |
| `bundles` | Available artifacts, identities and validation problems. |
| `history` | Recorded runs and attempts for the selected repository. |
| `logs` | Saved log excerpts for a selected State or Result. |
| `live` | Reporting watcher and execution instances. |
| `live-logs` | Recent output from a live instance. |

```bash
patchharbor monitor --view live
patchharbor monitor --repo ~/src/example --view history --archive --once
patchharbor monitor --view bundles --artifact-match greeting --once --json
```


### Runtime and independent scripts

<a id="cmd-runtime"></a>
#### `patchharbor runtime`

**Usage** `patchharbor runtime COMMAND`

Manage a copy of the running Core. Use `patchharbor runtime --help` to see the
[export](#cmd-runtime-export) action.

<a id="cmd-runtime-export"></a>
#### `patchharbor runtime export`

**Usage** `patchharbor runtime export --output-dir DIRECTORY [--json]`

Export this installation's verified Core-PYZ without a download or a second
installation. If the canonical bytes cannot be reconstructed, for example in
a modified source tree, export reports the problem. It does not substitute a
nearby ZIP or overwrite different bytes.

| Option | Effect |
| --- | --- |
| `--output-dir DIRECTORY` | Required. Choose an existing output directory. |
| `--json` | Return the actual path, runtime identity, SHA-256 and warnings. On failure check `error.published_path` before retrying. |

```bash
mkdir -p ./runtime
patchharbor runtime export --output-dir ./runtime --json
```

<a id="cmd-fs"></a>
#### `patchharbor fs`

**Usage** `patchharbor fs COMMAND`

The deprecated standalone script family has one action. See
`patchharbor fs --help` or use [Execute](#cmd-execute) for repository work.

<a id="cmd-fs-run"></a>
#### `patchharbor fs run`

**Usage** `patchharbor fs run [PATH] [--timeout SECONDS] [--log]`

Run a trusted marked script or ZIP ScriptBundle in the current directory.
Omit `PATH` to read script or ZIP bytes from stdin. With a directory, the
runner considers regular top-level files, newest first. It selects a sole
valid candidate or asks for a number when several qualify. Blank input or EOF
cancels the selection.

A ScriptBundle writes payloads first, then runs marked scripts in ZIP order.
It stops on the first failure and retains earlier writes. There is no repository
binding, replay record or Result. This path does not accept a Task as a
replacement for Execute.

| Option | Effect |
| --- | --- |
| `--timeout SECONDS` | Limit each script separately. Use a finite positive number, including fractions. Default 10,800 seconds per script. |
| `--log` | Save merged output and run metadata in a temporary log. The diagnostic stream reports the path. |

```bash
patchharbor fs run ./check.sh --timeout 90 --log
```

### Handoff tools

State and Result ZIPs include two reviewed Python helpers in `tools/`. In a
Task they are passive resources under `PATCHHARBOR_META/tools/`. Check the
original ZIP against an independently trusted digest, review the helper and
verify the descriptor in `environment.json` before running code. Examples use
private copies of the helpers. There is no need to extract the whole archive.

#### `pyz_bootstrap.py`

**Usage** `python3 -I -S -B tools/pyz_bootstrap.py REFERENCE [--trusted-source-sha256 HASH] [--prepare-in DIRECTORY] [--force]`

Assess the embedded runtime in a State or Result ZIP. The default prints
preflight facts as JSON. Full reference validation still happens when a
consumer such as Pack opens the reference.

| Option | Effect |
| --- | --- |
| `-h`, `--help` | Display arguments and exit. |
| `--trusted-source-sha256 HASH` | Compare the full expected SHA-256 of the original reference ZIP. Required to prepare a runtime. |
| `--prepare-in DIRECTORY` | Create a new private directory under an existing parent. Copy and verify the embedded PYZ and return its path and command prefix. Existing destinations are refused. |
| `--force` | Lift only the helper's size and count limits. The trust and integrity checks still run. |

```bash
python3 -I -S -B tools/pyz_bootstrap.py ./state.zip \
  --trusted-source-sha256 "$trusted_sha256" --prepare-in ./private-runtime
```

Set `trusted_sha256` from your trusted handoff first. Use the exact returned
path. If the reference has no usable embedded runtime, obtain a matching
trusted release. Do not treat a failed integrity check as permission to run it.

#### `chat_output.py`

**Usage** `python3 -I -S -B tools/chat_output.py [help [TOPIC] | COMMAND --input FILE] [--json]`

Render chat status messages from facts supplied by the caller. The helper
does not send messages or perform the proposed work.

| Command or option | Effect |
| --- | --- |
| `help [TOPIC]` | Default action. Describe all commands or one of `warning`, `stop` and `ready`. With `--json` this includes machine-readable schemas and error codes. |
| `warning` | Render a nonblocking warning with its reason. |
| `stop` | Report a blocker and the missing decision without announcing a download. |
| `ready` | Check the named ZIP and expected hash and render the supplied plan, evidence, changes and delivery status. Native validation is still required. |
| `--input FILE` | Required for rendering. Read UTF-8 JSON from a file, or use `-` for stdin. |
| `--json` | Return structured help, a rendered message or an error. On successful rendering the text is in `result.rendered`. |
| `-h`, `--help` | Show general or command-specific help without rendering. |

```bash
python3 -I -S -B tools/chat_output.py help ready --json
echo '{"code":"NON_BLOCKING_ASSUMPTION","explanation":"Using the current checkout."}' |
  python3 -I -S -B tools/chat_output.py warning --input - --json
```

<a id="automation"></a>
## Automation and troubleshooting

### JSON output

When a command supports `--json`, keep stdout separate from stderr. After
successful argument parsing, Core normally returns one JSON object with
`output_version`, `command`, `success`, `result`, `error` and `process_exit_code`.
Check the process status and schema before reading fields. Usage or output
errors can prevent a complete JSON document.

| Command | Version | Fields to use |
| --- | --- | --- |
| `registry list` | 1 | `result.repositories` with full IDs, paths and registration status |
| `context` | 1 | `result.repo_id`, `base_commit`, `dirty`, `state_fingerprint` and `fingerprint_algorithm` |
| `runtime export` | 1 | `result.path`, `sha256` and `warnings` |
| `bundle` | 2 | `result.state_bundle_path` and `state_bundle_status` |
| `execute`, `apply` | 3 | `result.primary_result`, `result.result_bundle` and `result.attempt_persistence` |
| `inspect` | 4 | `result.package_sha256`, `manifest`, `entrypoint` and `entries` |
| `validate` | 4 | `result.scope`, `binding_matches`, `inspection` and `not_checked` |
| `pack` | 4 | `result.path`, `package_sha256`, `reference_sha256` and `validation` |

`monitor --once --json` uses its own `patchharbor-monitor` document with
`format_version: 2`. Inspect `stale` and `errors` before interpreting a snapshot.
The monitor can return an observation and exit 2 when a query fails.

For Execute, save the completion even on failure. The following Bash example
runs a reviewed Task **once** and keeps the response outside the checkout.

```bash
report=$(mktemp)
status=0
patchharbor execute "$task" --json > "$report" || status=$?
printf 'Process exit %s, report %s\n' "$status" "$report"
```

Read `primary_result.kind` and `entrypoint_exit_code` to identify the script
outcome. Check `result_bundle.status` and its path separately. Then check
`attempt_persistence.status` for a failed replay update. A script can exit 0
before publication or bookkeeping fails. A nonzero script exit can leave the
top-level tool error null. Check `logs/run.json` for the run ID and dry-run flag.

### Exit codes

These are Core's own statuses. An entrypoint may return the same number for
a different reason. The watcher can also exit 1 on setup or operating errors.
Use `patchharbor help troubleshooting` for offline guidance.

| Code | Meaning | Next action |
| --- | --- | --- |
| 0 | Request succeeded | Check the requested operation. A successful dry run has not run the script. |
| 2 | Usage error | Check the exact command's `--help`, required arguments and conflicting options. |
| 3 | No valid script | Check the marker, encoding and interpreter line. |
| 4 | Unreadable or invalid source | Verify the path, file stability, format and integrity. |
| 5 | Interpreter unavailable | Check that the selected shell is installed and reachable. |
| 6 | Payload preparation failed | Inspect target paths, permissions and storage. |
| 7 | Execution or tool I/O error | Read diagnostics and inspect the actual filesystem before retrying. |
| 8 | Repository or registration error | Check registration, local configuration and the Exchange. |
| 9 | State mismatch | Capture the actual state and request a newly bound Task. |
| 10 | Invalid Task or no eligible candidate | Check the selected file, its binding and previous attempts. |
| 11 | Result publication failed | Preserve emergency diagnostics and check the destination. |
| 12 | Repository busy | Let the owner finish. Do not delete locks. |
| 13 | Unsupported repository state | Inspect Git status and the reported unsupported files or operation. |
| 124 | Timeout | Review partial changes and script duration before adjusting the limit. |
| 130 | Interrupted | Check the last confirmed step and the actual working tree. |

### Recovery

- **No new Task appears.** Check `patchharbor registry list --json` and
  `patchharbor configure show`. Confirm the mount, filename suffix, permissions
  and target checkout. For unreliable notifications choose [polling](#cmd-watcher-poll).
- **Task refused after an edit or upgrade.** Compare `patchharbor context --json`
  with the inspected manifest. A different state or product version requires
  a fresh State and a matching Task. Renaming a ZIP or using `--force` cannot
  change its binding.
- **Execution failed.** Check the Result, `git status` and `git log -1`.
  Preserve completed work. Pass the actual Result back for correction.
  Never erase replay records to make a Task eligible.
- **Result missing.** Preserve any printed emergency path, `run.json`, logs
  and `verification.json`. Resolve the cause and capture a fresh State.
  A new State cannot retroactively prove execution.
- **A scan looks stale.** The SQLite cache stores classification facts after
  hashing the current bytes. It never authorizes replay. Unavailable cache
  data triggers normal classification. Check the Exchange itself and use
  `patchharbor help cache` for details.

## Development and integration

The [development index](docs/development/README.md) contains specifications,
architecture, plans, testing and release procedures. The
[Python API contract](docs/development/python-api.md) describes integrations.
The generated `CHAT_INSTRUCTIONS.md` inside each reference bundle is the handoff
contract for that particular repository state; its source template is maintained
under `docs/development/templates`.

Licensed under the [MIT License](LICENSE).
