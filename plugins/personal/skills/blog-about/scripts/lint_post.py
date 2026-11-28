#!/usr/bin/env python3
"""Check a blog-about post against the house style (references/voice.md) and site rules.

Usage: python3 lint_post.py <path/to/_blog/slug.md>

Errors are rule breaks to fix before showing him the draft. Warnings are worth
a second look but can be right. The number list at the end is for checking,
one by one, against the paper. Exits 1 if there are any errors.
"""
import re
import sys
from pathlib import Path

STOCK_PHRASES = [
    "a different story", "put plainly", "in other words", "both can be true",
    "the good news is", "consider what this means", "it's worth noting",
    "it is worth noting", "here's the thing", "grain of salt", "at the end of the day",
    "delve", "tapestry", "landscape of", "game-changer", "game changer", "game-changing",
    "needless to say", "let's dive", "groundbreaking", "unprecedented", "remarkable",
    "thrilled", "revolutionary", "paradigm shift",
]
# Lines from the retired essay voice; the house style (references/voice.md) drops them.
RETIRED = [
    ("as always", "'As always' lines belong to the retired voice"),
    ("let's call on our friends", "named-cast story openers are retired; weave one flagged analogy into Setup"),
    ("feel free to skip to", "skip lines are retired"),
    ("personally,", "'Personally' is retired; own opinions as 'we think'"),
    ("why, one might ask", "rhetorical questions in prose are out of house style"),
    ("disclaimer:", "the disclaimer is now the tl;dr box's scope caveat"),
]
RETIRED_HEADINGS = {"The Real Stuff", "So What?", "Final Notes", "Fine Print"}
SMALL_WORDS ={"a", "an", "and", "as", "at", "by", "for", "in", "of", "on", "or", "the", "to", "vs", "vs."}
DATE_PREFIX = re.compile(r"^\d{4}-\d{2}-\d{2}-")
POINTER = "To learn more, read the"
# Lines meant to recur in every post, so the copied-sentence check skips them.
RECURRING = {"if you'd like to cite this work:"}
# Measured on the Alignment Science blog: median sentence about 20 to 24 words,
# about 1 to 2 contractions per 1,000 words, almost no exclamation marks.
MEDIAN_SENTENCE_RANGE = (14, 24)
WORDS_PER_MINUTE = 160  # the site's words_per_minute; Aryan wants five to eight minutes
CONTRACTIONS_MAX = 3.0
CONTRACTION = re.compile(r"\b(?:\w+n(?:'|’)t|\w+(?:'|’)(?:re|ve|ll|d)|I(?:'|’)m|(?:it|that|there|what|here|let)(?:'|’)s)\b", re.I)


def find_repo_root(path):
    for parent in [path.parent, *path.parents]:
        if (parent / "_config.yml").exists():
            return parent
    return None


def split_front_matter(lines):
    if not lines or lines[0].strip() != "---":
        return None, lines, 0
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], lines[i + 1:], i + 1
    return None, lines, 0


def parse_front_matter(fm):
    data, tags, in_tags = {}, [], False
    for line in fm:
        if re.match(r"^tags:\s*$", line):
            in_tags = True
            continue
        item = re.match(r"^\s+-\s+(.+?)\s*$", line)
        if in_tags and item:
            tags.append(item.group(1).strip("'\""))
            continue
        in_tags = False
        kv = re.match(r"^(\w+):\s*(.*?)\s*$", line)
        if kv:
            data[kv.group(1)] = kv.group(2).strip("'\"")
    data["tags"] = tags
    return data


def prose_of(body_lines):
    """Body text with code fences and display math removed."""
    text = re.sub(r"```.*?```", "", "\n".join(body_lines), flags=re.S)
    return re.sub(r"\$\$.*?\$\$", "", text, flags=re.S)


def tldr_of(body_lines):
    for line in body_lines:
        if line.startswith("> "):
            return line[2:]
    return ""


def words_of(text):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)  # keep link text, drop URLs
    return re.findall(r"[a-z0-9']+", text.lower())


