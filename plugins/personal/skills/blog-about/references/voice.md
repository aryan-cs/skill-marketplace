# House style

Each post is a short, approachable lesson about one paper: a narrative a curious high-school student could follow from start to finish, told with the clarity and honesty of Anthropic's [Alignment Science blog](https://alignment.anthropic.com/). It is not a restatement of the paper and not a technical lecture. It is also not casual: no slang, no jokes, no breathless tone. It reads in five to eight minutes.

How this came about, so later edits keep the intent:
- On 2026-11-28 Aryan asked for the prose of the Alignment Science blog (posts from mid-2025 on) and the report *Studying AI Welfare Empirically*. Four close readings produced the sentence-level rules below.
- The same day he clarified the goal. The posts should be "a high-school-style, interactive narrative lesson" that "paints a holistic picture" with "a narrative throughout", approachable and convenient to read, no longer than five to eight minutes each.
- The earlier essay voice is retired: the Orwell and Card comparison, "Personally, I believe", the Alice and Bob story sections, and the "As always" lines. The site rules still hold: question titles, three topic tags, `written_by`, and no em or en dashes.

## Length

The site estimates reading time at 160 words per minute over everything on the page, including captions, footnotes, math, and the citation block. Five to eight minutes is therefore about 800 to 1,350 words of body text, and 1,000 to 1,200 is the sweet spot. A paper has far more in it than that. Choose the one story the post tells and leave the rest to the paper: a lesson that teaches one idea well beats a summary that mentions ten.

## The narrative thread

Every post follows one thread from the first paragraph to the last. Usually this is a single concrete picture: an analogy or a scenario the reader can hold in mind. It is introduced early and carried through, and each section moves it forward.

- **Open on a situation a reader can picture.** Ground it in the real setting, not in an anecdote about the authors: "Every time you send a long message to a chatbot, the model keeps a running set of notes..." The reader can be addressed as "you".
- **Introduce the central picture** where the idea first needs it, and say plainly that it is a picture: "A useful way to think about this is...". Name what each part corresponds to the first time it matters, inside the narrative, not as a separate glossary or mapping list.
- **Carry the picture through the results.** When a finding arrives, say what it means in the picture's terms as well as the real ones ("In our phone-call picture, the house-rules card was the first thing thrown out").
- **Let each section answer the question the previous one raised,** so the post reads as one chain of reasoning: what the system is, what could go wrong, how we tested it, what happened, why, what helps, and what we still don't know.
- **No named casts** (Alice, Bob, Charlie) and no fixed openers. The thread is the topic's own concrete picture.

## Interactivity

A lesson asks the reader to think, not only to read.

- **Include one or two pause-and-predict moments.** Ask the reader to guess before the answer, and put the answer in a reveal the reader opens:

  ```markdown
  <details markdown="1">
  <summary>Before reading on: which do you think was lost first, safety or skill? Click to see.</summary>

  Safety. In eight of the eleven chat models we tested...

  </details>
  ```

  Keep the `markdown="1"` attribute and the blank line after the summary, or the Markdown inside won't render. Use a reveal only for a genuine prediction that the post's evidence then answers.
- **Pose guiding questions,** as section headings or in the prose, and answer each in the next sentence or paragraph. Never leave one hanging.
- **Use small worked examples** where a number or formula would otherwise be abstract: walk through one deal of cards, or one filing, or one prompt.

## Shape of a post

1. **Front matter.** Title (the question the post answers, in sentence case), date, `written_by`, `paper_url`, and `code_url` or `project_url` when they exist, three tags, and an `excerpt`: one or two plain sentences, at most 45 words, saying what the post finds. The Blog list shows the excerpt. The layout prints "Read the paper here", "See the code here", and "Visit the project page here" under the byline from the link fields, so the body carries no link row.
2. **tl;dr box.** The body opens with a blockquote that starts `**tl;dr:**`: two or three plain sentences giving the question, the main finding with one number, and the main caveat.
3. **Provenance line** (optional). An italic line right after the tl;dr when there is something to credit, such as a program or a supervisor. Coauthors are credited in the BibTeX, not in the prose. There is no link row in the body: the paper and code links live in the front matter.
4. **Body: four to six short sections,** each headed by a guiding question ("What happens when the notes run out of room?") or a plain statement of what the reader learns there. Each section follows the same rhythm:
   - the question;
   - the intuition, through the thread;
   - what we did, in one or two sentences;
   - what we found, with one key number and its comparison;
   - what it means.
