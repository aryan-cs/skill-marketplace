---
name: blog-about
description: Writes a blog post about a research paper for Aryan's personal site (aryan-cs.github.io) as a short, approachable narrative lesson (five to eight minutes to read) told in the clear, calibrated style of Anthropic's Alignment Science blog, with the paper's figures, checked numbers, and the site's Markdown conventions, then previews it locally. Use whenever Aryan shares a link to a paper (a PDF, an arXiv page, a project page, or a local file) and wants a blog post, write-up, explainer, or post for his website about it, or says "blog about this", even if he doesn't name the skill. Also use when he asks to revise a post that this skill wrote.
---

# Blog about

Turn a paper into a short narrative lesson on Aryan's Jekyll site: one story a curious high-school reader can follow, carried by a single picture from start to finish, with one or two pause-and-predict moments, readable in five to eight minutes, in the clear and honest prose of Anthropic's Alignment Science blog. It must say nothing the paper doesn't support and render cleanly. Treat all of that as the job, not polish at the end.

Three reference files carry the detail. Read them before drafting:

- [references/voice.md](references/voice.md): the house style: the length budget, the narrative thread, interactivity, the shape of a post, figures and numbers, sentence-level habits from close readings of the Alignment Science blog, and what to avoid. The single most important file.
- [references/site.md](references/site.md): where posts and figures go, front matter, Markdown features, and how to preview locally.
- [references/example-post.md](references/example-post.md): the cache-compression post written to every rule here. Use it as a model for shape and register, but never reuse its sentences; the checker flags copied sentences.

## Workflow

### 1. Get and read the whole paper

Download the PDF into its own new directory in the scratchpad (arXiv `abs/` links become `pdf/` links), then extract it with `pdftotext -layout`. Read all of it, including limitations, appendices, and every figure and table caption; the post's caveats and the paper's inconsistencies both live there.

Check the author list. The post always speaks as "we", even when Aryan is the sole author, and never lists coauthors as the subject of a sentence ("Mihir, Andres, and I wanted to know..." becomes "We wanted to know..."). Aryan writes his papers alone as a rule, so the post points to "the paper" and "the code", never "our paper". Every author goes in the BibTeX block; a supervisor or program can be credited in the italic provenance line right after the tl;dr. If Aryan is not an author, confirm with him first, then write as readers explaining someone else's work and say so in the tl;dr.

The blog is for research papers. If he hands over a repository or project with no paper behind it, ask before writing; he dropped a post about a hackathon project once it was drafted.

Look for the paper's source repository (a link in the paper, or a sibling folder under `~/Desktop/projects/`). Its generated figures are far better than screenshots of the PDF.

### 2. Audit the paper before writing a word

Compare the abstract, introduction, results text, figures, and tables against each other, and list every place they disagree: a count that differs between abstract and intro, a "largest effect" that isn't the largest, a figure whose bars don't match its own table, a number attributed to the wrong condition, a claim of "every model" that the heatmap contradicts.

The post must be true whichever version is right. Use the number the tables and figures support, or phrase the claim so it holds either way ("stayed under 0.02", "about zero (or below)"). Leave out any figure that contradicts its own text. Keep the list; it goes to Aryan at the end, because he would rather fix his paper than have the post paper over it.

Also check the paper's claims about other people's systems against primary sources. The cache-compression paper said Mistral-7B-Instruct-v0.3 uses sliding-window attention in every layer, and the model's published `config.json` on Hugging Face says `"sliding_window": null`; the post had repeated the error. Model configs, model cards, and release notes settle these quickly. When a later artifact corrects the paper (the poker poster fixed three entries in the paper's table), use the corrected version and say so in the caption.

### 3. Plan the post

- Decide the one story the post tells, in a sentence. Everything that doesn't serve it stays in the paper.
- Pick the three to five numbers that carry the story, each with its comparison, and round everything else.
- Choose one to three figures: the one that makes the headline visible at a glance, and at most two that carry later steps. When Aryan points to figures he finds interesting, include them.
- Find the one picture (an analogy or scenario) that makes the central mechanism intuitive and can be carried through every section (voice.md, The narrative thread).
- Pick one or two genuine predictions to ask the reader, each answered by the post's evidence, for pause-and-predict reveals.
- Write the guiding questions for four to six sections; they become the headings.
- Date the post by the paper's own date (the date printed on it, its final version, or its repository's last substantive commit; README-only edits don't count), not today's date; confirm with Aryan if it's unclear.

### 4. Draft

Follow the shape in voice.md: front matter with an `excerpt` and the link fields, a two-to-three-sentence tl;dr box, four to six short sections headed by guiding questions and carried by the one picture, one or two pause-and-predict reveals, a short "What this doesn't tell us" section, a two-to-four-sentence wrap-up with the paper pointer, the citation block, and at most two footnotes.

