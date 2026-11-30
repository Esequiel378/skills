---
name: pr-orchestrate
description: Use when the user wants to take a ticket all the way to a review-ready PR in one shot — triggers on "/pr-orchestrate", "orchestrate this", "ticket to PR", "run the full workflow", or handing over a ticket/issue URL and asking for the finished PR. Gates on an INVEST-complete ticket, drives TDD, runs pr-review until clean, then ships the PR on evidence.
---

# PR Orchestrate

One command from a ticket to a PR the user can review. This skill doesn't do the
work itself — it *sequences* the repo's other skills into a gated pipeline. The
end state is a described PR with its evidence attached. In an owned repo the PR
merges once the evidence exists. In a repo that is not owned, nothing is pushed
or opened without the user's approval.

Chains: [ticket-write](../ticket-write/SKILL.md) →
[bug-diagnose](../bug-diagnose/SKILL.md) → [tdd](../tdd/SKILL.md) →
[pr-review](../pr-review/SKILL.md) → [work-verify](../work-verify/SKILL.md) →
[commit-write](../commit-write/SKILL.md) → [pr-describe](../pr-describe/SKILL.md).

## Ownership

Apply this block before stage 0. It overrides every stage and called skill.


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


## The one rule: no blind starts

**The workflow cannot begin while a must-ask question is open.** Before you write
implementation code, sort every open decision. If no blocking criterion applies, take the recommended option.
Record it. Ask the rest as one question set.
Guessing on a blocking criterion is what makes the same prompt yield different
results each time — this skill exists to kill that variance. A wrong assumption
made fluent is still wrong.

## Decide by default

Apply these four blocks wherever a step says Sort, Record, Queue or Question set.

**Sort**
Sort every open decision. If it is irreversible, block. If it changes scope or destination, block.
If it spends money, block. If it touches secrets or credentials, block.
If it is a taste call on something users see, block. Otherwise decide by default.

**Record**
Add each default to "Decided by default". Write the choice, the alternative rejected, and one line of why.
Put the list in the ticket resolution comment. Put the same list in the PR body.

**Queue**
If a blocking criterion appears mid-run, queue it instead of blocking.
If no default exists because an input is missing, queue a ticket naming the missing input.
Continue with other work.

**Question set**
At planning time, collect every must-ask question. If the question set is nonempty, send it as one numbered message.
If the question set is nonempty, block until the user answers.

## Pipeline

### 0. Gate — resolve the ticket, or repair it

The input must resolve to a ticket that follows the
[ticket-write](../ticket-write/SKILL.md) structure (INVEST, testable acceptance
criteria, real anchors).

In an owned repo, these blocks override ticket-write's approval pauses.
The Ownership block always takes precedence.

- **Ticket URL / existing ticket** → read it. If it is INVEST-complete with clear
  acceptance criteria, proceed. If it is thin (no criteria, vague scope), run
  **ticket-write** to repair it under the blocks above. Update the ticket with the repair. Record each
  default the repair took. Continue.
- **Just an idea, no ticket** → run **ticket-write** to draft one under the blocks above.
  Create it in the repo's tracker. Record each default. Continue.

Then collect the open questions:
- Unknowns in scope, acceptance criteria, or affected surfaces.
- Missing anchors — a path/endpoint/key the ticket assumes but you can't verify.
- Branch: check that you are on a fresh branch off `main`. If on `main`, create
  one first. If the environment supports worktrees, create one for the ticket's
  work to keep it off the current workspace. Otherwise create a plain fresh branch.

If an input is missing and no default exists, queue a ticket naming the missing input.
Apply Sort to the remaining open decisions.
Apply Question set to the must-ask items.

Do not start stage 1 until the ticket is INVEST-complete. If the question set is
nonempty, do not start stage 1 until the user answers it.

### 1. Implement — TDD

