#!/usr/bin/env python3
"""Cross-IDE conversation discovery, extraction, and migration helper.

Supports:
- Scanning Claude Code, Codex, Cursor, and Antigravity threads for a project CWD.
- Displaying a clean, globally numbered list (omitting IDEs with 0 threads).
- Importing 1 or more selected threads into Antigravity via ConversationService
  (preserving projectId, exact thread title, memory files, and clean Markdown
  transcripts, and optionally deleting the temporary import conversation).
- Native 1:1 scrollable transfers between Claude Code, Codex, Cursor, etc. via
  `smigrate` (xhluca/session-migrate), plus Antigravity -> Claude/Codex export
  via Antigravity's documented `transcript.jsonl`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.request
import uuid
from pathlib import Path
from typing import Any

HOME = Path.home()
DEFAULT_SCAN_FILE = HOME / ".gemini" / "antigravity" / "scratch" / "migrate_conv_last_scan.json"
TRANSCRIPT_ROOT = HOME / ".gemini" / "antigravity" / "scratch" / "imported-transcripts"


def norm_path(p: str) -> str:
    return os.path.realpath(os.path.expanduser(p)).rstrip("/")


def human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024
    return f"{n:.1f} GB"


def human_date(ts: float) -> str:
    return dt.datetime.fromtimestamp(ts).strftime("%b %d")


def safe_slug(name: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", name.strip()).strip("-")
    return slug[:60] or "untitled"


def parse_selection(spec: str, max_idx: int) -> list[int]:
    spec = spec.strip().lower()
    if spec in ("all", "*"):
        return list(range(1, max_idx + 1))
    result: list[int] = []
    seen: set[int] = set()
    for part in re.split(r"[\s,]+", spec):
        if not part:
            continue
        m = re.fullmatch(r"(\d+)-(\d+)", part)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if a > b:
                a, b = b, a
            for i in range(a, b + 1):
                if 1 <= i <= max_idx and i not in seen:
                    seen.add(i)
                    result.append(i)
        elif part.isdigit():
            i = int(part)
            if 1 <= i <= max_idx and i not in seen:
                seen.add(i)
                result.append(i)
        else:
            raise ValueError(f"Invalid selection token: {part!r}")
    return result


# ---------------------------------------------------------------------------
# Scanners
# ---------------------------------------------------------------------------

def _claude_slug(cwd: str) -> str:
    # Claude encodes / and . as -
    return re.sub(r"[/.]", "-", cwd)


def scan_claude(cwd: str) -> list[dict[str, Any]]:
    projects_dir = HOME / ".claude" / "projects"
    if not projects_dir.is_dir():
        return []

    target_slug = _claude_slug(cwd)
    candidate_dirs: list[tuple[Path, bool]] = []
    exact = projects_dir / target_slug
    if exact.is_dir():
        candidate_dirs.append((exact, True))
    else:
        # Fallback: match by folder basename suffix and verify cwd inside jsonl
        base = Path(cwd).name
        for d in projects_dir.iterdir():
            if d.is_dir() and d.name.endswith(base.replace(".", "-")):
                candidate_dirs.append((d, False))

    items: list[dict[str, Any]] = []
    for pdir, is_exact in candidate_dirs:
        mem_dir = pdir / "memory"
        has_memory = mem_dir.is_dir() and any(mem_dir.iterdir())
        for jf in sorted(pdir.glob("*.jsonl"), key=lambda x: x.stat().st_mtime, reverse=True):
            title = None
            first_user = None
            rec_cwd = None
            try:
                with jf.open("r", encoding="utf-8", errors="replace") as f:
                    for line in f:
                        if '"custom-title"' in line or (first_user is None and '"user"' in line) or (not is_exact and rec_cwd is None and '"cwd"' in line):
                            try:
                                d = json.loads(line)
                            except Exception:
                                continue
                            if not rec_cwd and d.get("cwd"):
                                rec_cwd = norm_path(d["cwd"])
                            if d.get("type") == "custom-title":
                                t = d.get("customTitle") or d.get("title")
                                if t:
                                    title = str(t).strip()
                            if first_user is None and d.get("type") == "user":
                                c = d.get("message", {}).get("content", "")
                                if isinstance(c, str) and c.strip() and not c.strip().startswith("<"):
                                    first_user = c.strip().splitlines()[0][:80]
                                elif isinstance(c, list):
                                    for b in c:
                                        if isinstance(b, dict) and b.get("type") == "text":
                                            txt = (b.get("text") or "").strip()
                                            if txt and not txt.startswith("<"):
                                                first_user = txt.splitlines()[0][:80]
                                                break
            except OSError:
                continue

            if not is_exact and rec_cwd and rec_cwd != cwd:
                continue

            st = jf.stat()
            items.append({
                "ide": "Claude",
                "ide_key": "claude",
                "id": jf.stem,
                "short_id": jf.stem[:8],
                "title": title or first_user or jf.stem[:8],
                "path": str(jf),
                "cwd": rec_cwd or cwd,
                "bytes": st.st_size,
                "mtime": st.st_mtime,
                "memory_dir": str(mem_dir) if has_memory else None,
            })
    items.sort(key=lambda x: (int(x["mtime"]), x["bytes"]), reverse=True)
    return items


def _load_codex_index() -> dict[str, str]:
    idx_path = HOME / ".codex" / "session_index.jsonl"
    titles: dict[str, str] = {}
    if not idx_path.is_file():
        return titles
    try:
        with idx_path.open("r", encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                sid = d.get("id")
                name = d.get("thread_name")
                if sid and name:
                    titles[str(sid)] = str(name).strip()
    except OSError:
        pass
    return titles


def scan_codex(cwd: str) -> list[dict[str, Any]]:
    sessions_dir = HOME / ".codex" / "sessions"
    if not sessions_dir.is_dir():
        return []
    titles = _load_codex_index()
    items: list[dict[str, Any]] = []

    for jf in sessions_dir.rglob("*.jsonl"):
        try:
            with jf.open("r", encoding="utf-8", errors="replace") as f:
                first_line = f.readline()
                if not first_line:
                    continue
                meta = json.loads(first_line)
                payload = meta.get("payload", {}) if isinstance(meta, dict) else {}
                rec_cwd = payload.get("cwd")
                if not rec_cwd or norm_path(rec_cwd) != cwd:
                    continue
                # Skip subagent / forked child threads and non-interactive exec runs
                if payload.get("parent_thread_id") or payload.get("source") in ("exec", "subagent"):
                    continue
                sid = payload.get("id") or payload.get("session_id") or jf.stem
                title = titles.get(sid)
                if not title:
                    # Scan first ~80 lines for first substantive user text
                    for _ in range(80):
                        ln = f.readline()
                        if not ln:
                            break
                        if '"user"' not in ln:
                            continue
                        try:
                            d = json.loads(ln)
                        except Exception:
                            continue
                        p = d.get("payload", {})
                        if d.get("type") == "response_item" and p.get("role") == "user":
                            for b in p.get("content", []):
                                if isinstance(b, dict) and b.get("type") in ("input_text", "text"):
                                    txt = (b.get("text") or "").strip()
                                    if txt and not txt.startswith("<") and not txt.startswith("# AGENTS.md"):
                                        title = txt.splitlines()[0][:80]
                                        break
                        if title:
                            break
        except Exception:
            continue

        st = jf.stat()
        items.append({
            "ide": "Codex",
            "ide_key": "codex",
            "id": str(sid),
            "short_id": str(sid)[:8],
            "title": title or str(sid)[:8],
            "path": str(jf),
            "cwd": cwd,
            "bytes": st.st_size,
            "mtime": st.st_mtime,
            "memory_dir": None,
        })

    items.sort(key=lambda x: (int(x["mtime"]), x["bytes"]), reverse=True)
    return items


def scan_cursor(cwd: str) -> list[dict[str, Any]]:
    projects_dir = HOME / ".cursor" / "projects"
    if not projects_dir.is_dir():
        return []
    slug = _claude_slug(cwd).lstrip("-")
    items: list[dict[str, Any]] = []
    for pdir in projects_dir.iterdir():
        if not pdir.is_dir():
            continue
        if pdir.name != slug and not pdir.name.endswith(Path(cwd).name.replace(".", "-")):
            continue
        tdir = pdir / "agent-transcripts"
        if not tdir.is_dir():
            continue
        for jf in sorted(tdir.rglob("*.jsonl"), key=lambda x: x.stat().st_mtime, reverse=True):
            st = jf.stat()
            first_user = None
            try:
                with jf.open("r", encoding="utf-8", errors="replace") as f:
                    for _ in range(30):
                        ln = f.readline()
                        if not ln:
                            break
                        try:
                            d = json.loads(ln)
                        except Exception:
                            continue
                        if d.get("role") == "user":
                            txt = str(d.get("text") or d.get("content") or "").strip()
                            if txt:
                                first_user = txt.splitlines()[0][:80]
                                break
            except OSError:
                continue
            items.append({
                "ide": "Cursor",
                "ide_key": "cursor",
                "id": jf.stem,
                "short_id": jf.stem[:8],
                "title": first_user or jf.stem[:8],
                "path": str(jf),
                "cwd": cwd,
                "bytes": st.st_size,
                "mtime": st.st_mtime,
                "memory_dir": None,
            })
    items.sort(key=lambda x: (int(x["mtime"]), x["bytes"]), reverse=True)
    return items


def _agy_rpc(method: str, body: dict[str, Any]) -> dict[str, Any]:
    addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS")
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN")
    if not addr or not csrf:
        raise RuntimeError("ANTIGRAVITY_LS_ADDRESS / ANTIGRAVITY_CSRF_TOKEN not set in environment")
    req = urllib.request.Request(
        f"http://{addr}/product.v1.ConversationService/{method}",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": csrf,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def scan_antigravity(cwd: str) -> list[dict[str, Any]]:
    project_id = os.environ.get("ANTIGRAVITY_PROJECT_ID", "")
    self_id = os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "")
    if not os.environ.get("ANTIGRAVITY_LS_ADDRESS") or not project_id:
        return []
    try:
        res = _agy_rpc("ListConversations", {"pageSize": 100, "projectId": project_id, "includeArchived": False})
    except Exception:
        return []
    items: list[dict[str, Any]] = []
    for c in res.get("conversations", []):
        cid = c.get("id", "")
        if not cid or cid == self_id:
            continue
        tpath = HOME / ".gemini" / "antigravity" / "brain" / cid / ".system_generated" / "logs" / "transcript.jsonl"
        if not tpath.is_file():
            continue
        st = tpath.stat()
        title = (c.get("annotations", {}).get("title") or c.get("state", {}).get("summary") or cid[:8]).strip()
        items.append({
            "ide": "Antigravity",
            "ide_key": "antigravity",
            "id": cid,
            "short_id": cid[:8],
            "title": title[:80],
            "path": str(tpath),
            "cwd": cwd,
            "bytes": st.st_size,
            "mtime": st.st_mtime,
            "memory_dir": None,
        })
    items.sort(key=lambda x: (int(x["mtime"]), x["bytes"]), reverse=True)
    return items


# ---------------------------------------------------------------------------
# Transcript extractors (clean Markdown for Antigravity handoff)
# ---------------------------------------------------------------------------

def extract_claude_markdown(src: Path, title: str, cwd: str, out_md: Path) -> tuple[int, list[tuple[str, str, str]]]:
    turns: list[tuple[str, str, str]] = []
    with src.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            t = d.get("type")
            if t not in ("user", "assistant"):
                continue
            ts = d.get("timestamp", "")
            content = d.get("message", {}).get("content", "")
            parts: list[str] = []
            if isinstance(content, str):
                txt = content.strip()
                if txt and not txt.startswith("<task-notification>"):
                    parts.append(txt)
            elif isinstance(content, list):
                for b in content:
                    if not isinstance(b, dict):
                        continue
                    bt = b.get("type")
                    if bt == "text":
                        txt = (b.get("text") or "").strip()
                        if txt and not txt.startswith("<task-notification>"):
                            parts.append(txt)
                    elif bt == "image":
                        parts.append("_[Image attached]_")
                    elif bt == "tool_use":
                        name = b.get("name", "tool")
                        inp = b.get("input", {})
                        brief = ""
                        if isinstance(inp, dict):
                            for k in ("file_path", "path", "command", "pattern", "query", "url", "description"):
                                if k in inp and inp[k]:
                                    brief = f": `{str(inp[k])[:100]}`"
                                    break
                        parts.append(f"`[Tool: {name}{brief}]`")
            if parts:
                turns.append((t, ts, "\n\n".join(parts)))
    _write_markdown(out_md, title, "Claude Code", src.stem, cwd, turns)
    return len(turns), turns


def extract_codex_markdown(src: Path, title: str, cwd: str, out_md: Path) -> tuple[int, list[tuple[str, str, str]]]:
    turns: list[tuple[str, str, str]] = []
    with src.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            ts = d.get("timestamp", "")
            if d.get("type") != "response_item":
                continue
            p = d.get("payload", {})
            ptype = p.get("type")
            if ptype == "message":
                role = p.get("role")
                if role not in ("user", "assistant"):
                    continue
                parts: list[str] = []
                for b in p.get("content", []):
                    if isinstance(b, dict) and b.get("type") in ("input_text", "output_text", "text"):
                        txt = (b.get("text") or "").strip()
                        if txt:
                            parts.append(txt)
                if parts:
                    turns.append((role, ts, "\n\n".join(parts)))
            elif ptype == "function_call":
                name = p.get("name", "tool")
                args = str(p.get("arguments", ""))[:100]
                turns.append(("assistant", ts, f"`[Tool: {name}: {args}]`"))
    _write_markdown(out_md, title, "Codex", src.stem, cwd, turns)
    return len(turns), turns


def extract_generic_markdown(src: Path, ide: str, title: str, cwd: str, out_md: Path) -> tuple[int, list[tuple[str, str, str]]]:
    turns: list[tuple[str, str, str]] = []
    with src.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            role = d.get("role")
            if role in ("user", "assistant"):
                txt = str(d.get("text") or d.get("content") or "").strip()
                if txt:
                    turns.append((role, d.get("timestamp", ""), txt))
    _write_markdown(out_md, title, ide, src.stem, cwd, turns)
    return len(turns), turns


def _write_markdown(
    out_md: Path,
    title: str,
    ide_label: str,
    session_id: str,
    cwd: str,
    turns: list[tuple[str, str, str]],
) -> None:
    out_md.parent.mkdir(parents=True, exist_ok=True)
    with out_md.open("w", encoding="utf-8") as out:
        out.write(f"# Imported Thread: {title}\n\n")
        out.write(f"- **Source IDE:** {ide_label}\n")
        out.write(f"- **Source Session ID:** `{session_id}`\n")
        out.write(f"- **Project Directory:** `{cwd}`\n")
        out.write(f"- **Extracted Turns:** {len(turns)}\n\n---\n\n")
        for i, (role, ts, text) in enumerate(turns, 1):
            label = "User" if role == "user" else "Assistant"
            out.write(f"### Turn {i} — {label} ({ts})\n\n{text}\n\n")


def _recent_exchanges_snippet(turns: list[tuple[str, str, str]], max_chars: int = 4000) -> str:
    # Keep only substantive non-tool-only turns near the end
    substantive = [
        (r, ts, txt)
        for (r, ts, txt) in turns
        if not all(ln.strip().startswith("`[Tool:") or not ln.strip() for ln in txt.splitlines())
    ]
    tail = substantive[-8:]
    chunks: list[str] = []
    total = 0
    for r, ts, txt in reversed(tail):
        label = "User" if r == "user" else "Assistant"
        snippet = txt[:900] + ("..." if len(txt) > 900 else "")
        entry = f"**{label}** ({ts[:16]}):\n{snippet}"
        if total + len(entry) > max_chars and chunks:
            break
        chunks.append(entry)
        total += len(entry)
    return "\n\n".join(reversed(chunks))


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def cmd_scan(args: argparse.Namespace) -> int:
    cwd = norm_path(args.cwd or os.getcwd())
    project_name = Path(cwd).name
    exclude = {x.lower() for x in (args.exclude_ide or [])}

    groups: list[tuple[str, list[dict[str, Any]]]] = []
    for key, fn in (
        ("claude", scan_claude),
        ("codex", scan_codex),
        ("cursor", scan_cursor),
        ("antigravity", scan_antigravity),
    ):
        if key in exclude:
            continue
        found = fn(cwd)
        if found:
            groups.append((found[0]["ide"], found))

    flat: list[dict[str, Any]] = []
    idx = 1
    if not groups:
        print(f"No prior IDE conversations found for `{project_name}` ({cwd}).")
        return 0

    print(f"- **{project_name}**")
    for ide_label, items in groups:
        print(f"  - **{ide_label}**")
        for it in items:
            it["index"] = idx
            flat.append(it)
            print(
                f"    - **{idx}.** {it['title']} (`{it['short_id']}` — "
                f"{human_size(it['bytes'])}, {human_date(it['mtime'])})"
            )
            idx += 1

    scan_file = Path(args.scan_file)
    scan_file.parent.mkdir(parents=True, exist_ok=True)
    scan_file.write_text(
        json.dumps({"cwd": cwd, "project_name": project_name, "items": flat}, indent=2),
        encoding="utf-8",
    )
    return 0


def cmd_import_antigravity(args: argparse.Namespace) -> int:
    scan_file = Path(args.scan_file)
    if not scan_file.is_file():
        print(f"Error: scan file not found at {scan_file}. Run `scan` first.", file=sys.stderr)
        return 1
    data = json.loads(scan_file.read_text(encoding="utf-8"))
    items: list[dict[str, Any]] = data["items"]
    cwd: str = data["cwd"]
    project_name: str = data["project_name"]

    indices = parse_selection(args.selection, len(items))
    if not indices:
        print("Error: no valid indices selected.", file=sys.stderr)
        return 1

    project_id = os.environ.get("ANTIGRAVITY_PROJECT_ID", "")
    created: list[dict[str, Any]] = []

    for i in indices:
        it = items[i - 1]
        src = Path(it["path"])
        out_md = TRANSCRIPT_ROOT / project_name / f"{safe_slug(it['title'])}-{it['short_id']}.md"

        if it["ide_key"] == "claude":
            n_turns, turns = extract_claude_markdown(src, it["title"], cwd, out_md)
        elif it["ide_key"] == "codex":
            n_turns, turns = extract_codex_markdown(src, it["title"], cwd, out_md)
        else:
            n_turns, turns = extract_generic_markdown(src, it["ide"], it["title"], cwd, out_md)

        recent = _recent_exchanges_snippet(turns)
        mem_section = ""
        if it.get("memory_dir"):
            mem_files = sorted(p.name for p in Path(it["memory_dir"]).iterdir() if p.is_file())
            if mem_files:
                mem_list = "\n".join(f"  - `{name}`" for name in mem_files)
                mem_section = f"\n- **Project Memory Directory:** `{it['memory_dir']}`\n{mem_list}"

        prompt_text = (
            f"This thread was imported from **{it['ide']}** so we can pick up right where we left off.\n\n"
            f"### Source Metadata\n"
            f"- **Thread Title:** `{it['title']}`\n"
            f"- **Source IDE:** {it['ide']} (`{it['id']}`)\n"
            f"- **Project Directory:** `{cwd}`\n"
            f"- **Extracted Transcript ({n_turns} turns):** `{out_md}`\n"
            f"- **Original Raw File:** `{it['path']}`"
            f"{mem_section}\n\n"
            f"### Most Recent Exchanges (Where We Left Off)\n\n"
            f"{recent}\n\n"
            f"Please read any project memory files (if listed above) and consult `{out_md}` whenever you need earlier context. "
            f"Give a concise 3–5 bullet recap of where we left off and confirm you're ready to continue."
        )

        req_body: dict[str, Any] = {
            "title": it["title"],
            "model": args.model,
            "tags": ["imported", f"from-{it['ide_key']}", project_name],
            "prompt": [{"text": prompt_text}],
        }
        if project_id:
            req_body["projectId"] = project_id

        resp = _agy_rpc("CreateConversation", req_body)
        conv = resp.get("conversation", {})
        created.append({
            "index": i,
            "title": it["title"],
            "source_ide": it["ide"],
            "source_id": it["id"],
            "antigravity_id": conv.get("id"),
            "project_id": conv.get("metadata", {}).get("projectId"),
            "transcript_md": str(out_md),
        })

    print(json.dumps({"created": created}, indent=2))

    if args.delete_self:
        self_id = os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "")
        if self_id and created:
            _agy_rpc("DeleteConversation", {"conversationId": self_id})
    return 0


def cmd_transfer_cli(args: argparse.Namespace) -> int:
    scan_file = Path(args.scan_file)
    if not scan_file.is_file():
        print(f"Error: scan file not found at {scan_file}. Run `scan` first.", file=sys.stderr)
        return 1
    data = json.loads(scan_file.read_text(encoding="utf-8"))
    items: list[dict[str, Any]] = data["items"]
    cwd: str = data["cwd"]

    indices = parse_selection(args.selection, len(items))
    if not indices:
        print("Error: no valid indices selected.", file=sys.stderr)
        return 1

    results = []
    for i in indices:
        it = items[i - 1]
        if it["ide_key"] == "antigravity":
            # Convert documented Antigravity transcript.jsonl -> Claude JSONL, then optionally chain smigrate
            out_id = str(uuid.uuid4())
            claude_dir = HOME / ".claude" / "projects" / _claude_slug(cwd)
            claude_dir.mkdir(parents=True, exist_ok=True)
            claude_file = claude_dir / f"{out_id}.jsonl"
            _convert_agy_transcript_to_claude(Path(it["path"]), claude_file, out_id, cwd, it["title"])
            if args.to == "claude":
                results.append({"index": i, "title": it["title"], "target": "claude", "output": str(claude_file), "session_id": out_id})
            else:
                cmd = ["smigrate", "transfer", out_id, "--from", "claude", "--to", args.to, "--cwd", cwd]
                if args.dry_run:
                    cmd.append("--dry-run")
                proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
                parsed = json.loads(proc.stdout)
                if args.to == "codex" and not args.dry_run and parsed.get("session_id"):
                    _append_codex_title(parsed["session_id"], it["title"])
                results.append({"index": i, "title": it["title"], "target": args.to, "smigrate": parsed})
        else:
            cmd = ["smigrate", "transfer", it["id"], "--from", it["ide_key"], "--to", args.to, "--cwd", cwd]
            if args.dry_run:
                cmd.append("--dry-run")
            proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
            parsed = json.loads(proc.stdout)
            if args.to == "codex" and not args.dry_run and parsed.get("session_id"):
                _append_codex_title(parsed["session_id"], it["title"])
            results.append({"index": i, "title": it["title"], "target": args.to, "smigrate": parsed})

    print(json.dumps({"transferred": results}, indent=2))
    return 0


def _append_codex_title(session_id: str, title: str) -> None:
    idx_path = HOME / ".codex" / "session_index.jsonl"
    if not idx_path.parent.is_dir():
        return
    entry = {
        "id": session_id,
        "thread_name": title,
        "updated_at": dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    with idx_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def _convert_agy_transcript_to_claude(src: Path, dst: Path, session_id: str, cwd: str, title: str) -> None:
    now = dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z")
    parent_uuid = None
    with src.open("r", encoding="utf-8", errors="replace") as fin, dst.open("w", encoding="utf-8") as fout:
        fout.write(json.dumps({"type": "custom-title", "customTitle": title, "sessionId": session_id}) + "\n")
        for line in fin:
            try:
                d = json.loads(line)
            except Exception:
                continue
            role = d.get("role")
            if role not in ("user", "assistant"):
                continue
            text = d.get("text") or d.get("content") or ""
            if isinstance(text, list):
                text = "\n".join(str(x.get("text", "")) for x in text if isinstance(x, dict))
            text = str(text).strip()
            if not text:
                continue
            u = str(uuid.uuid4())
            rec = {
                "type": role,
                "uuid": u,
                "parentUuid": parent_uuid,
                "sessionId": session_id,
                "cwd": cwd,
                "timestamp": d.get("timestamp") or now,
                "message": {"role": role, "content": [{"type": "text", "text": text}]},
            }
            fout.write(json.dumps(rec) + "\n")
            parent_uuid = u


def main() -> int:
    ap = argparse.ArgumentParser(description="Cross-IDE conversation migration helper")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan", help="Scan local IDE folders for project threads")
    p_scan.add_argument("--cwd", help="Project directory (defaults to current working directory)")
    p_scan.add_argument("--exclude-ide", action="append", default=[], help="IDE key to exclude (e.g. antigravity)")
    p_scan.add_argument("--scan-file", default=str(DEFAULT_SCAN_FILE))
    p_scan.set_defaults(func=cmd_scan)

    p_agy = sub.add_parser("import-antigravity", help="Import selected threads into Antigravity")
    p_agy.add_argument("--selection", required=True, help="e.g. '1', '1,3', '2-5', 'all'")
    p_agy.add_argument("--model", default="pro", help="Model alias for new conversations (default: pro)")
    p_agy.add_argument("--delete-self", action="store_true", help="Delete current import conversation after creating new ones")
    p_agy.add_argument("--scan-file", default=str(DEFAULT_SCAN_FILE))
    p_agy.set_defaults(func=cmd_import_antigravity)

    p_cli = sub.add_parser("transfer-cli", help="Native transfer to Claude, Codex, Cursor, etc. via smigrate")
    p_cli.add_argument("--selection", required=True, help="e.g. '1', '1,3', '2-5', 'all'")
    p_cli.add_argument("--to", required=True, help="Target harness (claude, codex, cursor, ...)")
    p_cli.add_argument("--dry-run", action="store_true")
    p_cli.add_argument("--scan-file", default=str(DEFAULT_SCAN_FILE))
    p_cli.set_defaults(func=cmd_transfer_cli)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
