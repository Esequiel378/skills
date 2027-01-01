# Skills

My personal [Claude Code](https://claude.com/claude-code) agent skills, centralized in one repo so they're version-controlled, shareable, and edited in one place.

Each skill is a self-contained folder under [`skills/`](./skills) with a `SKILL.md` (plus any supporting files the skill needs). Procedural sections follow [`STYLE.md`](./STYLE.md).

## Skills

| Skill | What it does |
| --- | --- |
| [`architecture-improve`](./skills/architecture-improve/SKILL.md) | Scans a codebase (weighted to recent git hot spots) for shallow modules worth deepening, renders the candidates as a visual HTML report with before/after diagrams, then grills through the one you pick via `plan-grill`. Manual-only (`/architecture-improve`). Adapted from Matt Pocock's [`improve-codebase-architecture`](https://github.com/mattpocock/skills/blob/main/skills/engineering/improve-codebase-architecture/SKILL.md). |
| [`architecture-review`](./skills/architecture-review/SKILL.md) | Blunt principal-architect review of an architecture doc / RFC — severity-tagged findings across 7 dimensions and a stage-fit verdict. |
| [`batch-orchestrate`](./skills/batch-orchestrate/SKILL.md) | Lead skill for a batch of tickets — groups them into lanes, routes a model per ticket, dispatches one worker per ticket in its own worktree, verifies each, then merges every lane (Orca, at home, Claude or Codex workers) or opens stacked PRs (Workflow, at work). Replaces Tickforge's `/batch-run`. |
| [`bug-diagnose`](./skills/bug-diagnose/SKILL.md) | Diagnosis loop for hard bugs and perf regressions — no hypothesis until a fast, deterministic command goes red on the exact symptom; then minimise, rank 3–5 falsifiable hypotheses, instrument with tagged logs, fix behind a regression test, clean up. Vendored from Matt Pocock's [`diagnosing-bugs`](https://github.com/mattpocock/skills/blob/main/skills/engineering/diagnosing-bugs/SKILL.md). |
| [`codebase-design`](./skills/codebase-design/SKILL.md) | Shared deep-module vocabulary — module, interface, depth, seam, adapter, leverage, locality — plus the deletion test, dependency categories for deepening, and a design-it-twice parallel sub-agent pattern. Vendored from Matt Pocock's [`codebase-design`](https://github.com/mattpocock/skills/blob/main/skills/engineering/codebase-design/SKILL.md). |
| [`commit-write`](./skills/commit-write/SKILL.md) | House convention for commit messages and PR titles — `type(scope): summary` where the scope is the ticket or the app, the repo-invented `prefactor` type, and the squash-merge fact that a PR title becomes the permanent commit subject. Distilled from 240 real PRs. |
| [`domain-modeling`](./skills/domain-modeling/SKILL.md) | Builds and sharpens a project's domain model as you design — challenges terms against a `CONTEXT.md` glossary, stress-tests concepts with edge-case scenarios, captures resolved terms inline, and offers ADRs only for hard-to-reverse decisions. |
| [`material-audit`](./skills/material-audit/SKILL.md) | Audits a project against outside material (repos, videos, posts, docs): traces every claim to its exact spot in the source, trials the ones that matter in a scratch copy, and publishes one Claude Artifact with measured before/after deltas, gaps, ranked improvements and what to skip. |
| [`options-iterate`](./skills/options-iterate/SKILL.md) | Standardizes the generate → review → re-roll loop for options the user must judge (images, audio, 3D models, text, UI): each round goes up on the review page it ships, as a Claude Artifact or on this PC, with today's version beside the candidates, stable candidate ids, accept / close / reject verdicts and a plain-text feedback format. The page is a start you can change. |
| [`plan-grill`](./skills/plan-grill/SKILL.md) | Stress-tests a plan or design by interrogating decisions branch-by-branch before implementation. |
| [`plan-map`](./skills/plan-map/SKILL.md) | Charts work too big for one agent session as a map of decision tickets on GitHub — destination, fog of war, blocking edges, one ticket resolved per session. Adapted from Matt Pocock's [`wayfinder`](https://github.com/mattpocock/skills/blob/main/skills/engineering/wayfinder/SKILL.md). |
| [`pr-comments-address`](./skills/pr-comments-address/SKILL.md) | Triages a PR's unresolved review comments — accept / descope / move (stack-aware) / reject with evidence — cross-validates contested ones with `pr-review`, fixes accepted ones in the working tree. Never commits, pushes, or replies. |
| [`pr-comments-draft`](./skills/pr-comments-draft/SKILL.md) | Loads the review comments from the current chat, usually a `pr-review` run plus edits, onto the PR as a pending review. Maps each comment to a diff line, appends to an existing pending review if there is one. Never submits. |
| [`pr-describe`](./skills/pr-describe/SKILL.md) | Writes and reviews PR *bodies* in the team's measured house style — no headings, no checklists, empty when the title suffices — with stack/merge-order coordination and pasted evidence instead of a test plan. |
| [`pr-orchestrate`](./skills/pr-orchestrate/SKILL.md) | Sequences the other skills into one gated pipeline — ticket to review-ready PR: gates on an INVEST-complete ticket, drives TDD, runs `pr-review` in fix mode until clean, then prepares the PR. |
| [`pr-review`](./skills/pr-review/SKILL.md) | Fans out six review lenses in parallel over one diff — `code-review` ∥ `ponytail-review` ∥ `security-review` ∥ `pr-review-po` ∥ `pr-review-sl` ∥ `pr-review-az` — then reconciles them into one ranked list. Shows you draft PR comments to post by hand; hands a calling skill or subagent the ranked list. Fixes only when asked. |
| [`pr-review-az`](./skills/pr-review-az/SKILL.md) | Craft-and-correctness review lens — type-system lies, error values over exceptions, naming/comment hygiene, schema back-compat — each finding taught with the rule behind it. Approves with follow-up tickets instead of blocking. |
| [`pr-review-po`](./skills/pr-review-po/SKILL.md) | Review lens that hunts silent failure modes, tests that prove nothing, type lies, and drift risks. Cites evidence, hedges honestly, keeps blockers rare and explicit. |
| [`pr-review-sl`](./skills/pr-review-sl/SKILL.md) | Terse staff-architect review lens — interrogates the design rather than the syntax: wrong layer, wrong name, wrong schema, scope creep. Socratic, minimum words. |
| [`prompt-improve`](./skills/prompt-improve/SKILL.md) | Rewrites a raw, vague prompt into a sharp one grounded in the current project, shows the rewrite, then executes it. Logs every run; a periodic review tunes the skill over time. |
| [`prompt-improve-game`](./skills/prompt-improve-game/SKILL.md) | Expands a short game-dev prompt into a session brief that runs for hours unattended: grounded in the repo, with the developer's edges filled — a measurable target, in-game self-checks, the asset pipeline, the recommended-option rule, review checkpoints, merge and demo at the end, progress updates. Then executes it. |
| [`prototype-build`](./skills/prototype-build/SKILL.md) | Builds a throwaway prototype to answer one design question: a single-file HTML logic demo for state models, or several switchable UI variations on one route. Vendored from Matt Pocock's [`prototype`](https://github.com/mattpocock/skills/blob/main/skills/engineering/prototype/SKILL.md). |
| [`release-scaffold`](./skills/release-scaffold/SKILL.md) | Sets up a button-started release on GitHub or Forgejo — the version computed from the tags (bump + rc, never backwards) by a tested tool, the tag made only when the release publishes, checks gating the build, and the version stamped into the binary. Ships the tool and both workflows as templates. |
| [`retro`](./skills/retro/SKILL.md) | Runs a retrospective on a coding session and proposes improvements to the agent's environment — navigation pointers, automated checks, reviewer standards, steering-file no-ops, tool economy — ranked by severity. Manual-only (`/retro`). Vendored from Matt Pocock's [`retro`](https://github.com/mattpocock/skills/blob/main/skills/engineering/retro/SKILL.md). |
| [`rfc-review`](./skills/rfc-review/SKILL.md) | Reviews someone else's spec, design doc, or RFC and drafts the comments you post on it — sixteen lenses plus three persona lenses (`rfc-review-jz` ∥ `rfc-review-bz` ∥ `rfc-review-ac`), an edge-case walk, every finding verified against the doc, then pushback, descoping proposals, and gaps written for senior technical authors and run through `unslop`. Never posts. |
| [`rfc-review-ac`](./skills/rfc-review-ac/SKILL.md) | Requirements-first RFC review lens — what users actually need, how options will be judged, who owns the new infra, whether a generic piece already does it. Quotes a dodged answer back and asks again. |
| [`rfc-review-bz`](./skills/rfc-review-bz/SKILL.md) | Terse lowercase RFC review lens — makes the doc state its reasoning, interrogates the permission and access model, challenges new tables and special cases, trims meta commentary. |
| [`rfc-review-jz`](./skills/rfc-review-jz/SKILL.md) | Mechanism-precision RFC review lens — corrects how the system actually behaves, names the primitive that already exists, guards what is hard to reverse. |
| [`spec-write`](./skills/spec-write/SKILL.md) | Writes the spec a lead hands a worker subagent — a settled design, an isolated worktree, commands that prove done, explicit out-of-scope and stop-and-ask rules, and which skills the worker may run — then verifies the worker's report against the diff before believing it. Dispatches through Orca's supervised workers when run inside Orca. |
| [`sql-review`](./skills/sql-review/SKILL.md) | Holds all SQL — migrations, schemas, queries, `sqlc` config — to the house database standards. One checklist drives both modes: reviewing flags deviations, writing avoids them. |
| [`tdd`](./skills/tdd/SKILL.md) | Test-driven development with the red-green-refactor loop. |
| [`ticket-write`](./skills/ticket-write/SKILL.md) | Turns a rough idea into a great, INVEST-complete ticket in the team's house format — slices big asks into independently-shippable vertical slices, then offers to create it in the connected tracker. |
| [`unslop`](./skills/unslop/SKILL.md) | Edits prose to strip AI tells — filler, AI vocabulary, em dashes, passive voice, mannered phrasing — against 30-odd numbered rules. Manual-only (`/unslop`). Vendored from Cursor's [`pstack`](https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md). |
| [`work-verify`](./skills/work-verify/SKILL.md) | Evidence before claims — run the command that proves "done", "fixed", or "passing" and read its output before saying so, including after a subagent reports success. Vendored from Jesse Vincent's [`superpowers`](https://github.com/obra/superpowers) `verification-before-completion`. |

## Install

### Local (symlink — recommended for the author)

Symlinks each skill into `~/.claude/skills/` (Claude Code) and `~/.agents/skills/` (Codex), so both CLIs pick them up and editing a skill here is instantly live:

```bash
make install          # or: ./scripts/link-skills.sh
```

Safe to re-run. It also prunes symlinks left behind by renamed or deleted skills, and migrates any `~/.claude/` data directory whose skill was renamed — so pulling and running `make install` is all another machine needs. It also installs or upgrades [graphify](https://github.com/Graphify-Labs/graphify) with `uv` and refreshes its skill for both CLIs. To keep a repo's graph current, run `graphify hook install` once in that repo.

### As a Claude Code plugin

This repo ships a [`.claude-plugin/plugin.json`](./.claude-plugin/plugin.json), so it can be installed as a plugin (e.g. via a marketplace entry pointing at this repo, or by cloning and adding it as a local plugin).

## Media MCP

`make install` registers a user-scope `media` MCP server (the [arrstack-mcp](https://github.com/Esequiel378/arrstack-mcp) tools for Seerr, Radarr, Sonarr and qBittorrent) that launches [`scripts/media-mcp`](./scripts/media-mcp), and merges its tool permissions into `~/.claude/settings.json`. It needs `claude` and `python3` on `PATH`, and re-running is safe.

Secrets are never written to disk. On `ws-esequiel` the launcher sources `/run/ws-secrets/media.env`. On the Mac it decrypts the `media` section of `$ZX_SERVER_DIR/secrets/secrets.yaml` (default `~/Projects/personal/nix-server`) with `sops`, so that checkout must be current. With neither source it exits with one line saying so.

Permissions: read-only tools and Seerr requests are allowed, tools that change the qBittorrent queue, categories, tags or quality config are denied, and every other write prompts. The lists live in the media MCP section of [`scripts/link-skills.sh`](./scripts/link-skills.sh).

To upgrade the MCP, bump `ARRSTACK_MCP_REF` at the top of `scripts/media-mcp`.

## Utilities

```bash
./scripts/list-skills.sh   # print each skill's name + description
```

## License

[MIT](./LICENSE)
