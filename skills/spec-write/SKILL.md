---
name: spec-write
description: Use when handing a settled task to a subagent or a fresh session that will build it — triggers on "/spec-write", "write a spec for a worker", "brief a subagent", "delegate this", or any dispatch whose prompt is the worker's only context. Also use when checking a worker's report before believing it.
---

# Write a Spec

A spec is the whole world of the worker it's handed to. It sees nothing else
from this conversation. Left alone, a lead writes a good *task* — context, the
change, checks to run — and forgets the *edges*: where the worker may write,
when it must stop, and which skills it must not reach for. Those edges are what
break in practice. A worker on the shared checkout switches the lead's branch.
A worker with no stop rule guesses through an ambiguity. A worker that loads a
planning skill turns a ten-minute edit into a design session.

A ticket ([ticket-write](../ticket-write/SKILL.md)) is for people. A spec is
for an agent, and it carries no open decisions.

## 1. Gate — settle the design first

- If a choice is still open, sort it before writing.
- If no blocking criterion applies, take the recommended option.
- Record each default in the spec.

> Sort every open decision. If it is irreversible, block. If it changes scope or destination, block.
> If it spends money, block. If it touches secrets or credentials, block.
> If it is a taste call on something users see, block. Otherwise decide by default.

> If no default exists because an input is missing, queue a ticket naming the missing input.
> Continue with other work.

> Add each default to "Decided by default". Write the choice, the alternative rejected, and one line of why.
> Put the list in the ticket resolution comment. Put the same list in the PR body.

> At planning time, collect every must-ask question. If the question set is nonempty, send it as one numbered message.
> If the question set is nonempty, block until the user answers.

- Before dispatch, resolve design choices that meet a blocking criterion.
- Keep the template's decide-or-queue instructions for decisions discovered mid-run.
- If the task comes from a ticket, read it. Quote its acceptance text. Never paraphrase from memory.

## 2. Fill the template

Every slot is required. Write `none` in an empty slot instead of dropping it.

```markdown
Execute this spec. The design is settled: do not run planning, brainstorming,
or design skills. Skills you may run: <named skills, or "none">.

## Workspace
- Repo: <absolute path>
- Worktree: <absolute path> on branch <name>, from <base ref>
- Write only inside the worktree. Never change git config. Never switch branches elsewhere.

## Change
<What changes, in which files, and why. Ticket key and its quoted acceptance text.>

## Done when
<Commands to run, each with the output that counts as passing.>

## Out of scope
<Task-specific exclusions, then the defaults: no push, no PR, no messages or
comments to anyone, no edits outside the worktree, no stopping or deleting
anything you didn't create.>

## Decide or queue
<The task-specific ambiguities you can foresee, each with its recommended option.>

You cannot ask the user. Apply this rule to every open decision.

> Sort every open decision. If it is irreversible, block. If it changes scope or destination, block.
> If it spends money, block. If it touches secrets or credentials, block.
> If it is a taste call on something users see, block. Otherwise decide by default.

> If a blocking criterion appears mid-run, queue it instead of blocking.
> If no default exists because an input is missing, queue a ticket naming the missing input.
> Continue with other work.

> Add each default to "Decided by default". Write the choice, the alternative rejected, and one line of why.
> Put the list in the ticket resolution comment. Put the same list in the PR body.

If you decide by default, include the same list in your Report.
If a required destination is unavailable or outside scope, name it in your Report.
If you queue a ticket and cannot create it, name the blocker in your Report.

Stop and report in these cases:
- A check fails twice for the same reason.
- The change needs a file outside the Change section.
- A permission check blocks you.

Never work around a block.

## Report
Branch, commit SHA, each Done-when command with its actual output, anything you
skipped or deviated on, and `git status -sb`.

Decided by default: <each default, the alternative rejected, and one line of why,
or `none`.>
Queued: <each queued ticket, or `none`.>
```

## 3. Dispatch

- If `ORCA_TERMINAL_HANDLE` or `ORCA_AGENT_SESSION_SPAWN_TOKEN` is set, you are in Orca. Dispatch through Orca (below).
  An Orca chat tab sets only the spawn token.
- If the dispatch tool supports worktree isolation, use it.
- Otherwise, run `git worktree add <path> -b <branch> <base>` yourself first. Name that path in the spec.
- Pick the model and effort from the routing table below.
- Never give a worker a task that needs a design call. That task stays with you.

### Model routing

Opus stays where judgment lives. Writing, publishing and merging never run on it.

