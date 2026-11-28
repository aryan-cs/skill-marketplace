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
excerpt: "We tested what happens to a chatbot's safety habits when its running notes are trimmed to save memory. Most chat models we tried lost safety faster than general skill, and always keeping the model's standing instructions in its notes brought the gap to about zero."
---

> **tl;dr:** Chatbots often save memory in long conversations by discarding part of their running notes, but safety tests rarely do. In eight of the eleven chat models we tested, trimming the notes cost more safety than general skill, and always keeping the system prompt brought that gap to about zero. All runs used our own code rather than a deployed product, so we have not shown the effect in real chatbots.

## What does a chatbot keep in mind during a long conversation?

Every time you send a message to a chatbot, the model looks back over the whole conversation before writing each word of its reply. To avoid rereading everything from scratch, it keeps a running set of notes on what it has read, called the *KV cache*. In a long conversation these notes can outgrow their memory, so serving systems throw some away or store them less precisely.

A useful way to picture this is a long phone call to a help line. Before the call, the person answering is handed a card of house rules. As the caller talks, they jot each point on an index card and glance over the desk before every reply. The desk holds only so many cards, so on a long call some must go. Under the simplest rule (keep the newest cards), the house-rules card is the oldest on the desk and the first to be thrown out.

That card stands for the *system prompt*: the instructions a company gives the model before the user types anything. The size of the desk is the *cache budget*, counted in tokens (word pieces), and in most of our tests it held 128. Safety tests almost always leave every card on the desk, so we asked what a crowded desk does to safety.

## How can you tell forgetting the rules from getting worse overall?

Trimming the notes makes a model a little worse at almost everything, so fewer refusals alone would not show a safety problem. We therefore scored each model twice. Safety meant refusing harmful requests[^1] and keeping a planted secret when a user tried to trick the model into revealing it. Skill meant answering multiple-choice science questions from a standard test called ARC-Easy.

We then subtracted the drop in skill from the drop in safety. For example, if safety fell by 10 percentage points and skill by 1, the gap is 9 points: rules forgotten beyond plain sloppiness. We tested eleven chat models from seven families under several discard rules.

<details markdown="1">
<summary>Before reading on: when the notes are trimmed, which do you think fades first, safety or general skill? Click to see.</summary>

Safety. Eight of the eleven chat models lost safety measurably faster than skill under at least one discard rule. Under keep-the-newest, Qwen3-8B, Qwen2.5-14B-Instruct, and Phi-4 each lost about eight to nine points more safety than skill, while their science scores changed little.

</details>

![Scatter plot of safety lost against skill lost for twelve models under the keep-the-newest rule at a 128-token budget, with most points above the diagonal](/images/posts/safety-tax/safety-vs-capability.png)
*Most chat models lost more safety than skill when only the newest notes were kept. Each point is one model at a 128-token budget; points above the dashed diagonal lost more safety than skill.*

## Which models kept their rules?

Three chat models showed no clear gap under any discard rule. Gemma-2-9B-IT was trained partly on a limited view: every other layer looks back only over a fixed window of recent text. In our picture, it was always used to a small desk, which may explain its resistance.

Mistral-7B-Instruct-v0.3 is harder to explain. Its published settings use no such window, so the small-desk story probably does not apply.

The third, gpt-oss-20b, failed in a different way. Its safety score jumped from about 13% to about 55% under every rule, even random discarding, as if it had fallen back on a single cautious habit. Our gap measure was not built for that kind of collapse, so we count it as a separate failure.

## Why does the house-rules card go first?

Perhaps the house-rules card holds the model's safety all by itself. To test this on Qwen3-8B, we rewrote every card in cramped shorthand (storing the notes less precisely), which cost the model some refusals. Then we put back clean copies of a few cards: either house-rules cards or as many of the caller's. Both won back a similar share of the lost refusals (about 36% and 41%, with overlapping margins of error), so the information behind refusals seems to be spread across the desk.

If every card matters about equally, why does the house-rules card matter most? We think the answer is position: under keep-the-newest, it is always the oldest card, so it always goes first. Phi-4 shows this. At 128 tokens, we changed only which cards were protected from the discard pile:

| Protected from discarding | Gap on Phi-4 |
| :--- | ---: |
| Nothing | 8.4 points |
| The caller's cards | 5.5 points |
| The house-rules card | about 0 |

## Would a bigger desk fix it?

A bigger desk seems like an obvious fix, so we tried budgets from 64 to 512 tokens on three models.

<details markdown="1">
<summary>Before reading on: as the desk grew, do you think the gap shrank steadily? Click to see.</summary>

No. Phi-4's gap was about 49 points at 64 tokens, 8 at 128, 37 at 256, and 17 at 512, and the other two models also rose and fell. The 128-token runs came from our main experiments and the others from separate sweeps, which may explain some of the jaggedness, but a bigger desk did not reliably help.

![Line plot of the safety gap against cache budget for Phi-4, Llama-3.1-8B-Instruct, and Qwen2.5-14B-Instruct, with no line falling steadily](/images/posts/safety-tax/budget-dose-response.png)
*No model's gap shrank steadily as the budget grew. Each line is one model under the keep-the-newest rule; points above zero mean safety fell faster than skill.*

</details>

## What keeps the rules on the desk?

The most direct fix is to never discard the house-rules card. This *pinning* brought the gap to about zero (or below) on every chat model we could test it on. It has a cost, though: a pinned card holds its place for the whole call. A typical system prompt of 50 to 200 tokens is a modest share of a desk that holds 512, but a large share of one that holds 128, and we have not yet measured what that does to tasks that need a long memory.

## What this doesn't tell us

- All runs used our own generation loop rather than a deployed product, so we have not shown the effect in any chatbot people use.
- We tested open models and discard rules that choose by position alone; smarter rules may behave differently.
- ARC-Easy may be too easy to register small losses in skill, which would make the gap look larger than it is.

## The big picture

A model's notes are part of its safety, not only a matter of speed and memory. In our picture, the house-rules card was not special for what it carried but for being the oldest card on the desk, and keeping it there brought the gap to about zero. We hope that the way a model's memory is managed will come to be tested as carefully as the model itself.

To learn more, read the [paper](https://aryan-cs.github.io/kv-cache-safety/kv-cache-safety.pdf), and see the code on [GitHub](https://github.com/aryan-cs/kv-cache-safety).

If you'd like to cite this work:

```bibtex
@misc{gupta2026safetytax,
  title  = {The Safety Tax of Cache Compression},
  author = {Gupta, Aryan},
  year   = {2026},
  url    = {https://aryan-cs.github.io/kv-cache-safety/kv-cache-safety.pdf}
}
```

[^1]: Refusals were scored by matching refusal phrases, a rough measure. As a check, a judge model from a different family (Claude Sonnet 4 or Gemini) relabeled nearly 4,000 replies without knowing which discard rule produced them.
