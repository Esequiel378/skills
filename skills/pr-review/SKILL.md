---
name: pr-review
description: Use when the user wants a diff or PR reviewed from every angle at once — triggers on "/pr-review", "review this PR", "review my changes", "full review", or handing over a PR URL/number and asking what's wrong with it. Fans out the review lenses in parallel, reconciles their findings into one ranked list, and reports it as draft PR comments for the user or a ranked list for a calling agent. Fixes only when asked.
---

# PR Review

One command, all the lenses, one ranked list. This skill doesn't review by itself —
it *fans out* the repo's review skills in parallel over the same diff, then
reconciles what comes back into a single verdict the user can act on.

Fans out: `code-review` ∥ `ponytail:ponytail-review` ∥ `security-review` ∥
[pr-review-po](../pr-review-po/SKILL.md) ∥ [pr-review-sl](../pr-review-sl/SKILL.md) ∥
[pr-review-az](../pr-review-az/SKILL.md), plus
[sql-review](../sql-review/SKILL.md) when the diff touches SQL.

## 0. Resolve the target, and read it

Establish exactly what diff is under review before dispatching anything:

- **Branch** → `git diff <base>...HEAD`, base from the PR or the repo default.
  This is the path any non-GitHub forge takes; the caller resolves the PR and
  hands over a branch.
- **PR number / URL** → `gh pr view <n> --json …` for metadata, `gh pr diff <n>`
  for the patch. GitHub only.
- **Nothing given** → the working diff (`git diff HEAD` plus staged).

A lens should not re-raise what a human already raised. If the caller names a
file of existing review comments, read it. On GitHub with no file named, fetch
all three sources. Each one alone misses the others.

- Inline line comments: `gh api --paginate repos/<o>/<r>/pulls/<n>/comments`.
- Review summary bodies: `gh api --paginate repos/<o>/<r>/pulls/<n>/reviews`.
- Conversation comments: `gh api --paginate repos/<o>/<r>/issues/<n>/comments`.

Two checks that are cheap here and expensive later:

- **Is the local branch what the PR actually shows?** If a PR was named, compare
  its head SHA to local `HEAD`. A stale or diverged local branch means the lenses
  review code the reviewer never saw — say so before proceeding.
- **Is the changed code reachable?** Trace at least one entry point. Code behind a
  route that still points elsewhere, a flag that's off, or an unexported symbol
  changes every finding's severity from "bug" to "not yet live".

## 1. Fan out — the lenses, in parallel

Dispatch **parallel sub-agents** in a single message, one
per lens, each reading the same resolved diff. They don't mutate, so this is safe
to run wide.