If the ticket is a bug (batch-orchestrate's `kind: fix`), run
[bug-diagnose](../bug-diagnose/SKILL.md) before tdd.
Carry its regression test into tdd as the first test.
If bug-diagnose already applied the fix, that test is green.
Then write the remaining criteria's tests red-first.
If bug-diagnose documented no seam, write tdd's first red test yourself.

Run [tdd](../tdd/SKILL.md) on the ticket: red-green-refactor, one acceptance
criterion at a time. Don't skip the failing-test-first step.

If you dispatch the implementation to a subagent, run
[spec-write](../spec-write/SKILL.md) to brief it. The ticket's acceptance
criteria become the spec's Done-when commands. Verify its report before stage 2.
The worker's worktree replaces the branch from stage 0. Run stages 2-4 inside it.

### 2-3. Review and loop — hand off to pr-review

Run [pr-review](../pr-review/SKILL.md) over the working diff (`git diff
main...HEAD`) **in fix mode**. That skill owns the whole review stage: the
parallel lens fan-out, reconciling the findings into one ranked list, and
the fix-and-re-review loop with its thrash guard.

Orchestrate adds one thing on top: since the code was just written here, a
finding is not automatically a defect in someone else's work — it may be a gap in
the acceptance criteria. If a finding contradicts the ticket, queue a ticket for
it. Keep the ticket as written. Continue.

Exit this stage when pr-review reports nothing material. If a finding survives
two fix attempts, apply Queue to any blocking criterion.
Otherwise decide by default. Then exit the stage.

### Before 4. Novedad — user-facing changes

If the repo has no `novedades/README.md`, skip this step.

Read `novedades/README.md` for the Novedad format and voice rules.
Do not restate those rules.

If the diff touches `web/src/` or `mobile/` outside tests, assess whether the change is visible to a user.
If neither path changed outside tests, record `Novedad: ninguna — <reason>` for the PR body.
If neither path changed outside tests, skip the remaining Novedad instructions.

If nothing is visible to a user, record `Novedad: ninguna — <reason>` for the PR body.
If nothing is visible to a user, skip the remaining Novedad instructions.

Write `novedades/<slug>.md` in the README's format.

If the change is visible on the web, read an existing spec under `web/e2e/showcase/`.
If the change is visible on the web, write `web/e2e/showcase/<slug>.spec.ts` using that structure.
If the change is visible on the web, put 2–4 `shot()` calls in the spec.
If the change is visible on the web, set `showcase:` in the Novedad to the spec's path.

If the change is visible only on mobile, omit `showcase:`.

If you wrote a spec and the repo can run it, run the spec.
If you ran a spec, keep its result for the PR body.

### Before 4. Verify — work-verify

Run [work-verify](../work-verify/SKILL.md) before stage 4.
Read its output before you commit.
Keep the output for the PR body.

### 4. PR — commit, describe, attach evidence

Run [commit-write](../commit-write/SKILL.md) for the commit messages and the PR
title. Commit the branch.

If the repo is not owned, keep the PR body file outside the repo.

Then run [pr-describe](../pr-describe/SKILL.md) for the PR body.

The PR body holds:
- The work-verify output.
- If the change touches UI, screenshots.
- If the Novedad step recorded a reason, the `Novedad: ninguna — <reason>` line.
- If you ran a Showcase spec, its result.
- The "Decided by default" list, written per Record.

Honor the repo's git attribution rules — no self-attribution in commits, PR
title, or body.

### 5. Merge — outside worker mode


If the repo is not owned, do not push.
Show the user the PR title, the PR body and the `gh pr create` command.
Block on the user's approval for this PR.
After approval, push the branch. Then open a stacked PR.
Show the user the PR link. Skip the remaining merge and deploy steps. Never merge it.


If the repo is owned, push the branch. Then open the PR.

For an owned repo, merge the PR once all three hold:
- CI is green.
- The pr-review lenses are clean within two fix rounds.
- The PR body holds the stage 4 evidence.

If the repo has no CI, the repo's full check passing on the branch counts as CI green.

Merge with the repo's usual method.
If one of the three fails, leave the PR open. Show the user which one failed.

### 6. Deploy — outside worker mode

If you did not merge the PR, do not deploy.
If the repo has no deploy, stop.

If the change has a data migration, a secret or infra change, or no rollback,
queue a ticket for the deploy. Name why it waits. Do not deploy it.

Otherwise, check out a clean `main`.
Update it to include the merged PR.
Run the repo's checks on that checkout.
If those checks pass, run the deploy.
Show the rollback command.

## Model routing

If you run on Opus, hand cheaper work down per spec-write's
[routing table](../spec-write/SKILL.md#model-routing):

- Dispatch commit-write and pr-describe to a Sonnet subagent at low effort.
- pr-review already runs its lenses on Sonnet.

## Worker mode

A lead runs this skill inside a worker, usually from
[batch-orchestrate](../batch-orchestrate/SKILL.md). The spec says "worker mode".
These overrides replace the stages above:

- **Stage 0:** the ticket is settled. Don't run ticket-write. Don't create a branch or worktree. The spec names them.
- **Questions:** apply Sort. If a blocking criterion applies, block.
  If the spec provides an `ask` command, send blocking questions there.
  If that command is absent, send the blocking question to the lead.
  If no blocking criterion applies, decide by default.
- **Queue:** don't create tickets. List each queued item in the report for the lead.
- Record every choice the ticket didn't settle under "Decided by default" in the PR body.
- **Stage 1:** if the ticket is a bug, still run bug-diagnose before tdd.
- **Before stage 4:** still run work-verify.
- **Stages 2-3:** if the spec says the caller reviews, skip them.
- **Stage 4:** commit. Write the PR title and body to a file outside the repo. Never push. Never open a PR.
- **Stages 5-6:** skip them. Never merge. Never deploy.
- Report as the spec's Report section says.

## End state

A committed branch and a PR whose body holds its evidence, with the reviews already
run and their findings resolved. In an owned repo the PR is merged. In a repo that
is not owned, the PR waits on the user's approval to open. Either way the user's review is the *first human*
review, not a cleanup pass.

## Guardrails

- **Decide or queue.** At planning time, apply Sort.
  Apply Question set to must-ask items.
  Mid-run, apply Queue to blocking criteria or missing inputs.
  Otherwise decide by default.
- **Don't gold-plate the loop.** Clean means no *material* findings, not zero
  nitpicks. Ship when it's right, not when it's exhaustively polished.
- **A repo that is not owned never merges.** Apply the Ownership block before each remote action.
  If the repo is owned and stage 5 evidence passes, merge the PR.
- **Deploy only what rolls back.** Data migrations, secret or infra changes, and
  anything without a rollback wait for the user.