def shingles(text, n):
    w = words_of(text)
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def sentences_of(text):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    lines = [l for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    parts = re.split(r"(?<=[.!?:])\s+", "\n".join(lines).replace("\n", " "))
    return [s.strip() for s in parts if len(s.split()) >= 8]


def is_title_case(tag):
    words = tag.split()
    for i, word in enumerate(words):
        if i > 0 and word.lower() in SMALL_WORDS:
            continue
        if not (word[0].isupper() or word[0].isdigit()):
            return False
    return True


def main():
    if len(sys.argv) != 2:
        print(__doc__.strip())
        return 2
    path = Path(sys.argv[1]).expanduser().resolve()
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    errors, warnings = [], []

    def err(line_no, msg):
        errors.append(f"{path.name}:{line_no}: {msg}" if line_no else msg)

    def warn(line_no, msg):
        warnings.append(f"{path.name}:{line_no}: {msg}" if line_no else msg)

    # Location and filename.
    if path.parent.name == "_posts":
        err(0, "post is in _posts/; it belongs in _blog/ (the blog collection)")
    if DATE_PREFIX.match(path.name):
        err(0, "filename starts with a date; drop it (the date lives in front matter)")

    # Front matter.
    fm, body, offset = split_front_matter(lines)
    if fm is None:
        err(1, "missing front matter")
        fm = []
    data = parse_front_matter(fm)
    for key in ("title", "date", "written_by", "excerpt"):
        if not data.get(key):
            err(1, f"front matter has no {key}")
    title = data.get("title", "").strip("'\"")
    if title and not title.endswith("?"):
        err(1, f"title {title!r} should be the question the post answers, ending in '?'")
    if title and ":" in title:
        warn(1, f"title {title!r} has a colon, which reads like a paper title")
    if data.get("date") and not re.match(r"^\d{4}-\d{2}-\d{2}$", data["date"]):
        err(1, f"date should be YYYY-MM-DD, got {data['date']!r}")
    if len(data["tags"]) != 3:
        warn(1, f"{len(data['tags'])} tags; use three (field, broader area, paper-specific)")
    if not data.get("paper_url"):
        warn(1, "no paper_url in front matter; the layout prints 'Read the paper here' from it")
    excerpt = data.get("excerpt", "")
    if excerpt and len(excerpt.split()) > 45:
        warn(1, f"excerpt is {len(excerpt.split())} words; keep it to one or two sentences, at most 45")
    for tag in data["tags"]:
        if not is_title_case(tag):
            err(1, f"tag {tag!r} isn't in title case (e.g. 'AI Safety', 'Game Theory')")
        if tag.lower() == "research":
            err(1, "drop the 'Research' tag; every post is research, so it says nothing")

    # Body, line by line, skipping fenced code and display math.
    in_fence = in_math = False
    paragraphs, current = [], []
    root = find_repo_root(path)
    for idx, raw in enumerate(body):
        line_no = idx + offset + 1
        line = raw.rstrip()
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if stripped == "$$":
            in_math = not in_math
            continue
        if in_math:
            continue

        if "—" in line or "–" in line:
            err(line_no, "em or en dash; rewrite with commas, colons, parentheses, or 'to'")
        lower = line.lower()
        for phrase in STOCK_PHRASES:
            if phrase in lower:
                err(line_no, f"stock phrase {phrase!r}")
        for phrase, why in RETIRED:
            if re.search(r"(?<![a-z])" + re.escape(phrase), lower.replace("’", "'")):
                err(line_no, why)
        if re.search(r"\bour (?:\[)?(?:paper|code|repository|repo|poster)\b", lower):
            err(line_no, "say 'the paper' / 'the code', not 'our ...'; Aryan writes his papers alone")
        if re.match(r"^(📄|💻|🌐)\s*\[", stripped):
            err(line_no, "link row in the body; put the links in front matter (paper_url, code_url, project_url)")
        is_quote = stripped.startswith(">") and not stripped.startswith("> **tl;dr:**")
        unquoted = re.sub(r"[\"“][^\"”]*[\"”]", "", line)
        if not is_quote and not stripped.startswith(("[^", "```")) and \
                re.search(r"\bI\b|\bI(?:'|’)(?:m|ve|d|ll)\b|\b[Mm]y\b", unquoted):
            err(line_no, "first-person singular outside a quotation; the house style always says 'we'")
        if not is_quote and "!" in re.sub(r"!\[|\[\^|[\"“][^\"”]*[\"”]", "", line):
            warn(line_no, "exclamation mark; the house style has essentially none")
        if not is_quote and re.search(r"(?<![A-Za-z])'([a-z][a-z -]{2,30})'(?![A-Za-z])", line):
            warn(line_no, "single-quoted term; italicize coined terms instead")
        if re.search(r"style\s*=|\{:\s", line):
            err(line_no, "inline styling; make visual changes site-wide in the stylesheet instead")
        # Markdown can read underscores inside single-dollar math as italics and
        # split the formula; kramdown's inline $$...$$ is protected from that.
        for formula in re.findall(r"(?<!\$)\$(?!\$)([^$]*?_[^$]*?)(?<!\$)\$(?!\$)", line):
            err(line_no, f"inline math with a subscript in single dollars (${formula[:30]}$); write it as $$...$$")
        # A '$' before a digit is only suspect when it isn't half of an inline-math pair.
        unescaped_dollars = len(re.findall(r"(?<!\\)\$", line))
        if re.search(r"(?<![\\$])\$\d", line) and unescaped_dollars % 2 == 1:
            warn(line_no, "'$' before a digit will start inline math; write a literal dollar as \\\\$")

        heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*$", line)
        if heading:
            level, title = len(heading.group(1)), heading.group(2)
            if level == 1:
                err(line_no, "H1 in the body; the title comes from front matter, sections use ##")
            words = len(title.split())
            if title in RETIRED_HEADINGS or title.endswith(" 101"):
                err(line_no, f"heading {title!r} is a retired fixed section; see voice.md for the shape")
            if words > 12:
                warn(line_no, f"heading {title!r} has {words} words; keep guiding-question headings to 12 or fewer")

        image = re.match(r"^!\[([^\]]*)\]\(([^)\s]+)", stripped)
        if image:
            alt, src = image.groups()
            if not alt.strip():
                err(line_no, "image has no alt text")
            nxt = body[idx + 1].strip() if idx + 1 < len(body) else ""
            if not (nxt.startswith("*") and nxt.endswith("*") and not nxt.startswith("**")):
                err(line_no, "image isn't followed on the next line by an italic caption")
            elif not 8 <= len(nxt.split()) <= 70:
                warn(line_no + 1, "caption length; one to three sentences, takeaway first, then how to read the figure")
            if root and src.startswith("/") and not (root / src.lstrip("/")).exists():
                err(line_no, f"image file not found: {src}")

        if stripped:
            current.append((line_no, stripped))
        elif current:
            paragraphs.append(current)
            current = []
    if current:
        paragraphs.append(current)

    # Structure: the tl;dr box opens the body, then plain structural sections
    # around claim-headed results.
    if paragraphs:
        first_no, first = paragraphs[0][0]
        if not first.startswith("> **tl;dr:**"):
            err(first_no, "the body must open with the tl;dr box: a blockquote starting '> **tl;dr:**'")
    headings = [(i, l[3:].strip()) for i, l in enumerate(body) if l.startswith("## ")]
    names = {title for _, title in headings}
    if not any(re.search(r"doesn(?:'|’)t tell|limitation|limits", t, re.I) for t in names):
        warn(0, "no short section on what the work doesn't tell us; see the shape in voice.md")
    joined = "\n".join(body)
    reveals = re.findall(r"<details[^>]*>", joined)
    if not reveals:
        warn(0, "no pause-and-predict reveal (<details markdown=\"1\">); a lesson asks the reader to guess once or twice")
    for tag in reveals:
        if 'markdown="1"' not in tag:
            err(0, f"{tag} needs markdown=\"1\" or the Markdown inside won't render")
    for m in re.finditer(r"</summary>\n(?!\n)", joined):
        err(0, "leave a blank line after </summary> so the reveal's Markdown renders")
    figures_n = len(re.findall(r"^!\[", joined, flags=re.M))
    if figures_n > 3:
        warn(0, f"{figures_n} figures; a lesson uses one to three")
    equations = len(re.findall(r"^\$\$\s*$", joined, flags=re.M)) // 2
    if equations > 3:
        warn(0, f"{equations} display equations; keep to the one (or, in a math post, the two or three) that carry the argument")
    footnotes = len(re.findall(r"^\[\^[^\]]+\]:", joined, flags=re.M))
    if footnotes > 2:
        warn(0, f"{footnotes} footnotes; keep at most two")
    if POINTER not in "\n".join(body):
        warn(0, f"no '{POINTER} [paper](...).' line in the conclusion")

    # Coauthors are "we", never a roll call: "Mihir, Andres, and I" becomes "We".
    for n, line in enumerate(body):
        if re.search(r"\b[A-Z][a-z]+(?: [A-Z][a-z]+)?(?:, [A-Z][a-z]+(?: [A-Z][a-z]+)?)*,? and I\b", line):
            err(n + offset + 1, "names coauthors as 'X, Y, and I'; say 'we' instead")

    for para in paragraphs:
        line_no, first = para[0]
        if len(para) == 1 and not first.startswith((">", "#", "!", "*", "-", "|", "[^", "$$", "<")) \
                and not re.match(r"^\d+\.", first):
            words = len(first.split())
            sentences = len(re.findall(r"[.!?](\s|$)", first))
            if words <= 14 and sentences <= 1 and not first.endswith(":") \
                    and not first.startswith(POINTER):
                warn(line_no, f"one-line paragraph ({first[:50]!r}); fold it into the one before?")

    # Repetition across posts: every post should read as its own piece, so its
    # tl;dr shares no six-word run with another's, and no full sentence is
    # copied from another post.
    others = [p for p in path.parent.glob("*.md") if p.resolve() != path]
    own_tldr = shingles(tldr_of(body), 6)
    own_sentences = {" ".join(words_of(s)): s for s in sentences_of(prose_of(body))}
    for other in others:
        _, other_body, _ = split_front_matter(other.read_text(encoding="utf-8").splitlines())
        shared = own_tldr & shingles(tldr_of(other_body), 6)
        if shared:
            err(0, f"tl;dr repeats {other.name}'s wording ({sorted(shared)[0]!r}...); write it fresh for this paper")
        other_sentences = {" ".join(words_of(s)) for s in sentences_of(prose_of(other_body))}
        for key, sentence in own_sentences.items():
            plain = sentence.lower().replace("’", "'")
            if key in other_sentences and plain not in RECURRING and not plain.startswith(POINTER.lower()):
                warn(0, f"sentence also in {other.name}: {sentence[:70]!r}; reword it for this post")

    # Texture: sentence length and informal markers in running prose (lists,
    # tables, captions, quotes, headings, and footnotes excluded), compared with
    # the Alignment Science blog.
    running = [l for l in prose_of(body).splitlines()
               if l.strip() and not re.match(r"^\s*([-*|>#!]|\d+\.|\[\^)", l)]
    running_text = re.sub(r"\$[^$]*\$", "X", " ".join(running))
    running_sentences = [s for s in re.split(r"(?<=[.!?])\s+", running_text) if len(s.split()) >= 2]
    if running_sentences:
        lengths = sorted(len(s.split()) for s in running_sentences)
        median = lengths[len(lengths) // 2]
        long_share = sum(n > 35 for n in lengths) / len(lengths)
        contractions = len(CONTRACTION.findall(running_text)) / max(sum(lengths), 1) * 1000
        texture = (f"texture: median sentence {median} words (house: about 20 to 24), "
                   f"{long_share:.0%} over 35 words (house: about 10 to 15%), "
                   f"{contractions:.1f} contractions per 1,000 words (house: 1 to 2)")
        if not MEDIAN_SENTENCE_RANGE[0] <= median <= MEDIAN_SENTENCE_RANGE[1]:
            warn(0, texture + "; adjust sentence length toward the house cadence")
        elif contractions > CONTRACTIONS_MAX:
            warn(0, texture + "; write out most contractions")
        else:
            print(texture)

    prose = prose_of(body)
    prose = re.sub(r"^!\[[^\]]*\]\([^)]*\)\s*$", "", prose, flags=re.M)  # images
    prose = re.sub(r"\]\([^)]*\)", "]", prose)  # link URLs
    word_count = len(re.findall(r"[A-Za-z0-9']+", prose))
    figures = len(re.findall(r"^!\[", "\n".join(body), flags=re.M))
    if not 800 <= word_count <= 1350:
        warn(0, f"{word_count} words; aim for 1,000 to 1,200 (five to eight minutes at 160 words per minute)")
    # The site's read time counts every word on the page, code and math included.
    page_words = len(re.sub(r"[#*>|`$\\{}_^]", " ", "\n".join(body)).split())
    minutes = page_words // WORDS_PER_MINUTE
    if not 5 <= minutes <= 8:
        warn(0, f"estimated read time {minutes} minutes ({page_words} words on the page); keep it to five to eight")

    numbers = sorted(set(re.findall(r"(?<![\w./-])-?\d+(?:\.\d+)?%?(?![\w/])", prose)),
                     key=lambda n: float(n.rstrip("%")))
    if len(numbers) > 30:
        warn(0, f"{len(numbers)} distinct numbers; a lesson leans on three to five, so round or cut the rest")

    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("warning", w)
    print(f"\n{word_count} words, {len(errors)} errors, {len(warnings)} warnings")
    print("Numbers to check against the paper:", " ".join(numbers))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