Dispatch each lens on Sonnet at medium effort, per spec-write's
[routing table](../spec-write/SKILL.md#model-routing).

If step 0 found existing comments, pass them in each lens's prompt. Tell the
lens to skip points they already raise.

| Lens | Catches |
|---|---|
| `code-review` | correctness, bugs, reuse, simplification |
| `ponytail:ponytail-review` | over-engineering — what to delete or replace with stdlib/native |
| `security-review` | vulnerabilities in the pending changes |
| `pr-review-po` | silent failure modes, tests that prove nothing, type lies, drift |
| `pr-review-sl` | wrong layer, wrong name, wrong schema, scope creep |
| `pr-review-az` | type-system lies, undefined smuggling, exceptions as control flow, comment/naming hygiene, schema back-compat |
| `sql-review` | SQL vs database standards — naming, types, migrations, sqlc config |

The last three are not stylistic garnish — they cover classes the mechanical
lenses systematically miss. `code-review` will pass a test suite that asserts a
throw no client can observe; `pr-review-po` is the lens that catches it. `code-review`
will pass a correct function living in the wrong package; `pr-review-sl` catches
that. `code-review` will pass an event rename that breaks every already-persisted
event; `pr-review-az` catches that.

`sql-review` is conditional. If the diff touches `.sql` files, migration
directories, or `sqlc.yaml`, dispatch it as an additional lens. Otherwise
skip it.

### Lens selection

Default is every lens. `--lenses=<a,b,c>` restricts the fanout to the keys named.

| Key | Lens |
| --- | --- |
| `code-review` | `code-review` |
| `ponytail` | `ponytail:ponytail-review` |
| `security` | `security-review` |
| `po` | `pr-review-po` |
| `sl` | `pr-review-sl` |
| `az` | `pr-review-az` |
| `sql` | `sql-review` |

Group aliases expand to several keys. They mix freely with single keys and with
each other; the union runs, deduped.

| Group | Expands to |
| --- | --- |
| `persona` | `az`, `sl`, `po` |
| `audit` | `sql`, `ponytail`, `security` |

So `--lenses=persona` runs the three persona lenses, and
`--lenses=persona,code-review` adds the mechanical one.

An unrecognised key or group is an error. Stop and name the one that did not
match. Never silently drop it.

`sql` stays conditional on the diff. Naming it does not force it when no SQL
changed.

Reconcile and report as below, however few lenses ran. A one-lens run still
verifies every finding. It still ranks by severity.

**Collect everything before acting on any of it.** A ponytail "delete this" and a
code-review "fix this" routinely target the same lines.

## 2. Reconcile — one list, not five

Merge the raw findings into a single ranked list:

- **Dedupe** — the same defect surfaces in different words from different lenses.
  Merge them and note it was found more than once; that is a confidence signal.
- **Resolve conflicts** — when two lenses disagree (add a guard vs. delete the
  branch), decide, and say which lens you sided with and why. Never emit both.
- **Verify before reporting.** Every finding names a file, a line, and a concrete
  failure scenario — inputs → wrong output. A finding you can't make concrete is a
  vibe; drop it. Check each claim against the actual code, not the diff alone: the
  surrounding lines a hunk doesn't show are where false positives come from.
- **Rank by severity**, not by lens. Blockers first, then material, then nits.
- **Drop what a human already said** in the PR's existing comments, unless the
  point is still unaddressed and worth reinforcing.
- **Drop copies of an existing pattern** in the same file. Keep one only if the
  copy itself breaks something.
- **Check the stack.** If the target is a PR, list the PRs stacked on it with
  `gh pr list --base <head branch>`. Follow the chain upward.
  - If a later PR resolves a finding, drop it. Example: a field unused here
    that a later PR reads.
  - If a later PR makes a finding live, keep it. Name that PR and line.
    Example: a later PR wires the code into startup.

## 3. Report

Pick the output by who reads it.

- If another skill ran this one, use the **agent report**.
- If this run is a dispatched subagent, use the **agent report**.
- If the user invoked it directly, use the **comment drafts**.
- If `--format=agent` or `--format=comments` is given, it overrides the rules
  above.

Both outputs carry the same verified findings. Only the shape and voice differ.

### Agent report

```
## review — <target> [APPROVE | COMMENTS | BLOCKERS]
<one line: what this change does, and whether it's safe to merge>

### Blockers
- <file>:<line> — <defect> → <failure scenario> [lens]

### Material
- ...

### Nits
- ...
```

Say plainly when nothing material came back. A clean review reported as clean is
more useful than a manufactured finding.

Before you show the report, unslop it:

- Read [unslop](../unslop/SKILL.md).
- Apply its rules to the summary line and each finding's prose.
- If an unslop rule conflicts with the report template, keep the template.

The template wins on shape: the `—` and `→` separators, the `[lens]` tag, one
line per finding. Unslop governs the words between them.

### Comment drafts

The user posts these by hand on the PR. Never post them yourself.

Before drafting:

- Fetch the PR's head SHA again. If it moved since step 0, say what changed.
  Re-verify every finding against the new head.
- Read [unslop](../unslop/SKILL.md).

Shape:

1. Write a one or two sentence summary for the review body.
2. Write one comment per finding. Fixes come first, then `nit:` items.
3. Head each comment with the file path and line, e.g. `criteria/iqx/client.ts` line 142.
   - Make the path relative to the package root, the nearest `package.json`,
     `go.mod`, or `pyproject.toml`.
   - Use the line number in the new file at the current head. The user
     clicks it in "Files changed".
4. List the findings left out, one line each with the reason. This covers
   stack-resolved, already-raised, and pattern-copy drops.

Put each paste-ready text in its own fenced ` ```markdown ` block. The user
copies the box straight into GitHub.

- Box the review-body summary.
- Box each comment body.
- Keep the path and line heading outside the box. The user navigates by it and
  doesn't paste it.
- If a comment body contains a code fence, open the box with four backticks.

If the target is not a PR, skip the review-body summary. Keep the rest.

To load the final drafts onto the PR as a pending review, the user runs
[pr-comments-draft](../pr-comments-draft/SKILL.md).

Voice of each comment:

- Write like a teammate. Short, casual, first person, one to three sentences.
- Say what breaks, with a concrete input or case.
- Suggest the fix, often as a question: "Could we...?", "Should this be...?"
- If the fix is a judgment call, say so in one short clause. Don't defend it.
- If an item is minor, prefix it with `nit:`.
- If an item can wait, mark it "fine as a follow-up".
- No em dashes, no mid-sentence colons, no bold, no headers inside a comment.
- No review jargon. Never write "failure scenario", "material", "lens",
  "blocker", or "severity".
- Don't explain the review process.

What good looks like:

````
Review body:

```markdown
Mostly looks good. One crash on empty responses worth fixing before merge.
```

`criteria/iqx/client.ts` line 142

```markdown
If the upstream returns an empty `items` array this throws on `items[0].id`
instead of returning null. Could we guard it and return early?
```

`criteria/iqx/types.ts` line 18

```markdown
nit: `respData` reads a bit vague next to `IqxResponse`, maybe `response`?
Fine as a follow-up.
```
````

## 4. Fix — only when asked

Reporting is the default. Fix only on an explicit `--fix` / "fix them" / "apply
these", and then:

- Fix, keep tests green (re-run the suite — not "should still pass").
- Re-run the lenses on the updated diff.
- Repeat until nothing material comes back.
- **Thrash guard:** if a finding survives two fix attempts, apply the Sort
  block to it. If no blocking criterion applies, take your recommended option.
  Apply the Record block. Exit the loop.

## Decide by default

Apply the Sort block to every open decision.

> Sort every open decision. If it is irreversible, block. If it changes scope or destination, block.
> If it spends money, block. If it touches secrets or credentials, block.
> If it is a taste call on something users see, block. Otherwise decide by default.

Preserve all ship gates and guardrails below.
If publishing records is forbidden, include them in the local report for the user to publish.

Apply the Record block to each default.

> Add each default to "Decided by default". Write the choice, the alternative rejected, and one line of why.
> Put the list in the ticket resolution comment. Put the same list in the PR body.

Apply the Queue block when a decision blocks mid-run or an input is missing.

> If a blocking criterion appears mid-run, queue it instead of blocking.
> If no default exists because an input is missing, queue a ticket naming the missing input.
> Continue with other work.

## Guardrails

- **Never post and never push.** No `gh pr comment`, no `gh pr review`, no
  inline comments, no commits, no push — unless the user asks for that
  specifically, in that message. Reviewing a PR is not permission to write to it.
- **Verify before claiming.** Run the tests and the typechecker on the code as it
  actually is; report what the output said. "Tests pass" without having run them
  is the one failure mode that discredits the whole review.
- **Report what you skipped.** A lens that errored, a file too large to read, a
  check you couldn't run — say so. Silent partial coverage reads as full coverage.
- **Severity is not politeness.** A blocker stays a blocker when the author is in
  a hurry; a nit stays a nit when you found it interesting.