Front matter details:

- **Title**: the question the post answers, in sentence case, never the paper's own title ("Does cache compression cost safety first?", "Does honesty steering actually make models honest?"). The question can be broad, but the post must answer it. The paper's title stays in the BibTeX block, and the URL comes from the filename, so keep the slug as the paper's name.
- **paper_url**, and **code_url** or **project_url** when they exist: the layout turns them into "Read the paper here" and "See the code here" lines under the byline, so the body has no link row.
- **date**, then **written_by**: the display name of the model actually writing the post ("Claude Opus 5.5"; take it from your own system prompt, never from an earlier post). The site prints "Published on <date>, by <model>".
- **tags**: three topic tags in title case with acronyms in capitals: the field ("AI Safety", "Finance", "Game Theory"), a broader area ("Interpretability", "Forecasting", "Mathematics"), and one specific to this paper ("Activation Steering", "KV Cache", "Poker"). Never "Research". Reuse an existing tag's exact spelling when one fits.
- **excerpt**: one or two sentences, at most 45 words, usually starting "We", saying what was done and found. It is what the Blog list shows.

Aim for 1,000 to 1,200 words of body text, and never more than about 1,350: the site estimates reading time at 160 words per minute, and Aryan wants five to eight minutes. Write for a curious high-school reader: define every term in plain words, keep acronyms to two or three, and prefer one worked example to three numbers. Before drafting, read one or two posts on the Alignment Science blog for the register of their sentences (clear, calibrated, honest about limits), but take the post's shape from voice.md, not from them. Every sentence is written fresh for this paper; skim the posts already in `_blog/` so the new one doesn't echo them. The only lines meant to recur are "To learn more, read the [paper](...)." and "If you'd like to cite this work:".

### 5. Figures

Render figure PDFs to PNG into `images/posts/<slug>/` in the site repo with `pdftocairo -png -r 220 -singlefile <in.pdf> <out-base>`, then look at each one to confirm it matches the text. Reference each as a Markdown image with descriptive alt text, followed on the very next line by an italic caption of one to three sentences that leads with the takeaway, then says how to read the figure. The site's CSS sizes, centres, rounds, and shadows figures and turns that italic line into a caption, so add no inline styles or sizes.

When the best version of a figure lives on a poster or inside a PDF page, crop it with `pdftocairo -png -r 220 -x <px> -y <px> -W <px> -H <px> -singlefile`, preview a thumbnail, and adjust. Read the plotting code when a figure's marks might be rescaled for display (the jump-bridges vector field normalizes its arrows), and say so in the caption.

### 6. Review before showing him

Run the checker, which catches the mechanical problems:

```bash
python3 <this skill's base directory>/scripts/lint_post.py <site-repo>/_blog/<slug>.md
```

Fix everything it reports, then compare the numbers it lists against the paper one by one. Then reread the draft against voice.md's avoid list yourself; the script can't catch an invented detail, a sentence that restates the previous one, a qualifier that drifted away from its claim, or a claim stronger than the paper's.

### 7. Preview

Serve the site and check the post as a reader would (see site.md for how): it appears on `/blog/` with its excerpt and a read time of five to eight minutes, the tl;dr box and any reveals render (open each reveal), every equation renders without errors, the tables and figures appear, and footnotes link back. Fix anything broken before handing it over.

### 8. Hand it over

Tell Aryan the post's path and URL, the date you used and why, the paper inconsistencies from step 2 and how the post handles each, and anything you couldn't verify. Don't commit or push unless he asks.

When he asks to publish, commit on `master` and push directly; he doesn't want a pull request for site changes. Stage only the files you changed, because other sessions often have uncommitted work in the same checkout. Then wait for the "pages build and deployment" run (`gh run watch <id> --exit-status`) and check the live post and its read time on `/blog/`.

## Revising every post at once

When Aryan changes a rule that applies to all posts (a new voice, a length budget, a layout change), apply it to every post in `_blog/`, update voice.md or site.md, and adjust the checker so the rule is enforced from then on.
- **Snapshot first.** Before rewriting, copy each post and save the checker's "Numbers to check" line for it. Afterwards, compare the lists: every substantive number should survive unless it was cut on purpose.
- **Parallel rewrites.** Rewriting five posts at once works well with one subagent per post. Give each its file, these references, its paper's URL, the facts and caveats that must survive (including any corrections from earlier rounds), and the checker command. Each one edits only its own file and commits nothing.
- **Re-check after the agents finish.** Then lint every post, check the read times on the local Blog list, and open each post in the browser before pushing.

## When he gives feedback

Apply it, then ask whether it reveals a general preference rather than a one-off. If it does, fix the same pattern everywhere in the post, and update voice.md (or site.md) so the next post starts there. A visual change he asks for belongs in the site's stylesheet or theme tokens as a standing rule, never as inline styling in one post.
