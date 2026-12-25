# Living engineering lessons

Read this before making changes. Add concrete lessons as they are discovered,
link their regression tests, and revise entries when the behavior changes.
README owns usage and release instructions; CHANGELOG owns user-visible history.

## Check the publisher when Homebrew names collide

- **Symptom:** Homebrew found no Orca formula and the short cask name selected Plotly.
- **Cause:** The Brewfile used the product name as a formula token.
- **Prevention:** Check the vendor's install command and keep the fully qualified
  cask in both manifests and the manual instructions.
- **Evidence:** `tests/orca_test.py` checks the Stably tap and cask offline.

## Authentication must stay on the foreground terminal

- **Symptom:** Homebrew cask updates wait for credentials inside captured output
  or time out without a visible prompt.
- **Cause:** Authentication starts inside background or redirected commands.
- **Prevention:** Validate sudo before Homebrew updates in an interactive macOS
  terminal. Let macOS PAM offer Touch ID and password fallback; keep Homebrew
  unprivileged. CI and redirected runs skip upfront authentication. Never collect
  passwords in shell variables, disable password fallback, or change PAM silently.
- **Evidence:** `tests/update_all_test.py` covers authentication order, cached
  credentials, failure, isolation flags, noninteractive runs, and CI.

## Touch ID setup is opt-in and idempotent

- **Symptom:** Repeating setup can turn off working Touch ID.
- **Cause:** `mo touchid` is a toggle, and commented PAM examples are not active
  configuration. A sudo_local rule is ineffective without its sudo include.
- **Prevention:** Check active rules and the include before invoking the helper's explicit
  `mo touchid enable`, not its bare toggle. Use `update-all --setup-touchid` only
  from a terminal; verify setup afterward. The helper
  owns privileged configuration and its password prompt; update-all writes no PAM
  files. Password fallback and hardware availability remain macOS responsibilities.
- **Evidence:** `tests/update_all_test.py` tests active, commented, missing, and
  legacy policies; setup success, cancellation, missing helper, and repeated setup.
- **Documentation:** Lead with this repository's `update-all --setup-touchid`;
  mention external helpers only for prerequisites and troubleshooting.

## Compatibility and release evidence must be reproducible

- **Symptom:** A check passes on a developer's modern Bash but fails on a Mac.
- **Cause:** macOS ships Bash 3.2, and GNU-only tools differ from BSD tools.
- **Prevention:** Run the same check runner on Linux and macOS using `/bin/bash`.
  Add mocked regressions rather than running real installers in CI. Record the
  physical Touch ID verification separately; hosted runners have no sensor.
- **Evidence:** `.github/workflows/ci.yml` and `scripts/check.sh`. Release checks
  validate VERSION, changelog notes, and main ancestry before creating `vX.Y.Z`.
- **Merge gate:** A workflow alone does not block merging. Keep GitHub branch
  protection check names aligned with CI job names; README records the live
  requirements. Repository settings survive code rollback and need separate changes.

## Terminal tests must drain their output

- **Symptom:** A mocked full update hangs even though all commands finish quickly.
- **Cause:** An unread pseudo-terminal fills its small output buffer and blocks
  the foreground process, particularly on macOS.
- **Prevention:** Drain PTY output concurrently and close/reap terminal resources.
- **Evidence:** The full-main authentication-order regression in
  `tests/update_all_test.py` exercises this test harness on both CI platforms.

## Mock the actual dispatcher, not just its plugin executable

- **Symptom:** A broken source guard could escape the package-update sandbox.
- **Cause:** The updater checks for `cargo-install-update` but executes
  `cargo install-update -a`; mocking only the plugin leaves `cargo` reachable.
  Inherited `CARGO_HOME`/`RUSTUP_HOME` can also point outside a temporary HOME.
- **Prevention:** Export mocks for both executable names, isolate toolchain homes,
  and force the failure path in a throwaway script. Use a harmless PATH decoy to
  detect escapes without ever invoking a real installer.
- **Evidence:** `tests/update_all_test.py` verifies unexpected main execution and
  inherited toolchain-home isolation. Both regressions failed safely before the
  fix and passed afterward. Standards and spec reviews independently found this.

## Hardware acceptance is separate from CI

- **Symptom:** Green CI can be mistaken for proof that physical Touch ID works.
- **Cause:** Hosted runners and mocked sudo do not exercise a fingerprint sensor
  or native cancellation/password fallback.
- **Prevention:** Record physical Mac checklist results before merging/releasing
  authentication changes. Report unverified behavior explicitly; user approval to
  run CI is not evidence of a completed hardware check.
- **Evidence:** After initially holding PR #135, the owner confirmed local physical
  Mac testing on 2026-10-19: Touch ID succeeded without a password prompt, and
  release was authorized. Record this as owner-reported evidence; do not infer
  unreported OS/terminal details or individual fallback outcomes. README retains
  the checklist and an authentication-only, no-update test command.

## Shell wrappers that inject credentials must survive caller options

- **Symptom:** The `gh` account wrapper failed every call under `setopt nounset`,
  printed the token under `setopt xtrace`, and used the mapped account even when
  `-R`/`GH_REPO` targeted another repository.
- **Cause:** Functions in `functions.zsh` run with the caller's shell options, and
  the wrapper assumed a default shell and a repository taken from the cwd.
- **Prevention:** Start credential-handling functions with
  `setopt localoptions noxtrace noverbose`, default-expand optional variables
  (`${VAR:-}`), defer to explicit targets the wrapped tool already honours, and
  fail closed (error, exit 1) rather than silently using another identity.
- **Second-round trap:** scanning argv for `-R`/`--repo` also matched free text
  (`--body "--repo"`, `--title "-Rebase"`, arguments after `--`). Stop at `--`,
  skip the values of text-taking flags, guard the map's type before indexing
  (`${(t)MAP} == association*`), and lowercase host names. Never type the loop
  variable as an integer (`local -i`); it breaks the string matching.
- **Evidence:** `tests/gh_wrapper_test.py` covers nounset, xtrace, `-R`/`--repo`,
  `GH_REPO`, flag values and `--`, an unset or scalar map, mixed-case hosts, the
  fail-closed path, the `custom.zsh` mapping, and restored caller options. Each
  round's new cases failed against the previous head (PR #137, two review rounds).
