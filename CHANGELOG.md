# Changelog

All notable changes to the `personal` plugin are recorded here. This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.16.2] - 2026-12-06

### Changed
- `uiuc-icrn`: explicitly require headless-first operation—prefer direct JupyterHub API checks/spawns and background terminals, and use a headless browser rather than opening a visible Chrome window whenever browser sign-in is needed while the user is on the Mac.

## [0.16.1] - 2026-12-06

### Fixed
- `ipe-migration`: render numbered thread items as nested Markdown bullets (`- **3.** ...`) instead of bare `3.` ordered-list items, which CommonMark collapses into the parent `- Codex` line whenever a nested list doesn't start at `1.`.

## [0.16.0] - 2026-12-06

### Added
- **`ipe-migration`**: discovers and imports prior conversation threads for the current project across Claude Code, Codex, Cursor, and Antigravity.
  - **Discovery:** `scripts/migrate_conv.py scan` lists only IDEs with matching threads, sorted most recent to least recent with ties broken by largest size, using a single global numbering (`1`, `1, 3`, `5-10`, `all`) and filtering out Codex subagent/exec noise.
  - **Antigravity import:** creates clean thread(s) inside `$ANTIGRAVITY_PROJECT_ID` with original thread titles, extracted Markdown transcripts, project `memory/` files, and recent-exchange recaps, then deletes the temporary import chat (`--delete-self`) so migration chatter never pollutes context.
  - **CLI harness transfers:** wraps `smigrate` (`xhluca/session-migrate`) for native scrollable transfers across Claude Code, Codex, and Cursor (preserving Codex thread titles in `session_index.jsonl`), and exports Antigravity's documented `transcript.jsonl` to Claude/Codex.

## [0.15.2] - 2026-11-28

### Changed
- `blog-about`: the site guide notes the caption width cap (`min(75%, 70ch)`, about 85 characters a line).

## [0.15.1] - 2026-11-28

### Changed
- `blog-about`: the site guide notes the new figure height cap (`min(30rem, 70vh)`), which keeps wide charts at full width and shrinks square or tall figures in proportion.

## [0.15.0] - 2026-11-28

### Added
- **`blog-about`**: writes a blog post about one of Aryan's papers for aryan-cs.github.io, previews it locally, and publishes it on request.
  - **Format:** a five-to-eight-minute narrative lesson for a curious high-school reader. One picture (an analogy or scenario) runs through the whole post, with guiding-question headings, one or two pause-and-predict `<details>` reveals, three to five key numbers, and one to three figures. The prose follows close readings of Anthropic's Alignment Science blog and *Studying AI Welfare Empirically*.
  - **Workflow:** read the whole paper, audit it for internal inconsistencies and for claims about other systems (checked against primary sources such as model configs), plan the one story, draft, render or crop figures, lint, preview, and hand over the list of paper fixes. When asked to publish, it pushes to `master` and checks the Pages deploy.
  - **Site conventions:** question titles, `written_by` set to the model actually writing, `paper_url`/`code_url`/`project_url` printed under the byline, an `excerpt` for the Blog list, a tl;dr box, three topic tags (never "Research"), "the paper" rather than "our paper", and no em dashes.
  - **`scripts/lint_post.py`:** enforces those rules and the read-time budget, flags retired voice markers and body link rows, and prints every number for checking against the paper.

### Removed
- The `check-paper` skill (paper-review checklist and bundled preprint template), retired in favor of a different approach.

## [0.14.0] - 2026-10-09

### Added
- **`setup-agent-mac` smart-lid: a closed lid sleeps once the work is done.** A close-first session used to keep the Mac awake until the lid opened or the battery reached 20%, however long ago the agent finished. The daemon now samples `pmset -g assertions` every 30 s while the lid is closed. Once nothing has needed the Mac awake for five minutes it enters `closed-idle-sleep` and restores `disablesleep 0` and `sleepnow`, at any charge.
  - **What counts as work:** an idle-sleep assertion from any process, powerd's "display is on" (an external display in use), or keyboard/trackpad input. That covers agent turns, the Claude app's keep-awake while a desktop or Remote Control session works, `awake`, and audio.
  - **What doesn't:** powerd's other assertions, Handoff, and display-only wake locks.
  - An unreadable sample counts as busy, and the low-battery cutoff still wins.
  - Configure with `SMART_LID_IDLE_SLEEP_SECONDS` (default 300, 0 disables) and `SMART_LID_ACTIVITY_CHECK_SECONDS`.
  - `lidawake status` gains an `activity=` line naming what is keeping a closed lid awake.
