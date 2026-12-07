---
name: prompt-improve-game
description: Use when a game-development session starts from a short prompt — a new enemy, feature, art or model, lighting, terrain, audio, performance or playtest fix in a game repo — and the session should run for hours without the developer. Triggers on "/prompt-improve-game", "expand this for the game", "brief this game session", or a terse game task handed over before a long autonomous run.
---

# Improve a Game Prompt

A fresh agent grounds repo facts well on its own. What it lacks are the
developer's edges, and it fills them with the wrong defaults: it won't merge,
it leaves art as a placeholder, it narrows scope, it sets a vague look target,
it saves every judgment for the final message, and it goes silent for hours.
The developer then types those edges mid-session, one interruption at a time.
This skill writes them into the opening prompt instead.

The output is a **session brief**: the short prompt expanded into the template
below, grounded in the repo, with every slot filled.

## Steps

1. Read the raw prompt: everything after the skill name.
2. Ground it in the repo. Stop once each template slot has an answer.
   - Run `git fetch`. If the checkout is behind its remote default branch, ground on the remote branch: `git log origin/<default>`, `git show origin/<default>:<path>`. A local checkout can be hundreds of commits stale.
   - Read `CLAUDE.md`, `CONTEXT.md` and the design-doc section the task touches.
   - If the prompt names a ticket, read it and its state (open or closed). Quote its acceptance text.
   - Check each acceptance item against the current code. Mark the items the code already contradicts as stale.
   - Find the systems, assets and tests to reuse. Name their paths.
   - Find how to run the game, capture a screenshot and run a benchmark.
   - Find the asset pipeline: generators, ComfyUI or Verdict projects, Blender scripts, project skills.
3. If the project's `CLAUDE.md` has a `## Session defaults` section, read it. Its rules override the defaults table.
4. Fill the template. Every slot is required.
   - Infer each slot from the prompt and step 2.
   - If a slot cannot be inferred, write the default from the table. Mark it `(default)`.
   - Turn each vague quality word into a target with a number or a reference. "Too dark" becomes a luma range at named views.
   - Take each target's units from the code or test that measures it. Measure the current value first when you can.
5. If neither the prompt nor the repo gives a Purpose or a Target, ask one AskUserQuestion round. Ask at most four questions. Put the recommended option first.
6. Show the brief under the heading `Session brief:`. Add one line: `Defaults applied: <slots marked (default)>`.
7. Execute the brief. Run any skill that applies, such as `pr-orchestrate`, `batch-orchestrate` or `spec-write` for workers.

## Defaults

| Slot | Default |
| --- | --- |
| Decisions | Take the recommended option at every decision point and keep working. Log each decision with its alternatives. Never block on a question. |
| Scope | End to end: wired into the game, the bake and the client, with real assets. "Every" or "all" over a large set means a representative sample finished within hours. |
| Assets | Make real art and audio with the project's asset pipeline. If the pipeline fails twice on one asset, use a placeholder and report it. |
| Review | Taste calls (look, sound, feel) go to the user as options on one artifact per checkpoint. Keep working on unblocked parts meanwhile. An approved pick is fixed: never regress it. |
| Self-check | Before showing a result, check it in game at the judging conditions. Drop any result you judge bad. |
| Done | Merge after the project's gate passes. Leave a demo the user can launch and play. Stop servers and remove worktrees the session created. |
| Progress | Post one status line after each milestone. Post one before any step expected to run longer than 15 minutes. |

## Template

```markdown
# <goal in one line>

## Purpose
<What the player should feel or be able to do, and why it matters to the game.>

## Current state
- Reuse: <systems, assets, tests, with paths>
- Stale: <ticket or doc claims the code already contradicts, or "none found">

## Scope
- In: <the end-to-end slice>
- Out: <named exclusions>

## Judged by
- Target: <a number or a reference: luma range, fps at a preset, triangle budget, reference images, a real-world look>
- Conditions: <world or scene, preset, resolution, time of day, weather, camera>
- Self-check before showing: <the checks from the table below that fit this task>

## Resources and limits
<Asset tools allowed, budgets (pack size, VRAM, triangles), cost rules, machine rules such as the GPU lock or no benchmarks under load.>

## Decisions
Take the recommended option at every decision point and keep working.
Log each decision and its alternatives in <the PR body or a decision log path>.
Bring the user only taste calls, through Review.

## Review
<Where and when the user judges: the options artifact, the playable demo, the checkpoints.>

## Done when
<Gate commands and their passing output. In-game evidence. Merge, demo and cleanup per the Done default.>

## Progress
<Status cadence.>
```

## Self-checks by task type

| Task | Check before showing |
| --- | --- |
| Lighting, look, post-processing | Luma or exposure numbers at fixed views. Screenshots at the judging conditions. Compare with the reference. |
| Models, characters, creatures | No holes. Normals and winding correct. Front, side and back views. Animated in game. Scale against the player. Matches the approved concept. |
| Textures, terrain, foliage | Tile 3×3 and look for repeats. Near, mid and far views. Slopes and edges. |
| Performance | Same benchmark before and after, on a quiet machine. p50 and p99 per preset. |
| Gameplay, levels, dungeons | Walk it end to end in game. Collision, falls, reachability, no overlaps or z-fighting. |
| Audio | One listenable file per option. Several takes for repeated sounds. |
| Release, build | Launch the build from a clean folder. |
| Iteration on approved work | Diff against the last approved round. Approved parts stay unchanged. |

## Common mistakes

| Mistake | Fix |
| --- | --- |
| "Do not merge" or "do not push" in the brief | Use the Done default unless `## Session defaults` says otherwise |
| Placeholder art when an asset pipeline exists | Name the pipeline in Resources; apply the Assets default |
| "Make it readable" as the target | A number or a reference at named conditions |
| Judgments saved for the final message | Review checkpoints with an options artifact |
| "Ask the developer if unsure" | The Decisions slot: recommended option, logged |
| A ticket's acceptance text copied as-is | Check it against the code; list stale items |
| "X doesn't exist yet" from a stale local checkout | Fetch first; ground on the remote default branch |
| Scope trimmed to the smallest slice | The Scope default: end to end |
