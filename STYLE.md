# Style

Skill files are read by an agent, not a person. The failure mode isn't
misunderstanding — it's dropping a clause from an overloaded sentence, or
silently picking one meaning when a term drifts. These rules are the procedural
half of [ASD-STE100](https://www.asd-ste100.org/) (Simplified Technical English),
which exists for exactly that failure mode.

## Scope

Rules 1–4 apply to **procedural** text only: numbered steps, pipeline stages,
checklists, guardrails — anything the agent executes.

**Descriptive** text (rationale, "what good looks like", worked examples) is
exempt. Vivid phrasing there is steering signal, not noise. Keep it.

Good: `Run ticket-write to sharpen it. Block on the user's confirmation before
continuing.`

Bad: `Write the PR body via pr-describe, then ensure the branch is committed
and show the user the command that would open it.`

## Rules

1. **One instruction per sentence.** Imperative, active voice. Two verbs joined
   by "and" or ";" is two sentences.
2. **≤20 words per procedural sentence.** Descriptive prose gets 25, and nobody
   counts.
3. **One term, one meaning.** Use the glossary below. Never reach for a synonym
   for variety.
4. **Condition before instruction.** "If on `main`, create a branch" — not
   "create a branch, if on `main`". The agent acts on the first clause it reads.

Explicitly **not** adopted from STE: the approved-vocabulary dictionary, the
`-ing` ban, the ban on metaphor. They serve a human reader in a second language,
which is not the reader here.

## Skill names

`{entity}-{action}`, optionally `-{variant}`. The entity comes first so related
skills share a prefix and sort together: `pr-review`, `pr-review-po`,
`pr-describe`, `pr-comments-address`. The action is a bare verb — *review*,
*describe*, *address*, *improve*, *write* — never a noun (`pr-describe`, not
`pr-description`).

The directory name, the `name:` frontmatter field, and the slash command are the
same string. A skill named after an established methodology (`tdd`) keeps that
name; there is no entity to put in front of it.

Renaming a skill breaks four things beyond the directory: the `name:`
frontmatter, any `"/old-name"` trigger in a `description:`, cross-reference
links in other skills, and `.claude-plugin/plugin.json`. If the skill owns a
data directory under `~/.claude/`, add a `migrate_data_dir` line to
`scripts/link-skills.sh` so other machines fix themselves on `make install`.

## Verb glossary

| Verb | Means |
| --- | --- |
| **run** `<skill>` | Invoke another skill |
| **dispatch** | Spawn a subagent |
| **read** `<file>` | Load a file into context |
| **ask** | Put a question to the user and continue |
| **block** | Stop and wait for the user's answer |
| **show** | Print output to the user |
| **name** | Cite a concrete path, section, or line |
| **decide by default** | Take the recommended option without asking, then record it |
| **queue** | Create a ticket for a blocker and continue other work |

Not: *fire*, *drive through*, *chain*, *load* (for skills), *follow ... exactly*
(for files — that's **read**).

## Noun glossary

| Noun | Means |
| --- | --- |
| **ticket** | The unit of tracked work, in any tracker |
| **diff** | The change under review |
| **finding** | One defect or objection a review produces |
| **owned repo** | A repo on a Forgejo host, or a `github.com` repo whose owner is `Esequiel378` |
| **question set** | Every must-ask question for a ticket, sent as one numbered message |

A tracked work item is a **ticket** — never a *story*, *user story*, or *issue*.
`ticket-write` keeps *User story* and *Technical story* only where they name the
two ticket **types**; everywhere else the noun is *ticket*.

## Decide-by-default blocks

A skill that adopts the decide-by-default rule copies these blocks verbatim.
Do not reword them per skill.

**Sort**
> Sort every open decision. If it is irreversible, block. If it changes scope or destination, block.
> If it spends money, block. If it touches secrets or credentials, block.
> If it is a taste call on something users see, block. Otherwise decide by default.

**Record**
> Add each default to "Decided by default". Write the choice, the alternative rejected, and one line of why.
> Put the list in the ticket resolution comment. Put the same list in the PR body.

**Queue**
> If a blocking criterion appears mid-run, queue it instead of blocking.
> If no default exists because an input is missing, queue a ticket naming the missing input.
> Continue with other work.

**Question set**
> At planning time, collect every must-ask question. If the question set is nonempty, send it as one numbered message.
> If the question set is nonempty, block until the user answers.

**Ownership**
> Run `git remote get-url origin`. If the host is a Forgejo host, the repo is owned.
> If the host is `github.com` and the owner is `Esequiel378`, the repo is owned.
> Otherwise the repo is not owned. If you cannot tell, treat it as not owned.
> If the repo is not owned, apply these restrictions:
> Never merge. Never deploy.
> Block on the user's approval before each PR, comment and ticket.
> An approved PR covers the push of its branch. Never push without an approved PR.
> Block on the user's approval before each remote label or branch creation.
> Block on the user's approval before each remote ticket or PR update.
> Keep maps, queued tickets and "Decided by default" lists in local files outside the repo.
> For Jira or Linear projects, apply the same restrictions.

The Ownership block overrides the other four. A skill that pushes, opens a PR, comments,
creates a ticket, merges or deploys copies it.
