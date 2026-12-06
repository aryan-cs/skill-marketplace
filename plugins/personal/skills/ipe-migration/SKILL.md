---
name: ipe-migration
description: >-
  Discovers and imports prior conversation threads for the current project
  across IDEs (Claude Code, Codex, Cursor, Antigravity). Scans local IDE
  stores, presents a globally numbered tree of only the IDEs with matching
  threads (most recent first, ties broken by size), lets the user pick one or
  more (e.g., 1, 3, 5-10, all), and imports them cleanly with original thread
  titles and zero migration-chat context pollution. Use when switching between
  IDEs or when the user asks to import, migrate, or continue prior chats from
  another coding agent.
---

# Cross-IDE Conversation Migration (`ipe-migration`)

Use this skill whenever the user wants to import, continue, or migrate one or more conversation threads for a project from another IDE (Claude Code, Codex, Cursor, Antigravity, etc.).

Run everything through the bundled helper script:

```text
${CLAUDE_PLUGIN_ROOT}/skills/ipe-migration/scripts/migrate_conv.py
```

(or resolve `scripts/migrate_conv.py` relative to this `SKILL.md` file).

---

## Step 1: Scan & Present Available Threads

Determine the target project directory (the current workspace CWD, or the project folder the user named).

- When running **inside Antigravity** (importing *into* Antigravity), exclude Antigravity from the scan:
  ```bash
  python3 "<SCRIPT>" scan --cwd "<PROJECT_CWD>" --exclude-ide antigravity
  ```
- When running **inside Claude Code or Codex** (or exporting *out* of Antigravity), exclude the current IDE instead (e.g. `--exclude-ide claude` or `--exclude-ide codex`).

Present the script's output **verbatim** as a clean nested list. Rules:
- **Only show IDEs that have at least one matching thread.** Never show empty IDE sections.
- **Sort order:** most recent to least recent (`mtime` descending), with ties broken by largest to smallest file size (`bytes` descending).
- **Keep the global sequential numbering** (`1.`, `2.`, `3.`, ...) across all listed IDEs so the user can reply with single numbers, lists, ranges, or `all` (e.g. `2`, `1, 3`, `5-10`, `all`).
- Ask the user which thread number(s) they want to import.

---

## Step 2: Import Selected Thread(s)

### A. Importing into Antigravity (Clean-Room, Zero Context Pollution)

Because we do not want the migration dialog polluting the imported thread's context window, **always create brand-new thread(s)** inside the current project (`$ANTIGRAVITY_PROJECT_ID`) and **delete the temporary import chat** (`$ANTIGRAVITY_CONVERSATION_ID`) immediately after creation succeeds:

```bash
python3 "<SCRIPT>" import-antigravity \
  --selection "<USER_SELECTION>" \
  --model pro \
  --delete-self
```

What this does automatically for each selected thread:
1. Extracts the full conversation into a clean Markdown archive under `~/.gemini/antigravity/scratch/imported-transcripts/<project>/`.
2. Gathers any Claude `memory/` files for the project and the most recent substantive exchanges ("where we left off").
3. Calls `ConversationService/CreateConversation` with:
   - `projectId`: `$ANTIGRAVITY_PROJECT_ID` (places each thread directly inside the current project folder in the Projects sidebar),
   - `title`: the exact original thread title (e.g., `Blog`, `Site`),
   - `tags`: `["imported", "from-<ide>", "<project>"]`,
   - a clean initial handoff prompt with zero migration-chat noise.
4. Deletes the temporary import conversation (`--delete-self`) once all new threads are created.

> **Note:** If `$ANTIGRAVITY_PROJECT_ID` is not set (the user started the chat outside a project), remind them to open the project in Antigravity's Projects sidebar first, or ask if they want to proceed under `outside-of-project`. If the user explicitly wants to keep the current import chat open instead of deleting it, omit `--delete-self`.

### B. Importing into Claude Code, Codex, Cursor, or Other CLI Harnesses

For native 1:1 scrollable transfers between CLI harnesses (using `smigrate` / `xhluca/session-migrate`, plus Antigravity `transcript.jsonl` export when moving out of Antigravity):

```bash
python3 "<SCRIPT>" transfer-cli \
  --selection "<USER_SELECTION>" \
  --to <claude|codex|cursor>
```

- **Prerequisite for CLI transfers:** `smigrate` on `PATH` (`uv tool install session-migrate`).
- When transferring into **Codex**, the script automatically writes the original thread title to `~/.codex/session_index.jsonl` so the title is preserved alongside the native rollout JSONL.
- Use `--dry-run` first if the user wants to preview before writing.