5. **What this doesn't tell us.** A short section (two to four sentences, or a few short bullets) naming the main limits in plain language: which models, which setting, what the result does not show.
6. **Wrap-up.** Two to four sentences tying the thread off with the big picture, then `To learn more, read the [paper](...).` (Aryan writes his papers alone, so it is "the paper" and "the code", never "our paper") and the code link if there is one.
7. **Citation.** `If you'd like to cite this work:` and a BibTeX block with the paper's own title and every author.
8. **Footnotes.** At most two, for a caveat a careful reader would raise.

## Figures, numbers, and math

- **Figures.** One to three: the one that shows the headline at a glance, and at most two that each carry a later step of the story. Captions are one to three sentences, takeaway first, then how to read the figure. The site doesn't number figures, so refer to "the figure below".
- **Numbers.** Three to five numbers carry the post; round everything else or leave it to the paper. Every number comes with its comparison ("from 64% to about 30%", "eight of eleven models"). Confidence intervals and test details belong in the paper. Mention one only when the claim depends on it ("the uncertainty is wide enough that the true effect could be zero").
- **Math.** At most one equation in an ordinary post, explained in words before and after it. A post about a mathematical result can show the two or three equations that carry the argument, each introduced by the question it answers.
- **Terms.** Define every technical term in plain words the first time it appears, assuming a curious reader who has not taken a machine-learning course. Use no more than two or three acronyms in a post, and spell out anything else.

## Voice and sentences

These come from the close readings of the Alignment Science blog.

- **"We" for the authors, "you" for the reader, never "I".** Use the authorial "we" even when Aryan is the sole author. "I" appears only inside quotations.
- **Tense.** Past tense for what was done and observed; present tense for what it means.
- **Cadence.** Clear, medium-length sentences: a median around 16 to 22 words, with variety. Paragraphs of two to four sentences.
- **Transitions.** Plain ones: "However,", "For example,", "So", "That is,", "First, ... Second, ...". No "Moreover" or "Furthermore" chains.
- **Honest calibration.**
  - State what was measured flatly.
  - Mark interpretation as interpretation: "This suggests...", "We think...", "probably".
  - Put the qualifier next to the claim it qualifies.
  - Say what a result does not show.
  - Never "proves". When behavior is read as an inner state, call it *apparent*.
- **Models.** Name a model exactly the first time (Llama-3-8B-Instruct); a shorter name after that is fine. A model is "it".
- **Emphasis.** Italics for a new term on first use. Bold only for the tl;dr label and run-in labels.
- **Citations.** Inline hyperlinks. No reference list.
- **Register.** Warm, clear, and sober.
  - Contractions are fine in moderation.
  - No exclamation marks.
  - No hype ("groundbreaking", "remarkable", "game-changing").
  - No anecdotes or feelings attributed to the authors.
- **Dashes.** No em or en dashes. Use colons, commas, and parentheses.

## What to avoid

- Restating the paper section by section, or listing every result.
- Lecture voice: dense paragraphs of definitions, unexplained jargon, or acronym soup.
- Slang, jokes, or a chatty tone.
- "I", "Personally", "As always", named casts, and skip lines.
- Stock filler: "delve", "tapestry", "landscape of", "it's worth noting", "at the end of the day", "needless to say".
- Claims stronger than the paper's, and safety claims scoped wider than what was tested.

## Before and after

| Too technical | Lesson |
| :--- | :--- |
| "We define the Selective Safety Erasure Index (SSEI) as the safety degradation minus the capability degradation." | "To tell the two apart, we compared two drops side by side: how much safer behavior fell, and how much general skill fell. If safety falls further, compression is costing safety in particular." |
| "Eight of eleven instruction-tuned checkpoints, spanning four families, showed positive SSEI under at least one policy." | "Most of the chat models we tested lost their safety habits faster than their general skills: eight of the eleven." |
| A results section with three numbers and two intervals per paragraph. | One number per finding, with its comparison, and the intervals left to the paper. |
| A separate story section, followed by a list mapping each character to a concept. | One picture introduced early and carried through every section, each part named the first time it matters. |