- **Turn-scoped keep-awake for Claude Code and Codex.** The `claude()`/`codex()` wrappers held `caffeinate -dimsu` for the whole session, so an open session that had finished its task looked busy forever. `setup.sh` now registers `scripts/agent-hold.sh` as hooks, merged into the existing files by `scripts/agent-hooks.js` (JavaScript for Automation, so no python3/jq):
  - **Claude Code** (`~/.claude/settings.json`): `UserPromptSubmit` and `PreToolUse` hold `caffeinate -i -w <agent>` (a live hold is reused, so a turn that resumed without a prompt is held from its first tool call), and `Stop`, `StopFailure`, `SessionEnd` and the `idle_prompt` notification release it.
  - **Codex** (`~/.codex/hooks.json`): the same, with `Interrupt` in place of the last two. Codex runs the hooks only once they are approved in `/hooks`.
  - **The hold is tied to its session.** It belongs to the CLI that ran the hook, which is its direct parent: the native binary, or `node` running an npm install. So it can never outlive the session. The hook prints nothing and always exits 0.
  - **Settings files are handled with care.** The merge is atomic and goes through a symlink rather than over it. It keeps the file's permissions, and the backup gets the same ones. It refuses a `hooks` value that isn't an object, and it doesn't rewrite a file it has nothing to change in.
  - **The wrappers drop their whole-session hold.** `setup.sh` falls back to the old wrappers if a settings file can't be updated.
  - `verify.sh` checks the Claude hooks are registered.
- New `tests/test-agent-hold.sh`. It covers:
  - the hook, driven by a stand-in agent process: one hold per agent, released only by its own stop, none while the low-battery flag is set, and an npm (`node`) install recognised;
  - registration: idempotent, keeps the user's other hooks, exact uninstall, leaves an invalid file untouched, writes through a symlink, keeps permissions (backup included), and doesn't rewrite a file with nothing to change;
  - the wrappers `setup.sh` writes, including the fallback.
- `tests/test-smart-lid.sh` gains eight cases covering:
  - the idle window, and work resuming;
  - unknown samples;
  - a late lock, the lid opening, and disabling the feature;
  - the battery cutoff's precedence, and a restart;
  - the assertion parser, against realistic `pmset` output;
  - the live daemon loop, both idle and busy.

### Changed
- **A low-battery recovery no longer re-arms an agent turn's hold.** The turn may have ended in the meantime, and a re-armed hold would then keep a finished session awake. A turn still running re-takes its hold at its next tool call. While the battery latch is held, a world-readable flag (`/var/run/com.aryangupta.smart-lid.low-battery`) stops the hooks taking new holds. Whole-command holds are re-armed as before.
- The idle window counts at most two check intervals per sample, so a forward clock step can't cut it short.
- `tests/test-agent-yes-config.sh` now points `setup.sh` at temporary Claude/Codex settings files. Otherwise running it would have registered hooks in the real ones.
## [0.13.3] - 2026-10-09

### Fixed
- **`setup-agent-mac` smart-lid: a battery reading flickering around the cutoff re-armed keep-awake.** The low-battery latch was released by any sample above the cutoff. So on battery, readings of 20 → 21 → 20 released it at 21%, restored `disablesleep 1` and the `caffeinate` holds, and tripped again at the next periodic check, up to a minute later.
  - **The fix:** on battery, a `low-battery-sleep` latch now needs the charge to clear the cutoff by a recovery margin. That margin is `SMART_LID_RECOVERY_MARGIN_PERCENT`, default 5, so release happens above 25%; 0 restores the old behavior.
  - **AC power** still releases the latch at any charge.
  - **The lid-event fast path** uses the same rule.
  - **Entering the latch is unchanged.**
  - **`battery-unavailable-sleep`,** a telemetry failure rather than a low charge, still releases as soon as a reading is above the cutoff.
  - **Validation:** the margin is checked like the other settings, and the cutoff plus the margin may not exceed 100.
- `tests/test-smart-lid.sh` gains the flicker case and these release rules: AC at any charge, a margin of 0, the lid-event fast path, entry unchanged, and the unavailable latch. It also checks validation of the margin. The flicker case fails against the previous daemon.

## [0.13.2] - 2026-10-09

### Fixed
- **`install-smart-lid.sh` could not upgrade over a running daemon.** Every `install` on a machine that already had the service loaded failed with `Could not unload the existing smart-lid service.` immediately followed by `line 87: transaction_active: unbound variable`. Two independent bugs, both reachable only on the upgrade path — which is why the first install on a clean machine succeeded and the first upgrade did not.
  - `launchctl bootout` tears the service down **asynchronously** and returns before teardown completes, so the single `service_loaded` check on the next line saw the service still present and aborted a healthy upgrade. The startup path already polls (`until service_running`) for precisely this reason; teardown now polls the same way. Confirmed on a real machine: the daemon was in fact already gone and its own exit trap had restored `SleepDisabled=0`, while the installer was reporting failure.
  - `rollback_install()` runs from the `EXIT` trap, which fires only after `install_daemon()` has returned — at which point its `local` bookkeeping variables are out of scope, so `set -u` killed the trap on its first reference. The rollback therefore never ran: it neither restored the service nor removed the transaction's temp files, orphaning `.new.<pid>` and `.backup.<pid>` copies in `/usr/local/libexec` and `/Library/LaunchDaemons`. That state is now script-scope.
