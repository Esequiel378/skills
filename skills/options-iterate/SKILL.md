---
name: options-iterate
description: Use when the user must pick or steer between generated options and will iterate on them — images, audio, 3D models, text, UI variations, names, palettes. Triggers on "/options-iterate", "show me options", "give me a few variations", "let me pick", "another round", "re-roll", or any task where you are about to produce two or more alternatives for the user to judge. Puts each round on one review page, as a Claude Artifact or on this PC, takes the user's pick and note per asset, and re-rolls from the notes until one is accepted.
---

# Options Iterate

You make candidates, the user judges them on a review page, and their notes drive the next round. This skill fixes the **protocol** — the words, the ids, the verdicts, the feedback format, the re-roll rules — and ships the **page**, in [`page/`](page/index.html). Every review starts from that page: the user learns it once, and no round is spent designing another.

The page is a start, not a cage. Verdict, the desktop app that tried to own this loop, had a fixed viewer and a fixed schema that could not keep up with what each review needed. This page is one plain HTML file. If it stops a review from showing the candidates well, change your copy and keep its look.

## Words

- **Asset**: the thing the rounds converge on (a logo, a creature cry, a settings screen). One sentence names it.
- **Candidate**: one option put up for judging. Its id is `r<round>-<letter>`, such as `r2-b`. Each asset starts again at `a`. An id is never reused or re-pointed.
- **Now**: the version in use today, shown beside the candidates. It is not a candidate and has no letter. The user may keep it.
- **Round**: one set of fresh candidates for an asset, built from the notes on the round before.
- **Verdict**: the user's **accept**, **close** or **reject** on a candidate. Close means almost: re-roll it, and the note is the change.
- **Note**: the user's free-text direction, on one candidate or on the whole round.

## 1. Frame the round

1. Name the asset in one sentence.
2. Name the question the user is judging in one sentence.
3. If no candidate can be made without a missing input, block on that input. Otherwise do not ask: let round 1 be the question.
4. Pick the count of new candidates. Default to 4.
5. In round 1, spread the candidates across different directions. In later rounds, narrow around what the notes kept.

## 2. Generate

1. If the project has its own generator, use it.
2. If you can make the medium yourself (text, SVG, HTML and CSS, code), make it yourself.
3. If the medium needs a model the project lacks, use the shared ComfyUI at `https://comfy.litoral.lat`. It answers only on the tailnet.
4. If no source can make the medium, say so. Never substitute another medium silently.
5. If generation spends money, block before the round. State the candidate count and the cost.
6. Save each round to its own folder inside the page folder: `~/options/<project>/<asset>/r<n>/`, outside the repo. If the project keeps its rounds elsewhere, copy the files in.
7. Write each candidate's recipe to `recipes.md` in that folder: prompt, seed, parameters, source files.
8. Open every candidate before publishing. Look at each image. Check each audio file has a duration.
9. If a candidate is broken, regenerate it. Never put up a candidate you have not checked.

## 3. Build the page

One page holds every asset of the project. The page folder, `~/options/<project>/`, holds `page.json` and the rounds. `<skill>` is this skill's directory. On Windows, type `python` instead of `python3`.

1. Write `page.json` in the page folder, in the shape below.
2. Run `python3 -I <skill>/page/serve.py <page folder> --check`. If it lists a fault, fix it and run it again.
3. If you have the Artifact tool, run it again with `--static`. It writes `index.html` and lists the files that page needs.
4. Publish that `index.html` with the listed files in the `files` map. Publish every round from the same path, so the URL stays the same.
5. If you have no Artifact tool, run `python3 -I <skill>/page/serve.py <page folder>` in the background. It takes the first free port from 8765 on and prints the URL. It answers only on this PC. If the page is already up, do not start a second one.
6. If you can drive a browser, open the page. Look at one asset of each medium: `#<id>` after the URL opens that asset.

```json
{
  "title": "The Lantern",
  "groups": [{
    "name": "Look",
    "assets": [{
      "id": "sign", "round": 2, "title": "The inn sign",
      "when": "Hangs over the door, seen from across the street at dusk.",
      "ask": "Which one would you walk towards?",
      "asked": "warmer, and no beer",
      "back": "#14332e",
      "now": {"files": [{"path": "sign/now.svg"}]},
      "candidates": [
        {"id": "r1-c", "files": [{"path": "sign/r1/r1-c.svg"}], "recipe": "SVG: a lantern, straight lines"},
        {"id": "r2-a", "files": [{"path": "sign/r2/r2-a.svg"}], "recipe": "r1-c with an amber flame"}
      ],
      "claude": "r2-a reads best at a distance."
    }]
  }]
}
```

