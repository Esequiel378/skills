---
name: options-iterate
description: Use when the user must pick or steer between generated options and will iterate on them — images, audio, 3D models, text, UI variations, names, palettes. Triggers on "/options-iterate", "show me options", "give me a few variations", "let me pick", "another round", "re-roll", or any task where you are about to produce two or more alternatives for the user to judge. Puts each round up as one Claude Artifact, takes a verdict per candidate, and re-rolls from the notes until one is accepted.
---

# Options Iterate

You make candidates, the user judges them in an Artifact, and their notes drive the next round. This skill fixes the **protocol** — the words, the ids, the verdicts, the feedback format, the re-roll rules — and nothing about the page. The page is rebuilt every round to fit what is being judged.

That split is the lesson from Verdict, the desktop app that tried to own this loop: a fixed viewer and a fixed schema could not keep up with what each review needed, and hand-built artifacts got better feedback. Keep the words, drop the app. If a rule here stops a page from showing the candidates well, the page wins.

## Words

- **Asset**: the thing the rounds converge on (a logo, a creature cry, a settings screen). One sentence names it.
- **Candidate**: one option put up for judging. Its id is `r<round>-<letter>`, such as `r2-b`. An id is never reused or re-pointed.
- **Round**: one set of fresh candidates for an asset, built from the notes on the round before.
- **Verdict**: the user's **accept**, **close** or **reject** on a candidate. Close means almost: re-roll it, and the note is the change.
- **Note**: the user's free-text direction, on one candidate or on the whole round.

## 1. Frame the round

1. Name the asset in one sentence.
2. Name the question the user is judging in one sentence.
3. If no candidate can be made without a missing input, block on that input. Otherwise do not ask: let round 1 be the question.
4. Pick the candidate count. Default to 4.
5. In round 1, spread the candidates across different directions. In later rounds, narrow around what the notes kept.

## 2. Generate

1. If the project has its own generator, use it.
2. If you can make the medium yourself (text, SVG, HTML and CSS, code), make it yourself.
3. If the medium needs a model the project lacks, use the shared ComfyUI at `https://comfy.litoral.lat`. It answers only on the tailnet.
4. If no source can make the medium, say so. Never substitute another medium silently.
5. If generation spends money, block before the round. State the candidate count and the cost.
6. Save each round to its own folder. If the project has no convention, use `~/options/<project>/<asset>/r<n>/`, outside the repo.
7. Write each candidate's recipe to `recipes.md` in that folder: prompt, seed, parameters, source files.
8. Open every candidate before publishing. Look at each image. Check each audio file has a duration.
9. If a candidate is broken, regenerate it. Never put up a candidate you have not checked.

## 3. Build the page

Run `artifact-design` before writing the page. If the page needs more than static HTML and media files, run `artifact-capabilities`. Those skills own the page contract; this section only says what a review page must do.

- Use one artifact per asset. Publish every round from the same file path, so the URL stays the same.
- If several assets must be judged together (an icon set), give each asset its own section on one page.
- Show the asset, the round number and the question at the top.
- Show every candidate's id next to it, large enough to quote.
- Show all candidates of the round together, under the same conditions: same size, same background, same sample content.
- Render each medium the way it will be used. Images zoom to full size. Audio uses native controls. A 3D model turns. Text reads as set copy. UI runs live at its real size.
- If the page cannot render a medium live, show a pre-rendered image or video of it.
- Give each candidate accept, close and reject controls and a note field. Give the round one note field.
- Never preselect a verdict. Put your own view in at most one line per candidate, labelled `Claude:`.
- Show candidates kept from earlier rounds in a separate strip, under their original ids.
- Assemble the feedback as plain text in the format below. Show it in a selectable text box with a copy button.
- Keep the unsent feedback draft in `localStorage`, inside try/catch.
- Publish media through the Artifact tool's `files` map. Reference each file by its relative path.
- If a media file is over the publish limit, publish a smaller copy. Keep the original in the round folder.

Feedback format, one line per judged candidate, then the round note:

```
options-iterate <asset> round <n>
r2-a: reject
r2-b: close — warmer palette, keep the layout
r2-c: accept
round: all four are too busy
```

## 4. Hand over

1. Publish the page. Show the URL.
2. Say in three lines or fewer what differs between the candidates and what you are asking.
3. Block on the user's feedback.
4. Take feedback in any form: the pasted text, a loose chat reply ("b but warmer"), or comments on the artifact.
5. If the publish result says this session watches the artifact, read new comments with `ArtifactComments`.
6. Map every piece of feedback to a candidate id. If one reference is ambiguous, ask about that one only.

## 5. Re-roll

1. If a candidate is **accepted**, the asset is done. Export its full-quality file to where the project uses it. Show the path.
2. If more than one candidate is accepted, ask which one ships.
3. If a candidate is **close**, start from its recipe. Change only what the note names.
4. If a candidate is **rejected** with a reason, keep that trait out of the whole next round.
5. If a candidate has no verdict, drop it.
6. If the feedback is a round note alone, apply it to every new candidate.
7. If every candidate is rejected with no note, ask one question: what is missing.
8. If three rounds pass with no close and no accept, stop generating. The brief is wrong, not the candidates. Ask what the asset must do.
9. Otherwise return to step 1 with the next round number.

## Guardrails

- Never accept a candidate on the user's behalf.
- Never change a published candidate in place. A changed candidate gets a new id.
- Keep every round folder until the asset is accepted.
- If the user asks for something this protocol does not cover, do what the review needs. Then tell the user what you changed.