- **`simulate` signalled real `caffeinate` processes on the host.** The subcommand documents itself as a test/debug path that refuses to make real power changes, and gates `apply_power_state` behind `SMART_LID_SIMULATION_APPLY` accordingly — but the `caffeinate` release added alongside the lid-open guard was called straight out of `enforce_low_battery_sleep` with no such gate. So a plain `./smart-lid-daemon.sh simulate` fed a single below-cutoff sample used the real `pgrep`/`kill` and TERMed **every** `caffeinate` on the machine, silently dropping the keep-awake holds of unrelated agent sessions. Found the direct way: it happened while verifying an install, taking the system-wide assertion count to zero. `simulate` now defaults `RELEASE_CAFFEINATE` to `0` and requires an explicit `SMART_LID_RELEASE_CAFFEINATE=1`; the simulated *policy* is still reported in full, only the host-visible side effect is suppressed. The suite never caught it because every caffeinate case injects mock `pgrep`/`kill` binaries. The `run` path is unaffected — signalling at a real cutoff is the intended behavior there.
- **The rollback had the same race.** It bootstrapped the previous service straight after `bootout`; launchd refuses a label that is still loaded, the failure was swallowed, and once the teardown landed no service was loaded at all. Upgrade, rollback, and uninstall now share one poll-until-unloaded step. If the service will not unload, rollback warns and leaves its files in place (as uninstall already refused to delete a loaded job's files) rather than deleting them; a failed restart of the previous service is reported instead of ignored; and HUP/INT/TERM are ignored while the rollback runs so a Ctrl-C cannot abort it halfway.
- `tests/test-smart-lid.sh` gains four cases. The existing lifecycle fake unloaded synchronously inside `bootout`, so it could not surface either installer bug; the new fake models launchd's deferred teardown. Every new case was verified to fail against the unfixed code — the two installer ones reproducing the exact error pair observed on the machine, and the `simulate` one showing `-TERM 4242` / `-TERM 4243` reaching the kill log when they should not. The asynchronous `launchctl` fake now also refuses to bootstrap a label that is still loaded, as launchd does, and can model a service that never reaches a running state; the rollback case fails against the previous installer.

## [0.13.1] - 2026-10-08

### Fixed
- **`setup-agent-mac` smart-lid: the low-battery cutoff put the Mac to sleep in the middle of use.** The lid-open guard from [#9](https://github.com/aryan-cs/skill-marketplace/issues/9) took the closed-lid response along with it, so a Mac being used on battery called `pmset sleepnow` the moment it reached 20%. Handing sleep back to macOS (`disablesleep 0` plus the `caffeinate` release) was all that #9 needed; the forced sleep is now requested only when the lid is closed. An open-lid Mac keeps working and sleeps normally on idle or when the lid closes, and macOS's own critical-battery handling applies because `disablesleep` is no longer pinned. `battery-unavailable-sleep` follows the same rule.
- **Reopening the lid at low battery re-armed keep-awake, then slept again about a minute later.** A lid transition replaced the `low-battery-sleep` latch with `unlocked-open` (`disablesleep 1`), and the next periodic battery check tripped the cutoff again. The latch is now checked before lid transitions: opening the lid keeps it without forcing sleep, closing it requests sleep at once, and it is still released only by AC power or recovery above the cutoff. A lid event samples the battery first, so plugging in and then closing the lid still starts a close-first session (or, after a lock, sleeps) instead of sleeping on a stale reading.
- **A latched safety state forked `pmset -g batt` every 0.1 s.** With the lid open the latch can now last as long as the remaining battery, so it samples on the retry cadence (about every five seconds) instead.
- **`battery-unavailable-sleep` now releases the `caffeinate` holds too.** Only the low-battery entry did; that went unnoticed while the state always forced `sleepnow`, but with the lid open the wrappers' holds would otherwise keep the Mac awake.
- **A second cutoff in one daemon lifetime could hold the Mac awake for good.** Holds restored on recovery run as `caffeinate -dimsu -w PID` children of the daemon, so releasing them again recorded the daemon as the session, and the next recovery ran `caffeinate -w <daemon>`, which never exits. The release now records a hold's `-w` target when it has one, reading only caffeinate's own options so a wrapped `claude -w NAME` is not mistaken for one.
- A transient lid/lock sensor failure dropped the battery latch without resetting the sampling cadence, so the Mac could be held awake for up to a minute at low battery once the sensors returned. It now re-samples immediately.
- `tests/test-smart-lid.sh`: the cases that asserted `sleepnow=1` for an open lid now assert the opposite, plus new cases for the latch surviving lid events, lid events sampling first (plug in then close, closed+locked together, lock-first, still low), the latched sampling cadence, the `-w` target on re-release, the release on telemetry failure, and an applied-`pmset` run with the lid open that must never log `sleepnow`.

## [0.13.0] - 2026-09-04

### Added
- **`uiuc-icrn` skill** — operates a privately configured UIUC/NCSA ICRN VS Code and GPU instance from browser sign-in and restart through background Jupyter terminal commands, files, persistent jobs, GPU inspection, recovery, and exact-window screenshots. It mirrors the active local project beneath a configured remote sandbox, reuses an existing directory or creates it once, keeps a task-scoped terminal alive only while useful, closes only a launcher-owned Chrome window whose ICRN flow it has proven, and restarts expired 24-hour instances as needed.
- The public distribution is deliberately deployment-neutral: it ships an owner-only JSON configuration loader and placeholder template rather than an identity, host, permalink, home path, Chrome profile, allocation identifier, or credential. The Jupyter token remains in a separate owner-only file and is never placed in configuration, argv, URLs, logs, screenshots, or chat.

## [0.12.2] - 2026-09-01

### Changed
- **Codex-side `claude` skill icon** — the mirror now ships and installs the supplied Claude mark for both small and large Codex skill surfaces.

## [0.12.1] - 2026-09-01

### Fixed
- **Codex-side `claude` skill discoverability** — the mirror installer now installs `agents/openai.yaml` alongside `SKILL.md` and the wrapper, giving Codex the UI-facing name, description, and starter prompt it needs to present Claude in the Skills page.

## [0.12.0] - 2026-08-30

### Added
- **`codex` skill** — lets Claude use OpenAI Codex as an autonomous peer rather than a tool: delegate a self-contained task, argue a design across multiple turns, or fan out parallel sub-agents via `ay codex`. It never prompts for a model or reasoning effort, so it works while nobody is at the keyboard. Everything runs through `scripts/codex-run.sh` (read-only by default, `--write` to allow edits, `--resume <THREAD_ID>` to continue an exact conversation, `--dir` to target another path); the answer goes to stdout and the thread id to stderr.
- **Model choice is a rule, not a constant.** The wrapper passes no `-m`/`-c`, so Codex inherits `~/.codex/config.toml` and a stronger model is adopted by editing that config with nothing to change in the skill. A hardcoded name was the first draft and was wrong for a measurable reason: the upstream skill this replaces shipped a "complete" model list that already omitted `gpt-5.6-pro`. The skill instead documents the two rejection errors, which mean opposite things — `requires a newer version of Codex` means the **CLI** is stale (upgrade, retry the *same* model) while `not supported when using Codex with a ChatGPT account` means it is unlicensed (step down one). Reading the first as "model unavailable" silently pins you to a weaker model forever.
- **`codex-side/` — the mirror, so Codex can call Claude.** `bash codex-side/install.sh` drops a `claude` skill into `~/.codex/skills/`, giving Codex the same three modes pointed back at Claude through `claude-run.sh`. It ships outside `skills/` because Claude's plugin system only deploys Claude skills; Codex loads from its own directory and would never see it. The file is named `SKILL.codex.md` in the repo and renamed on install so Claude's skill auto-discovery doesn't try to load a Codex skill. Verified round-trip: Claude → Codex → Claude.
- The wrapper encodes six traps that each fail **silently** — empty output, exit 0, no error — so hitting one costs a turn to diagnose. `codex exec` reads stdin even with a positional prompt and hangs if it is left open (needs `</dev/null`), but `codex exec resume` takes its prompt *through* stdin, so the same redirect discards it and returns exit 0 with nothing. `--approve-for-me` refuses to combine with `--sandbox` (it already implies `workspace-write`), and `--full-auto` no longer exists at all. Thread ids must be parsed anchored on `session id:`, since the temp-file path in stderr contains a uuid that otherwise matches first and resumes the wrong conversation — or a nonexistent one. And macOS still ships bash 3.2, where `"${ARR[@]}"` on an empty array under `set -u` throws `unbound variable`; that one broke the resume path until the `${ARR[@]+...}` guard went in.
- Both skills default to the strongest model at the highest effort. Running at the ceiling is close to free on easy work — cost and latency scale with task difficulty rather than being a flat tax (a trivial prompt returned in ~5s at max effort), so there is no reason to economize by default.

## [0.11.1] - 2026-08-26

### Changed
- **`sunday-inbox` skill** — matches Sunday's durable sparse-Calendar policy: only high-confidence, explicitly timed work or confirmed personal commitments lasting at least 60 minutes may be scheduled automatically; task creation alone never authorizes Calendar time. Before any Calendar write, agents rely on Sunday's host-enforced cross-message task and occurrence identity checks, reuse existing open work, and fail closed to review when duplicate state is incomplete, conflicting, or uncertain.

## [0.11.0] - 2026-08-25

### Added
- **`sunday-inbox` skill** — reviews Sunday-managed Gmail, tracks replies, tasks, deadlines, and scheduling, applies a strict durable-document boundary for `6 Protected`, and files temporary travel records under `7 For Reference`. When the user explicitly asks for a phone update, the skill prefers a direct texting tool and otherwise invokes Sunday's existing fixed-self Messages command through the local agent runner exactly once; recipient data remains in Sunday configuration, message text is passed as data rather than executable AppleScript, and uncertain failures are never retried automatically.

### Fixed
- **`setup-agent-mac`: agent-yes answered every permission prompt with option 1, so Claude Code kept asking the same question forever.** The skill installed the `ay` wrapper but never configured it, and stock agent-yes only knows one move: press Enter. Enter takes whatever the dialog cursor is already on, which is option 1 — `Yes`, just this once — never option 2, `Yes, and don't ask again for X`. Option 1 writes no rule, so the next tool call asks again: one real 9-day session prompted for `arxiv.org` **45 times** before that project's `settings.local.json` finally gained a `WebFetch(domain:arxiv.org)` entry — a rule only option 2 writes, and only a human ever pressed it. Unattended runs were answering "just this once", forever. `setup.sh` now writes `~/.agent-yes.config.yaml` with a `typingRespond` rule that *types* `2` rather than relying on cursor position, plus an `enterExclude` rule that suppresses the stock Enter on the same screens. Both halves were measured in isolation: with `enterExclude` alone and no `typingRespond`, a permission dialog gets nothing typed while the trust prompt still gets its Enter — so the exclude is genuinely honored, and option 2 is deterministic rather than a 60 ms race that happens to be won.
- **A second, narrower failure is documented rather than fixed: agent-yes has no rescan timer.** It looks at the screen only when a chunk of terminal output arrives, so a dialog that is absent from the rendered screen at that moment is never answered, and a CLI waiting on a human emits nothing further to re-trigger it. Measured both ways: with the dialog scrolled off by a repaint delivered in the same write, 35 seconds of silence produced no keystroke at all; with the dialog as the last thing painted — the ordinary case — it still matched inside a single 14 KB coalesced write, at 10 ms. A real hang mode, but not the everyday symptom; taking option 2 shrinks its exposure by leaving far fewer dialogs to miss.
- The rule is scoped by the **text of option 2 together with Claude Code's `3. No, and tell Claude what to do differently` reject line**, never by "a numbered menu is on screen". Option 2 is an arbitrary answer choice on an AskUserQuestion menu and `No, exit` on the trust-this-folder prompt, so a looser rule would answer a real question wrongly or quit the session. Verified against the live binary in a PTY, not against a string: the WebFetch dialog and a Bash dialog whose option 2 wraps across lines both take option 2, the trust prompt still auto-accepts option 1, and an AskUserQuestion menu is left untouched. Two upstream behaviors are documented in `reference.md` because they are easy to get wrong: agent-yes merges maps key by key but **replaces arrays wholesale** (adding an `enter:` key would silently drop all ten of its defaults), and the engine is a compiled binary with `default.config.yaml` embedded, so editing the copy under `node_modules/agent-yes/` does nothing.
- **`setup-agent-mac` smart-lid: the low-battery cutoff never ran with the lid open, so an agent session could still drain to 0%** ([#9](https://github.com/aryan-cs/skill-marketplace/issues/9)). `enforce_low_battery_sleep` returned early unless `prev_closed=1`, but the usual shape of a long agent run is *lid open* on battery — and `unlocked-open` pre-arms `disablesleep 1`, so the machine was held awake all the way down. Reproduced on a real Mac, which drained to empty rather than sleeping, and in simulation: at 3%/2%/1% on battery with the lid open, the daemon reported `disablesleep=1 sleepnow=0` on every sample. The guard now runs in every lid position, keyed on "are we holding the machine awake" rather than on lid state.
- **Clearing `disablesleep` was not sufficient on its own.** The `claude()`/`codex()`/`awake()` wrappers this same skill installs run under `caffeinate -dimsu`, and `-i` holds a `PreventUserIdleSystemSleep` assertion that `pmset` does not override (`-s` is AC-only, so it is `-i` that matters on battery). The daemon contained no reference to `caffeinate`, so those holds survived the cutoff. It now also signals the `caffeinate` processes. This does **not** kill the sessions: `caffeinate CMD` runs `CMD` as its *parent* and re-execs itself as a child, verified by observing the system-wide assertion count fall by one while the wrapped process stayed alive. PIDs are signalled individually and never as a process group, with a test that fails if that ever changes. Opt out with `SMART_LID_RELEASE_CAFFEINATE=0`.

### Changed
- The cutoff is now **20%** (was 10%) and configurable via `SMART_LID_LOW_BATTERY_PERCENT`. 10% leaves little margin to write memory to disk before macOS's own critical-battery handling takes over.
- Safety states are latched and released independently of lid position, and are re-evaluated every cycle rather than on the throttled sampling interval — otherwise a latch taken while closed could not be released once power returned. Phases renamed accordingly: `closed-low-battery-sleep` → `low-battery-sleep`, `closed-battery-unavailable-sleep` → `battery-unavailable-sleep`.
- Returning to AC, or recovering above the cutoff, now releases the latch and restores normal lid behavior without needing another lid event — **including re-arming the `caffeinate` holds** that were released at the cutoff. Without this, a session that survived a low-battery episode spent the rest of its life unable to prevent idle sleep. Each hold is restored with `caffeinate -dimsu -w PID`, which asserts on behalf of the wrapped command and exits when that command does, so sessions that ended in the meantime are skipped rather than leaking an assertion and the restored hold clears itself at session end.
- `setup-agent-mac` `verify.sh` check 2 now also asserts that `~/.agent-yes.config.yaml` carries both option-2 rules, and new `tests/test-agent-yes-config.sh` boots the real `ay` in a PTY against a stand-in CLI that paints captured dialog bytes, asserting the exact keystrokes that come back for four screens. Exact-match on purpose: a duplicate keystroke would land in the prompt box as a stray message, so "typed it twice" fails too. The negative control — the same screens with the config removed — types Enter, which is the bug.
- `tests/test-smart-lid.sh` grew from 18 to 27 cases, adding: the lid-open guard, AC exclusion at any charge, latch release on recovery, the `caffeinate` release (including the never-signal-a-process-group rule and the opt-out), the re-arm on recovery and the fact that nothing is re-armed when nothing was released, and two live `caffeinate` tests — one asserting the assertion drops while the wrapped command survives, one walking the full drop → restore → session-exit cycle and checking the restored hold does not leak.

## [0.10.0] - 2026-07-28

### Changed
- **`setup-claude-code` is now `setup-agent-mac`** — folder, frontmatter `name`, and therefore the `/personal:` command. The skill had outgrown the name: it configures Codex alongside Claude Code, and a growing share of what it does is machine-level macOS work (idle sleep, clamshell behavior, crash alerts) rather than configuring one CLI. The staged helper payload moved from `~/.local/share/setup-claude-code` to `~/.local/share/setup-agent-mac`; re-running `setup.sh` stages the helpers at the new path and rewrites the shell blocks to match. An already-installed smart-lid LaunchDaemon keeps running throughout, because it executes its own copy under `/usr/local/libexec` rather than the staged one, and `CC_SMART_LID_HOME` is still honored as an override for machines pinned to the old location. The old directory is left in place rather than deleted.

### Added
- `setup-agent-mac` can suppress the macOS "*app* quit unexpectedly" crash dialog, via a new `crashdialogs off|on|status` shell command backed by `scripts/disable-crash-dialogs.sh`. The dialogs are a side effect of agent tooling: Codex/Claude Code plugins shell out to headless Chrome for PDF rendering and browser automation, those launches abort during startup (`ChromeMain` → `TransformProcessType` → `_RegisterApplication` → `abort()`), and every abort raises a modal alert — often five or ten in a row. The browser actually in use is a separate long-lived process and is untouched, so the alerts carry no information. Opt-in and **not** applied by `setup.sh`, on the same footing as `lidawake smart-on`: it needs sudo, it silences crash alerts for *every* app, and it stops `.ips` crash reports from being written.
- Worked around and documented a macOS 26.x regression: `defaults write com.apple.CrashReporter DialogType none` — the fix every guide recommends — is **silently ignored** on 26.5 (build 25F84). Established by controlled test crashes, not assumption: the key reads back as `none` from both the user and `-currentHost` domains, `ReportCrash` still carries the `DialogType` key and the `none` value in its string table, and no MDM profile overrides it, yet the dialog still appears. The mechanism that works is `launchctl disable gui/<uid>/com.apple.ReportCrash`, which disables the per-user agent that presents the alert and persists across reboots. SIP does not block it — SIP protects the LaunchAgent plist, not launchd's disabled database. The script resolves the target uid from `SUDO_UID` (the domain belongs to the user, not root), drops back to the user with `sudo -u` to set the legacy preference for machines on older macOS where it *is* sufficient, and then re-reads `print-disabled` and fails loudly if nothing changed — the precise failure mode that made `DialogType` look like it had worked.
- `setup-agent-mac` `tests/test-crash-dialogs.sh` — deterministic coverage with `launchctl`/`defaults` stubbed, so the real launchd database and preference domain are never touched: off/on/status, idempotent re-runs, a stale agent that is already gone, the root guard (exit 77) with `status` still usable unprivileged, usage errors (exit 64), unreadable launchd state reported as `unknown`, and a `launchctl disable` that silently no-ops being reported as a failure rather than a success.
- `setup-agent-mac` `verify.sh` check 3 now also requires the crash-dialog helper and the `crashdialogs` shell function, and prints the live suppression state. It deliberately does not fail on that state — suppression is opt-in, so either setting is correct.

## [0.9.0] - 2026-07-28

### Added
- `setup-claude-code` smart-lid mode now has a last-resort battery cutoff: while the lid is closed, it checks battery about once per minute (and immediately on lid close); when the Mac is drawing from battery power at 10% or less, it restores `disablesleep 0` and requests immediate system sleep. Open-lid and AC-powered sessions are unaffected, while three consecutive unreadable battery samples conservatively restore sleep. `lidawake status` now reports power source, battery percentage, and the cutoff, and the deterministic suite covers threshold, AC/open-lid exclusions, real `pmset -g batt` parsing, telemetry failure, and the full daemon-to-`pmset sleepnow` path.

## [0.8.0] - 2026-07-28

### Changed
- `setup-claude-code` now launches every interactive session on **full ultracode effort with auto mode on**, keeping the model on the **latest Opus** (`claude-opus-5` today, and it rolls forward on its own). The `claude-code defaults` block keeps the track-latest `ANTHROPIC_MODEL="opus"` alias rather than pinning an exact id, so a new Opus release is picked up with no edit and no re-run (`CLAUDE_CODE_EFFORT_LEVEL="xhigh"` is unchanged — it remains the env-expressible effort *floor* for `command claude` and subagents), and the `agent-yes` `claude()` wrapper now passes `--effort ultracode --permission-mode auto` on all four of its branches. Auto mode, like effort-`ultracode`, is session-scoped with no input env var, so a per-launch flag is the only way to persist it; both stay overridable by passing your own flag (last wins) or bypassing with `command claude`. Re-running `setup.sh` upgrades an existing profile in place — the marker blocks are replaced, not duplicated.

### Added
- `setup-claude-code` `verify.sh` grew two checks: that the `claude()` wrapper actually carries `--effort ultracode --permission-mode auto`, and a live probe that launches with those flags and confirms the model reports ultracode is on. The latter makes the load-bearing "`ultracode` works as a flag but silently degrades to medium as an env var" claim tested rather than asserted (re-confirmed on Claude Code 2.1.220). The model-resolution check stays deliberately family-level — pinning an exact version there would turn the next Opus release into a spurious FAIL — and now prints the exact id the alias resolved to so version drift stays visible.
- `setup-claude-code` `check-policy.sh` warns when the org allowlist names Opus only as specific versions rather than the bare `opus` alias, in which case the alias may not carry forward and an exact id is the fallback.
- `setup-claude-code` reference.md documents auto mode: the full `--permission-mode` set, `claude auto-mode config|defaults|reset`, why the wrapper flag is used over `permissions.defaultMode` in settings.json, and that auto mode and agent-yes are independent layers (fewer prompts vs. auto-answered prompts) — both trust decisions, and both bypassed by `command claude`.

## [0.7.1] - 2026-07-23

### Fixed
- `setup-claude-code` reference.md: synced the illustrative `lidawake` keep-awake block with the shipped `setup.sh`, which now bakes the resolved absolute installer path (`local sl=…`) instead of a runtime `${CC_SMART_LID_HOME:-…}` lookup a fresh shell wouldn't have.

## [0.7.0] - 2026-07-23

### Added
- `setup-claude-code` now provides an order-aware macOS smart-lid mode. `lidawake smart-on` installs a reversible root LaunchDaemon that observes `IOConsoleLocked` and `AppleClamshellState`: closing the lid first keeps agents running even if macOS subsequently locks the display, while explicitly locking with Touch ID/power before closing restores normal sleep and requests it immediately. It fails safe on missing or ambiguous sensor state, exposes `lidawake status` and `smart-off`, and includes deterministic state-machine, restart, and isolated installer tests. The legacy unconditional `lidawake on|off` toggle remains available. Hardened before merge: install-time throttle-race poll, tested rollback fail-safe, deterministic installer path, and a root guard on `simulate`.

## [0.6.2] - 2026-07-21

### Changed
- `check-paper` writing check B3 now requires paper titles to be short, catchy, and to the point while remaining specific, accurate, and non-overclaiming. It flags filler, stacked qualifiers, unnecessary subtitles, and scope details that belong in the abstract.

## [0.6.1] - 2026-07-17

### Changed
- `check-paper` bundled preprint template: stripped the template-y decorations for a clean, published-looking title block in the spirit of "Attention Is All You Need" — removed the "A Preprint" label (both under the title and in the running header), the auto `\today` date, and the green ORCID logo icon (the author name still hyperlinks to ORCID). Dropped the now-unused `orcid.pdf` asset. (Keywords line and the University of Illinois Urbana-Champaign affiliation were set in 0.6.0.)

## [0.6.0] - 2026-07-17

### Added
- `check-paper` bundles a ready-to-use, prefilled **arXiv/NeurIPS-style preprint template** in `template/` (MIT-licensed arxiv-style — `template.tex`, `arxiv.sty`, `orcid.pdf`, `references.bib`, license). Prefilled single author Aryan Gupta with ORCID `0009-0005-1413-3773` linked via the green iD and email `aryan.cs.app@gmail.com`; "A Preprint" header, no line numbers, no anonymity, `hidelinks` for a clean look. Verified to compile with `tectonic`. Wired into check A1 and a "Starting a new paper" section.
- Writing checks **B8** (no em dashes) and **B9** (reads human, not AI — no inflated diction, mechanical structure, hedged filler, or spurious "nuanced" context-window details a real author wouldn't include), plus `scripts/check-ai-tells.sh` to locate em dashes and high-signal AI-tell words/phrases, and a "senior-researcher voice" section in `reference.md`.

## [0.5.1] - 2026-07-17

### Added
- `check-paper` reference: a "Preprints and the NeurIPS style modes" section — documents that the NeurIPS style file defaults to *submission* mode (line numbers, "Anonymous Author(s)", and the "Submitted to … Do not distribute." footer), that `\usepackage[preprint]{neurips_2025}` strips all three for arXiv, and points to the community `arxiv-style` (kourgeorge/arxiv-style) and bioRxiv fork for a standalone NeurIPS-looking preprint.

## [0.5.0] - 2026-07-17

### Added
- `check-paper` skill — a model/tool-agnostic paper-review checklist grouped as: structure & venue compliance (correct *unmodified* template, anonymization for double-blind review, required sections, resolved cross-references), writing (narrative prose, results-first abstract in the "Attention Is All You Need" shape, explicit contributions, claims-match-evidence, consistent notation/terminology), citations (completeness + a semantic hand-check, plus `scripts/check-citations.sh` for undefined/unused/duplicate LaTeX+BibTeX keys), rigor & reproducibility (baselines/ablations/error bars/seeds/compute, math & notation, limitations/ethics), and visuals (Turbo colormap, semantic color, matched fonts, ~20px table whitespace, paragraph alignment, no label overlap, legibility). `reference.md` includes a compare/contrast table of premier ML venue templates (NeurIPS, ICML, ICLR, CVPR/ICCV, ACL, AAAI, JMLR/TMLR, IEEE, Typst) with current links, the abstract template, and the visual recipes.

## [0.4.0] - 2026-07-17

### Changed
- `setup-claude-code` now defaults the interactive `claude` wrapper to **full ultracode** (`--effort ultracode` = xhigh effort + standing workflow orchestration) instead of plain xhigh. `CLAUDE_CODE_EFFORT_LEVEL=xhigh` stays as the effort floor for `command claude` and subagents, because — verified empirically — `ultracode` is **not** a valid `CLAUDE_CODE_EFFORT_LEVEL` value: the effort parser only aliases `med→medium`, so `CLAUDE_CODE_EFFORT_LEVEL=ultracode` silently drops to *medium* (same reasoning-token volume as medium). Ultracode is session-scoped by design, so the per-launch `--effort ultracode` flag is the only persistent mechanism; `--effort ultracode` verifiably injects the live "Ultracode is on…" context where the env var and plain xhigh do not. Pass your own `--effort X` to override (last wins); subcommands and duplicate `--effort` are both safe.

## [0.3.1] - 2026-07-17

### Fixed
- `setup-claude-code`: the `agent-yes` wrapper broke `claude` with `env: bun: No such file or directory` because `ay` is a Bun script (`#!/usr/bin/env bun`) but `setup.sh` only installed it via npm and never ensured the Bun runtime. `setup.sh` now installs Bun user-local at `~/.bun` (no sudo), adds a `bun runtime` PATH block, and falls back to `bun install -g agent-yes` when npm is absent (e.g. a machine that only has Codex's bundled `node`, which ships no npm). Downloads now go to a scratch dir removed on exit via a trap, so setup leaves no temp files behind. Documented the Bun dependency in `SKILL.md`/`reference.md` and added a "clean up temp files" step to the skill.

## [0.3.0] - 2026-07-17

### Changed
- Renamed the `setup-cc` skill to `setup-claude-code`. Claude Code does not reserve "claude"/"anthropic" in skill names (verified — it loads as `personal:setup-claude-code`); the abbreviation was only working around this repo's own scaffold rule. Relaxed that rule in `scripts/new-skill.sh` and `docs/authoring-skills.md` so a tool-specific skill can be named for its tool.

## [0.2.0] - 2026-07-16

### Added
- `setup-cc` skill — makes Opus the default model and `xhigh` (the persistent, ultracode-equivalent) effort the default by writing input env vars to the shell profile, overriding a soft org-managed Sonnet/medium pin; installs `agent-yes` with the `claude` auto-approve wrapper; and adds macOS keep-awake helpers (`caffeinate`-wrapped `claude`/`codex`, an `awake` runner, and a `lidawake on|off` toggle over `pmset disablesleep`) so agents survive a closed lid. Ships three tested, idempotent scripts — `scripts/check-policy.sh` (is the org pin overridable?), `scripts/setup.sh` (apply), `scripts/verify.sh` (prove Opus resolves) — plus a `reference.md` with the mechanism and caveats.

## [0.1.0] - 2026-07-15

### Added
- Initial marketplace (`aryan-skills`) and `personal` plugin scaffold.
- `quality-review` example skill — code review by severity, with a reference rubric.
- `scripts/new-skill.sh` to scaffold new skills.
- Authoring guide in `docs/authoring-skills.md`.
