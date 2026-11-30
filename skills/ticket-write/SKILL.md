---
name: ticket-write
description: Use when the user wants to turn a rough idea into a great ticket — triggers on "/ticket-write", "write a story for", "help me write this ticket", "make this ticket better", "split this into stories", or any half-formed task headed for Jira/Linear/GitHub Issues. Drafts in the team's house format, slices big asks into independently-shippable vertical slices, then creates the ticket in the inferred tracker.
---

# Write a Ticket

Turn a rough idea into a great ticket — one that a teammate could pick up cold and
ship as a single mergeable PR. Tracker-agnostic: draft as plain text, then create
it in the tracker you infer from the git remote or the connected tool (Jira, Linear,
GitHub Issues, Forgejo, …).

## What "great" means

A great ticket is **INVEST**: Independent, Negotiable, Valuable, Estimable, Small,
Testable. In practice that means it has four things:

1. **The right type.** Not every ticket is "As a user…".
   - **User story** — user-facing capability or goal. Use the narrative form.
   - **Technical story** — refactor, tech debt, infra, test coverage, migration.
     A persona narrative is a lie here; state *what changes + why + scope* instead.
2. **Value that's obvious.** Why does this matter, to whom? A ticket with no "so
   that" is a chore, not a unit of value.
3. **Acceptance criteria that are testable.** Each bullet is something you can
   demonstrably check off. "Works well" is not criteria; "returns 404 when the
   record is soft-deleted" is.
4. **Concrete anchors.** Real file paths, endpoints, permission keys, related
   tickets/PRs — so the reader doesn't reverse-engineer the ask. Never invent
   these (see step 2).

## Vertical slicing (the whole point of high PR throughput)

If the ask is bigger than **one mergeable PR**, split it — but slice **vertically**,
not horizontally.

- **Horizontal (bad):** "all the backend", then "all the frontend", then "wire it
  up". Nothing ships until the last slice; PRs pile up unmerged.
- **Vertical (good):** each slice cuts through every layer it needs and delivers
  something demonstrable on its own. Ship it, merge it, the trunk moves forward.

Test each proposed slice: *"Could this merge to main on its own and leave the app
working, even if the rest never happens?"* If no, it's a horizontal layer — reslice.
Ordering: earliest slice should be the thinnest end-to-end path (a walking skeleton);
later slices widen it. Feature-flag the incomplete UI rather than holding the PR.

## Ownership

Apply this block before the Process. It overrides every step and called skill.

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


## Process

1. **Read the ask.** Take everything the user gave. Don't ask for what you can infer.

2. **Find anchors (if a repo is present).** Inside the relevant codebase, grep and
   read for the real files, endpoints, and keys the ticket touches. Name them in the
   draft. Outside it, leave a clearly-marked `TODO(anchor)`. If repository input is missing, queue a ticket naming it. **Never guess a path or API** — a wrong anchor is worse than none.
   If institutional context (prior PRs, decisions, related tickets) would sharpen the
   ticket, and a research tool or MCP is connected, dispatch it in parallel.

3. **Sort the open decisions.** Collect every essential you cannot infer: the user, the value, each acceptance edge case.
   Apply the sort block below.

   > Sort every open decision. If it is irreversible, block. If it changes scope or destination, block.
   > If it spends money, block. If it touches secrets or credentials, block.
   > If it is a taste call on something users see, block. Otherwise decide by default.

   Apply the record block below.

   > Add each default to "Decided by default". Write the choice, the alternative rejected, and one line of why.
   > Put the list in the ticket resolution comment. Put the same list in the PR body.

   Put the list under "Decided by default" in the ticket. Put each must-ask item under "Open Questions".
   Apply the question-set block below.

   > At planning time, collect every must-ask question. If the question set is nonempty, send it as one numbered message.
   > If the question set is nonempty, block until the user answers.

   Apply the queue block below.

   > If a blocking criterion appears mid-run, queue it instead of blocking.
   > If no default exists because an input is missing, queue a ticket naming the missing input.
   > Continue with other work.

4. **Decide: one ticket or a slice set?** Apply the vertical-slicing test above.
   If you split, draft every slice in full. Put the ordered slice list at the top of the first ticket. Give each slice one line of rationale.
   Do not wait for approval of the slice list.

5. **Draft** in the template below. If you have seen the team's existing tickets,
   match their house wording (headings, label conventions). Otherwise use this one.

6. **Infer the tracker.**
   Run `git remote get-url origin`.
   If the host is `github.com`, use that GitHub repository.
   If the host is a Forgejo host, use that repository through `fj`.
   If the remote identifies no supported tracker, use a connected tracker MCP tool.
   If several trackers are possible, prefer Atlassian / Jira, then Linear, then GitHub. Do not ask about the tracker.
   If no tracker can be inferred, hand over the draft text instead of creating a ticket.
   If using a connected tracker tool, infer the project from its context.
   If the project cannot be inferred, queue a ticket naming the missing project input. Show the draft text.
   If required access or data is missing, queue a ticket naming the missing input. Show the draft text.
   If creation is blocked by missing inputs, continue other work.
   Add the inferred tracker choice to "Decided by default" before creation.
   If the repo or tracker is not owned, show each final ticket draft.
   Before creating each ticket there, block on the user's approval for that ticket.
   If the tracker, project, access, and required data are available, create the ticket with the recorded defaults.
   If creation succeeds, show the ticket's link.

## Template

**User story:**
```
Title: <verb-first, specific — "Add v2 avatar endpoint", not "Avatar work">

As a <specific role>, I want <capability> so that <value>.

### Acceptance Criteria
- <testable outcome>
- <edge case / error path>
- <non-functional bar if it matters: perf, permission, audit>

### Scope
In:  <what this ticket delivers>
Out: <what it deliberately does NOT — link the follow-up slice>

### Anchors
- <path/to/file.ts>, <endpoint>, <permission key>, related: <TICKET-123>, <PR link>

### Decided by default
- <choice> — rejected: <alternative>. Why: <one line>

### Open Questions
- <must-ask item from step 3, or "None.">
```

**Technical story** — drop the persona line; lead with the change:
```
Title: <e.g. "Migrate avatar reads off the v1 endpoint">

<What changes and why. The user-facing behavior must not change / changes as follows.>

### Acceptance Criteria
- <observable, testable — "no call sites reference v1", "tests green", "flag removed">

### Scope / Anchors / Decided by default / Open Questions  (same as above)
```

## Guardrails

- If acceptance criteria require assumptions, sort those decisions using step 3.
  If acceptance criteria need missing input with no default, queue a ticket naming the missing input.
  Continue with other work.
  Do not paper over the gap with vague bullets.
- Don't gold-plate. The smallest ticket that's INVEST-complete beats an exhaustive one.
- If the ticket is really an epic (many slices, weeks of work), say so and propose
  the slice breakdown rather than one giant ticket.
