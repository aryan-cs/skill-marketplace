# Aryan's site

A Jekyll site built on the Academic Pages theme and served by GitHub Pages (Jekyll 3.9, kramdown with GFM, MathJax 3).

- Repository: `~/Desktop/projects/aryan-cs.github.io` (remote `github.com/aryan-cs/aryan-cs.github.io`). If it has moved, find it by that remote.
- Live site: https://aryan-cs.github.io, with the Blog tab at `/blog/`.
- Three themes: light, dark, and 'styled' (Instrument Serif and Sans on cream). Check anything visual in all three.

## Where a post goes

Posts live in the `blog` collection: `_blog/<slug>.md`, with no date in the filename. (Jekyll's `_posts/` folder demands a `YYYY-MM-DD-` prefix, which Aryan didn't want, so the blog moved to a collection.) The slug is the filename, lowercase and hyphenated, usually the paper's title: `safety-tax-of-cache-compression`.

The URL comes from the front matter date: `/posts/<year>/<month>/<slug>/`.

```yaml
---
title: "Does cache compression cost safety first?"
date: 2026-05-18
written_by: Claude Opus 5.5
paper_url: https://aryan-cs.github.io/kv-cache-safety/kv-cache-safety.pdf
code_url: https://github.com/aryan-cs/kv-cache-safety
tags:
  - AI Safety
  - Inference
  - KV Cache
excerpt: "We measure how KV-cache compression affects safety behavior and find that refusals degrade before general capability does."
---

> **tl;dr:** Context sentence. What we did. The headline finding with its number and comparison. What the result does not show.

```

`paper_url`, `code_url`, and `project_url` are optional links; the post layout prints each under the byline as "Read the paper here", "See the code here", or "Visit the project page here" in the byline's style, so posts carry no link row in the body. `written_by` is the model that wrote the post, by display name; the post layout shows it under the title as "Published on May 18, 2026, by Claude Opus 5.5". Use the model actually writing the post, not whichever model wrote the last one.

Everything else is set by defaults in `_config.yml` for the collection: the `single` layout, the author sidebar, read time, and `math: true`. Share buttons, previous/next links, and related posts were removed from posts on purpose; don't add them back.

The Blog list shows the `excerpt` from the front matter (Jekyll uses it instead of the first paragraph), so keep it to one or two sentences. The body opens with the tl;dr box: a blockquote whose first words are `**tl;dr:**`. The site styles the first blockquote of a post as a plain box rather than an italic quote, so model quotes later in the post still render as ordinary italic blockquotes.

## Markdown the site supports

