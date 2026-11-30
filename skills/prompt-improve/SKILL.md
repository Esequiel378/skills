---
name: prompt-improve
description: Use when the user hands you a rough, vague, or messy prompt and wants it sharpened before acting — triggers on "improve this prompt", "fix my prompt", "/prompt-improve", "clean up this request", or any raw instruction handed over for rewriting. Also triggers review mode on "/prompt-improve review", "review my prompt log", "tune prompt-improve". Rewrites the prompt in the context of the current project, shows the rewrite, then executes it.
---

# Improve Prompt

Take a raw, ugly prompt, rewrite it into a sharp one **in the context of this project**, show the rewrite, then carry it out.

## Steps

1. **Read the raw prompt** — everything the user passed after the skill name.

2. **Ground it in the project.** Spend a *cheap* pass on the context that actually changes the rewrite — not a full audit:
   - What is this repo? (README, manifest, top-level dirs)
   - Which files/areas does the prompt touch? Name them.
   - Existing conventions or utilities the task should reuse.

   Stop as soon as you know enough to rewrite well. Don't boil the ocean.

3. **Rewrite the prompt.** A good rewrite makes the implicit explicit:
   - **Goal** — one sentence, unambiguous.
   - **Scope** — what's in, what's out.
   - **Concrete anchors** — real file paths, function names, commands found in step 2.
   - **Constraints & success criteria** — how we'll know it's done.

   Cut filler. Preserve the user's actual intent — improve it, don't redirect it.
   The rewrite is text an agent executes — apply [STYLE.md](../../STYLE.md)'s
   procedural rules (one instruction per sentence, condition before
   instruction) instead of one dense semicolon-chained paragraph.

4. **Show it.** Print exactly:
   ```
   Improved prompt:
   <the rewrite>

   Why: <one line — what was vague and what you pinned down>
   ```

5. **Log it.** Append one JSON line to `~/.claude/prompt-improve/runs.jsonl`
   (create the dir/file if missing) using the Bash tool:
   ```bash
   mkdir -p ~/.claude/prompt-improve
   printf '%s\n' '{"date":"YYYY-MM-DD","raw":"...","improved":"...","note":"..."}' \
     >> ~/.claude/prompt-improve/runs.jsonl
   ```
   The log lives outside the repo (uncommitted) and feeds the review — see
   [review.md](review.md).

6. **Execute** the improved prompt — actually do the work. Run any other skill
   that applies.

## Guardrails

- If the raw prompt is already clear, say so and run it as-is (still log it).
- If grounding reveals the prompt rests on a wrong assumption (file doesn't
  exist, feature already present), state the correction. If a required input is missing, queue a ticket naming it. Continue with other work.
  Otherwise apply the Sort block before executing a corrected prompt.
  If no blocking criterion applies, execute the corrected prompt. Add the correction to "Decided by default". A better prompt isn't a
  wrong one made fluent.
- Never invent file paths or APIs in the rewrite. Anchors must be ones you
  verified in step 2.

## Decide by default

Apply the Sort block to every open decision.

> Sort every open decision. If it is irreversible, block. If it changes scope or destination, block.
> If it spends money, block. If it touches secrets or credentials, block.
> If it is a taste call on something users see, block. Otherwise decide by default.

Apply the Record block to each default.

> Add each default to "Decided by default". Write the choice, the alternative rejected, and one line of why.
> Put the list in the ticket resolution comment. Put the same list in the PR body.

Apply the Queue block when a decision blocks mid-run or an input is missing.

> If a blocking criterion appears mid-run, queue it instead of blocking.
> If no default exists because an input is missing, queue a ticket naming the missing input.
> Continue with other work.

## Review mode

Run this section instead of Steps 1-6 when the user says "/prompt-improve review", "review my prompt log" or "tune prompt-improve".

1. Run `bash ~/.claude/skills/prompt-improve/stats.sh`.
2. Read the output. Note the `since last review` count.
3. If the expansion ratio exceeds 2.5x, treat it as over-expansion.
4. Skim the recent notes for a repeated weakness.
5. Read [review.md](review.md). Do each step in it.
6. If stats and notes show nothing wrong, append the marker and change nothing.

## Getting better over time

Every run is logged to `~/.claude/prompt-improve/runs.jsonl`. Run a review
whenever you see fit — it reads that log, judges which rewrites helped, and
proposes edits to this very file. Instructions: [review.md](review.md).
