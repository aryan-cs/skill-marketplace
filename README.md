# Personal Skill Marketplace

A personal [plugin marketplace](https://code.claude.com/docs/en/plugin-marketplaces) for building and versioning your own [skills](https://code.claude.com/docs/en/skills). **The repo is the marketplace; git is the versioned history.**

## How it works

This repo is one marketplace (`aryan-skills`) that ships one plugin (`personal`). Every skill you write lives inside that plugin under `plugins/personal/skills/`. You install the plugin once; after that, editing a skill is just a commit + push, and pulling the change is a `/plugin update`.

```
skill-marketplace/
├── .claude-plugin/
│   └── marketplace.json                # the catalog — declares this repo as a marketplace
├── plugins/
│   └── personal/                       # one plugin bundling all your skills
│       ├── .claude-plugin/
│       │   └── plugin.json             # plugin manifest — the version lives here
│       └── skills/
│           └── quality-review/         # each skill is a folder with a SKILL.md
│               ├── SKILL.md            # entrypoint (frontmatter + instructions)
│               └── reference.md        # optional detail, loaded on demand
├── docs/
│   └── authoring-skills.md             # how to write a new skill (with a template)
├── scripts/
│   └── new-skill.sh                    # scaffolds a new skill folder for you
├── CHANGELOG.md
├── LICENSE
└── README.md
```

The `quality-review` skill is a **working example** — keep it, edit it, or delete the folder.

## Skills

Installed skills appear in the `/` menu as `/personal:<name>`, and auto-trigger when a request matches their description.

- **[`blog-about`](plugins/personal/skills/blog-about/)** — turns a research paper into a post on aryan-cs.github.io: a five-to-eight-minute narrative lesson for a curious high-school reader, carried by one picture from start to finish, with pause-and-predict reveals, in the clear and calibrated prose of Anthropic's Alignment Science blog. It audits the paper (and the paper's claims about other systems) before writing, renders the figures, and ships `lint_post.py`, which enforces the house style, the site's front matter (question titles, `written_by`, link fields, three topic tags), and the read-time budget.
- **[`ipe-migration`](plugins/personal/skills/ipe-migration/)** — discovers and imports prior conversation threads for the current project across Claude Code, Codex, Cursor, and Antigravity. Scans local IDE stores, presents a globally numbered tree of only the IDEs with matching threads (most recent first, ties broken by largest size), supports multi-selection (`1, 3, 5-10`, `all`), creates clean project-scoped Antigravity threads with original titles and zero migration-chat context pollution, and wraps `smigrate` for native scrollable transfers across CLI harnesses.
- **[`quality-review`](plugins/personal/skills/quality-review/)** — reviews a code diff or pull request for correctness bugs, security issues, performance problems, and readability, reporting findings by severity with concrete fixes.
- **[`setup-agent-mac`](plugins/personal/skills/setup-agent-mac/)** — bootstraps a Mac for agent work: forces Opus + full ultracode as the default (via shell env vars and a wrapper), installs [agent-yes](https://www.npmjs.com/package/agent-yes) with the auto-approve `claude` wrapper, and adds the macOS helpers long agent runs need — keep-awake, an order-aware smart-lid mode (close first to keep agents running, or lock first and then close to sleep), and opt-in suppression of the "quit unexpectedly" crash dialog that aborting headless browsers spam. Ships tested policy/setup/verification scripts plus deterministic smart-lid and crash-dialog tests.
- **[`codex`](plugins/personal/skills/codex/)** — uses OpenAI Codex as an autonomous peer rather than a tool: delegates self-contained tasks, argues a design across multiple turns via captured thread ids, and fans out parallel sub-agents. Never prompts for a model or reasoning effort, so it works unattended, and inherits the model from `~/.codex/config.toml` instead of hardcoding one. Bundles `codex-side/install.sh`, which installs the mirror image into `~/.codex/skills/` so Codex can call Claude the same way.
- **[`sunday-inbox`](plugins/personal/skills/sunday-inbox/)** — triages Sunday-managed Gmail, tracks replies, tasks, deadlines, and temporary versus permanently protected records, and can send explicitly requested phone updates through the configured Mac's fixed-self Messages fallback when no direct texting tool is available.
- **[`uiuc-icrn`](plugins/personal/skills/uiuc-icrn/)** — operates a privately configured UIUC/NCSA ICRN VS Code and GPU instance end to end: starts or restarts the server, follows the institutional browser flow, runs background Jupyter terminal commands and jobs without visible typing, mirrors the current local project beneath the configured remote sandbox, and captures the exact Chrome window instead of the desktop. The public package contains only placeholders; accounts, hosts, paths, browser profiles, allocation choices, and tokens remain in owner-only local files.

## Install it (once, on any machine)

Inside a Claude Code session:

```
/plugin marketplace add aryan-cs/skill-marketplace
/plugin install personal@aryan-skills
```

`personal@aryan-skills` is `<plugin-name>@<marketplace-name>`. The marketplace name is the `name` field in `marketplace.json` — not the repo name.

Your skills then appear in the `/` menu, namespaced by the plugin: `/personal:quality-review`.

### Install one skill in Codex

Codex can install an individual skill directly from its nested GitHub path. For example, this installs `uiuc-icrn` without importing the rest of the `personal` Claude plugin:

```sh
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo aryan-cs/skill-marketplace \
  --path plugins/personal/skills/uiuc-icrn
```

Restart Codex after installation. Standalone skills appear on Codex's **Skills** page, not its **Plugins** page. To update one, remove its existing installed copy through Codex's skill management UI and run the same installer again; the installer deliberately refuses to overwrite an existing skill.

The `uiuc-icrn` browser helpers require macOS, Chrome, Accessibility access, Screen Recording access, and Swift/Xcode command-line tools. Its background Jupyter terminal is used only after the private configuration described in the skill has been completed.

## Add a new skill

Fastest path — scaffold, then edit:

```
./scripts/new-skill.sh my-new-skill
```

That creates `plugins/personal/skills/my-new-skill/SKILL.md` from a template. Fill in the `description` (it's what makes Claude auto-trigger the skill) and the body. See **[docs/authoring-skills.md](docs/authoring-skills.md)** for the full guide.

Test it locally without publishing:

```
claude --plugin-dir ./plugins/personal
# then, in the session:
/reload-plugins
/personal:my-new-skill
```

## Publish a change

1. **Bump the version** in `plugins/personal/.claude-plugin/plugin.json` (e.g. `0.1.0` → `0.2.0`) and add a line to `CHANGELOG.md`.
2. Commit, tag, and push:
   ```
   git add -A
   git commit -m "Add my-new-skill"
   git tag v0.2.0
   git push && git push --tags
   ```
3. Pull it wherever the plugin is installed:
   ```
   /plugin marketplace update aryan-skills
   /plugin update personal
   /reload-plugins
   ```

> **Why the version bump matters.** `/plugin update` is a **no-op if the version string didn't change**. If you push new skill content but forget to bump `version` in `plugin.json`, installed copies won't update. (Alternatively: delete the `version` line entirely and every commit auto-versions by its git SHA — convenient while iterating heavily, at the cost of clean release numbers. Pick one; don't do both.)

## Versioning model — the rules that bite

- A plugin's version resolves from `plugin.json` → else the marketplace entry → else the git commit SHA. Keep `version` in **one place only** (`plugin.json`). Never also put it in the marketplace entry — `plugin.json` wins silently and can mask it.
- `git tag vX.Y.Z` on each release gives you the human-readable versioned history; `git log` gives per-skill history for free.
- To pin an install to an exact commit/tag, add a `ref` or `sha` to the plugin's `source` object in `marketplace.json` (see the [plugins reference](https://code.claude.com/docs/en/plugins-reference)).

## Notes

- Skills are **auto-discovered** from `skills/<name>/SKILL.md` — you never list them in `plugin.json`.
- The command name comes from the **folder** name (`quality-review/` → `/personal:quality-review`), not the frontmatter `name`. Keep them equal to avoid confusion.
- Keep each `SKILL.md` focused (aim under ~500 lines); push detail into sibling files like `reference.md` and link to them one level deep.
- A skill `name` must be kebab-case, ≤ 64 chars. (Claude Code does **not** reserve `claude`/`anthropic` in skill names — a tool-specific name like `setup-claude-code` is allowed. Prefer naming for the *job* anyway: `setup-agent-mac` was renamed from `setup-claude-code` once it covered Codex and the machine itself, not just one CLI.)