- **Headings**: `##` for every section; `###` only if a section truly needs subsections. Headings get ids and a hover `#` link automatically.
- **Figures**: put the PNGs in `images/posts/<slug>/` and write

  ```markdown
  ![Descriptive alt text for a screen reader](/images/posts/<slug>/figure-name.png)
  *One- or two-sentence caption saying what to look at.*
  ```

  with the caption on the very next line and no blank line between. The stylesheet caps figures at 75% of the column's width and at `min(30rem, 70vh)` in height (so a roughly 2:1 chart keeps its full width while square or tall figures shrink in proportion), centres them, gives each a 10px matte in its own background colour (sampled from its corner pixel, white by default), rounds the corners, adds the theme's drop shadow (`--global-figure-shadow`), and sets that italic line as a centred caption, at most `min(75%, 70ch)` wide (about 85 characters a line). Clicking or pressing Enter on a figure opens it full size in an overlay, so a dense plot (like the cache post's forest plot) stays readable; don't shrink or crop a figure to make it fit.
- **Tables**: plain Markdown, with colons in the separator row for alignment (`| :--- | ---: |`). The site centres them, rounds their border, stripes the rows, and lets wide ones scroll sideways on phones. Keep them small; three to five rows is ideal for a post.
- **Math**: `$...$` inline and `$$...$$` for display, on their own lines with a blank line before and after. Any inline formula with a subscript goes in `$$...$$` within the sentence instead (kramdown treats that as inline math and protects it); in single dollars, Markdown can read two underscores as italics and split the formula, which is what broke `\bar{h}_{\text{honest}} - \bar{h}_{\text{deceptive}}` in the Liar post. The checker flags it. `\text{}`, `\underbrace{}_{}`, `aligned`, `equation` with `\label`/`\eqref` all work. A literal dollar sign needs `\\$` (Markdown eats one backslash before MathJax sees the other); a post full of prices can set `math: false`. Avoid `|` inside inline math in a table cell; it splits the cell.
- **Pause-and-predict reveals**: `<details markdown="1">`, then a `<summary>` line holding the question, then a blank line, then the answer in ordinary Markdown, then `</details>`. The `markdown="1"` and the blank line are what let kramdown render the Markdown and math inside; the site styles the box (`_sass/layout/_prose.scss`). This is the one piece of raw HTML a post may use, because it is interactive rather than decorative.
- **Footnotes**: `[^1]` in the text and `[^1]: ...` at the bottom of the file. They render at the end of the post with a link back.
- **Code**: fenced blocks with a language (` ```bibtex `, ` ```python `) are highlighted.
- **Quotes**: straight quotes become curly automatically, so type `'term'` and `"quote"`.

When editing Liquid templates that place text inline (a separator next to an include, say), use whitespace-trimmed tags (`{%-` / `-%}`) so an include's indentation never renders as a stray space; Aryan spotted one beside the Blog list's "|" separator. `_includes/read-time.html` is already trimmed.

Never add inline `style=`, kramdown `{: ...}` attributes, or raw HTML for looks. If Aryan wants something to look different, make it a site-wide rule: post content styles live in `_sass/layout/_prose.scss`, and per-theme values are tokens in `_sass/theme/_default_light.scss`, `_default_dark.scss`, and `_styled.scss`.

## Previewing locally

The repository has `.claude/launch.json` with a `jekyll` configuration, so start the server with the browser pane's `preview_start` and `name: "jekyll"`, then open `http://localhost:4000/blog/`. It rebuilds on save. A change to `_config.yml` needs a server restart.

If `.claude/launch.json` or `.claude/taint_shim.rb` is missing (both are untracked, local-only files), recreate them. Homebrew's Ruby 4 can't run GitHub Pages' Jekyll 3.9 without the shim, because Liquid 4.0.3 calls a taint API that Ruby 3.2 removed.

`.claude/taint_shim.rb`:

```ruby
# Ruby 3.2 removed the taint API that Liquid 4.0.3 (pinned by github-pages) still calls.
class Object
  def tainted?; false; end
  def taint; self; end
  def untaint; self; end
end
```

`.claude/launch.json`:

```json
{
  "version": "0.0.1",
  "configurations": [
    {
      "name": "jekyll",
      "runtimeExecutable": "/bin/zsh",
      "runtimeArgs": ["-c", "export LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 PATH=/opt/homebrew/opt/ruby/bin:$PATH BUNDLE_PATH=vendor/bundle RUBYOPT=\"-r$PWD/.claude/taint_shim.rb -Eutf-8\"; exec bundle exec jekyll serve --port 4000 --livereload"],
      "port": 4000
    }
  ]
}
```

On a fresh clone, install the gems once with the same environment: `bundle install` with `PATH=/opt/homebrew/opt/ruby/bin:$PATH BUNDLE_PATH=vendor/bundle` (`vendor/` is gitignored).

### What to check in the browser

- The post appears on `/blog/` with its `excerpt`, under a meta line of date | read time | tags (comma-separated, straight from the front matter, so their capitalization shows). The read time must say 5 to 8 minutes.
- Under the title: "Published on <date>, by <model>", then "Read the paper here" and "See the code here" (or "Visit the project page here"), with icons the same size as the calendar.
- The tl;dr box comes first, and each `<details>` reveal opens and renders its Markdown and math.
- On the post, every equation rendered: in the page, `document.querySelectorAll('mjx-merror').length` is 0 and no raw `$` or `\(` text remains.
- Each figure loads (`naturalWidth > 0`) with its caption under it; the table and footnotes render.
- `/feed.xml` lists the post, and the tags page at `/tags/` shows its tags.

Two quirks of the browser pane: it caches CSS and JS aggressively, so after a style change refresh them with `fetch('/assets/css/main.css', {cache: 'reload'})` before reloading; and pages fade in, so wait a couple of seconds before taking a screenshot or it will be blank.

Don't commit or push; Aryan reviews and commits himself unless he asks otherwise.