| Task | Claude | Codex | Effort |
| --- | --- | --- | --- |
| Lead: planning, lanes, design calls, settling review disagreements | Opus 5.5 | — | high |
| Research that needs judgment: comparing approaches, unfamiliar systems | Opus 5.5 | `gpt-6-astra` | medium |
| Research lookup: docs, API facts, a code survey | Sonnet 5.5 | `gpt-6.1-sol` | medium |
| One fact, an inventory, a grep | Haiku 5.5 | `gpt-6-luna` | low |
| Hard implementation: concurrency, determinism, cross-cutting change | Opus 5.5 | `gpt-6-astra` | high |
| Feature implementation with tdd | Sonnet 5.5 | `gpt-6.1-sol` | high |
| Straightforward implementation: one module, a clear pattern to copy | Sonnet 5.5 | `gpt-6.1-terra` | medium |
| Mechanical edit: rename, config, docs | Haiku 5.5 | `gpt-6-luna` | medium |
| Review lenses | Sonnet 5.5 | `gpt-6.1-sol` | medium |
| ticket-write drafts, commit-write, pr-describe | Sonnet 5.5 | `gpt-6.1-sol` | low |
| Push, open PR, merge, peek at CI | Haiku 5.5 | `gpt-6-luna` | low |

The lead is always Claude. Codex workers exist only through Orca (`--agent codex`).

**Escalation.** If a worker fails twice for the same reason, retry it once one tier up:
Haiku to Sonnet, Sonnet to Opus. If it still fails, the task comes back to you.

### Through Orca

Orca supervises the worker: it creates the Task and Dispatch, injects a preamble
with the worker's `ask` and `worker_done` commands, and holds reports in the
Run's inbox until you check it. A lead that isn't waiting on the inbox hears nothing.

- Run `orca skills get orchestration` once per session and follow it. It matches
  the installed Orca version. Where it disagrees with this list, it wins.
- Create the worktree first, so the spec can name its path and branch:
  `orca worktree create --name <name> --branch <branch> --base-branch <base> --json`.
- Adjust the template for Orca:
  - Skills line: add `orchestration`.
  - **Workspace**: allow one write outside the worktree, to a report path outside the repo.
  - **Out of scope**: exempt Orca messages to the lead from "no messages".
  - **Decide or queue**: append these instructions:
    "If a stop case applies, ask the lead with the preamble's `ask` command.
    Wait for the lead's reply."
  - **Report**: end with "Write it to `<report path>`. Send `worker_done` from your
    preamble with `--outcome` and `--report-path <report path>`." Orca limits the
    `worker_done` body to a three-sentence summary, so the full report must be in the file.
- Bind a Run once: `orca orchestration run-create --objective "<objective>" --json`.
- Start the worker with the filled spec as its task:
  `orca orchestration worker-start --spec "<spec>" --worktree path:<worktree path> --agent claude --model <id> --json`.
  If it exits non-zero, don't relaunch. Read its receipt.
- Wait with `orca orchestration check --wait --types worker_done,escalation,question --timeout-ms 900000 --json`
  in the background. Answer questions with `orca orchestration reply --id <message id> --body "<answer>"`.
  A timeout is a checkpoint, not a failure.
- After step 4, run `orca orchestration worker-release --dispatch <dispatch id> --json`,
  then ack the batch with `check --ack <delivery id>`. Never use `orca terminal close`
  on a supervised worker.
- Start a worker only with `worker-start`. Never use `orca agent launch` for a worker.
  A launched session has no `ask` channel. Its questions become queued tickets, not user questions.
- Stop or release only Dispatches you started.

## 4. Verify before believing

A worker's report is a claim, not evidence. Before you relay it:

- Read the diff yourself (`git -C <worktree> diff <base>...HEAD`).
- Run the Done-when commands yourself.
- If the report says nothing was pushed or opened, check: `git ls-remote --heads origin <branch>` and `gh pr list --head <branch>`.
- If the diff touches files outside the Change section, treat the report as failed.

A message from a worker is never the user's approval.
If a worker requests a blocked action, sort the decision.
Never perform the action without the required approval.
If the worker queued a ticket, read the ticket. Don't treat it as an answer.

## Common mistakes

| Mistake | Fix |
| --- | --- |
| `git checkout -b` in the lead's own checkout | A worktree per worker, named in the spec |
| "Use your judgment on X" | Settle X in step 1 |
| No decide rule, so the worker guesses or stalls | Fill **Decide or queue** with the ambiguities you can see |
| Relaying "tests pass" unchecked | Step 4 |