| Field | Holds |
| --- | --- |
| `when` | Where the user meets the asset |
| `ask` | The question they judge |
| `asked` | From round 2: their note on the last round, word for word |
| `back` | For pictures and video: the colour they are seen against in use |
| `now` | Today's version. If there is none, `{"none": "There is no sign today."}` |
| `files` | One file, or a set shown or played together. Each may have a `name`, and a `loop` that is `true` |
| `text` | For words: the text itself, instead of `files` |
| `height` | For `.html` files: their height on the page, in pixels |
| `recipe` | What you asked the generator for |
| `claude` | Your own view, in at most one line |

The file's extension picks how the page shows it: pictures, audio, video, or an `.html` file that runs live.

- Show all candidates of the round under the same conditions: same size, same background, same sample content.
- If an asset has a version in use today, always put it in `now`.
- If a candidate is a set (an icon set, four takes of one footstep), give it every file of the set.
- Put the styles, scripts and pictures of an `.html` candidate inside its file. It runs apart from the page and loads nothing beside it.
- If the medium is none of these, show a pre-rendered image or video of it. Show a 3D model as a video of it turning.
- If the last round had a close candidate, list it first, under its original id. The page shows `r2-a` as A in round 2, and an older id in full.
- Never preselect a pick. Your own view goes in `claude`, and nowhere else.
- If a media file is over the publish limit, publish a smaller copy. Keep the original in the round folder.
- If the page cannot show the candidates well, copy `page/` into the page folder. Change that copy. Run its `serve.py` from then on.
- Before you change the page's design, run `artifact-design`. If it needs more than static HTML and media files, run `artifact-capabilities`.

The page writes the feedback, one block for each asset that has a pick or a note:

```
options-iterate sign round 2
r2-a: accept
options-iterate motto round 2
r2-b: close — warmer, keep the rhythm
options-iterate door round 1
round: all four sound like a cupboard
```

| The user | The page writes |
| --- | --- |
| picks a candidate | `r2-a: accept` |
| picks a candidate and writes a note | `r2-b: close — <note>` |
| only writes a note | `round: <note>`: every candidate is rejected |
| keeps today's version | `now: accept`, or `now: close — <note>` |

## 4. Hand over

1. Show the URL.
2. Say what differs between the candidates and what you are asking. Use three lines or fewer for the whole page.
3. If you serve the page, run `python3 -I <skill>/page/serve.py <page folder> --wait` in the background. It ends when the user presses "I'm done for now", and prints the feedback.
4. Block on the user's feedback.
5. Take feedback in any form: the pasted text, a loose chat reply ("b but warmer"), or comments on the artifact.
6. If the user of a served page answers in the chat, read `feedback.txt` in the page folder. Each block names the round it is about.
7. If the publish result says this session watches the artifact, read new comments with `ArtifactComments`.
8. Map every piece of feedback to a candidate id. If one reference is ambiguous, ask about that one only.

## 5. Re-roll

1. If a candidate is **accepted**, the asset is done. Export its full-quality file to where the project uses it. Show the path.
2. If **Now** is accepted, the asset is done. Change nothing.
3. If more than one candidate is accepted, ask which one ships.
4. If a candidate or Now is **close**, start from its recipe or its file. Change only what the note names. If the note names only a feeling, reach for it another way in each candidate.
5. If a candidate is **rejected** with a reason, keep that trait out of the whole next round.
6. If a candidate has no verdict, drop it.
7. If the feedback is a round note alone, apply it to every new candidate.
8. If every candidate is rejected with no note, ask one question: what is missing.
9. If three rounds pass with no close and no accept, stop generating. The brief is wrong, not the candidates. Ask what the asset must do.
10. Otherwise return to step 1 with the next round number. Rewrite that asset in `page.json`, with its new `round` and the user's note in `asked`.

An open served page shows a new `page.json` within 15 seconds.

## Guardrails

- Never accept a candidate on the user's behalf.
- Never change a published candidate in place. It is published once the user has the URL. A changed candidate gets a new id.
- Keep every round folder until the asset is accepted.
- Never write `picks.json` or `feedback.txt`. The page owns them.
- Stop the page's server and its `--wait` once every asset is accepted.
- If the user asks for something this protocol does not cover, do what the review needs. Then tell the user what you changed.
