---
name: pr-comments-draft
description: Use when the user wants the review comments from this chat loaded onto the PR as a pending review — triggers on "/pr-comments-draft", "draft these on the PR", "add them as pending comments", "put the comments on GitHub but don't submit". Reads the latest drafts from the conversation, usually a pr-review run plus edits, and adds them to the user's pending review. Never submits the review.
---

# Draft PR Comments

The chat already holds the review. Usually a [pr-review](../pr-review/SKILL.md)
run, then some back and forth on which findings stay and how they read. This
skill moves that final set onto the PR as a **pending review**. A pending
review is visible only to the user until they press "Submit review" in GitHub.
That press is theirs. This skill never makes it.

## 0. Collect the drafts from the chat

- Find the most recent comment drafts in this conversation.
- If the user edited, dropped, or added a comment afterwards, use the latest
  version. The last word in the chat wins over the original draft.
- If a finding was listed as left out, leave it out.
- If the chat holds only a pr-review agent report, rewrite each finding in the
  pr-review comment-drafts voice first.
- If the chat holds no review of a PR, run pr-review on the current branch's PR.
  Then continue.

Each draft needs a path, a line, and a body. The review-body summary is
optional.

## 1. Resolve the PR and its head

- If the chat names the PR, use it. Otherwise use the current branch's PR.
- Run `gh pr view <n> --json number,headRefOid,url`.
- If the head SHA moved since the review, show what changed with
  `git log <old>..<new> --oneline`.
- Re-verify every finding against the new head. Continue.

## 2. Map every draft to diff lines

GitHub only accepts inline comments on lines inside the PR diff.

- Convert each path to repo-root-relative. pr-review headings may be
  package-relative.
- Fetch the patch with `gh pr diff <n>`.
- Check that each line falls inside a `+` or context line of a hunk, on the
  new side.
- If a line falls outside every hunk, don't drop the comment. Move it into the
  review body as `` `path` line N: <body> ``.

### Select enough lines

GitHub previews the selected lines above the comment. The reader must be able to
check the comment against that preview alone. The draft's line is a starting
point, not the selection.

For each draft:

1. Read the file at the PR head around the line.
2. Find the code that causes what the comment describes. If the draft points at
   a nearby code comment or a closing brace, move to that code.
3. Select the smallest range that shows that code. Include the opening line that
   gives it meaning, such as the function signature, the condition, or the key.
4. Print the selected lines next to the body. Check that every "this", "here",
   and "these" in the body points at a selected line.
5. If the check fails, widen the range or move it. Check again.

Limits:

- Use a single line only if it passes the check alone.
- Aim for 10 lines or fewer. If the range needs more, select the part that
  causes the problem.
- Keep both ends inside one hunk, on the new side.
- If the causing code is in another file of the diff, anchor the comment there.
- If the causing code is outside the diff, name its path and symbol in the body.
- If you move an anchor to another file or add a path to a body, add it to
  "Decided by default".

Example: the comment says "`display` is kept as is, since only the system is
checked".

Bad: line 125, a code comment about `text`. The preview shows neither `display`
nor the system check.

Good: the `if (isCoding)` block that checks only `system`, then keeps every field
in `CODING_FIELDS`. That list sits far above the block, so the body says that
`CODING_FIELDS` includes `display`.

## 3. Add the comments to the pending review

GitHub allows one pending review per user per PR. Check for one first:

```bash
gh api --paginate repos/<o>/<r>/pulls/<n>/reviews \
  --jq '.[] | select(.state=="PENDING") | .node_id'
```

If none exists, create it with every comment in one call. Omit `event`. That
omission is what keeps the review pending.

```bash
gh api repos/<o>/<r>/pulls/<n>/reviews --input - <<'EOF'
{
  "commit_id": "<headRefOid>",
  "body": "<review-body summary>",
  "comments": [
    {"path": "<repo-root path>", "start_line": 138, "start_side": "RIGHT",
     "line": 142, "side": "RIGHT", "body": "<comment>"}
  ]
}
EOF
```

If one exists, add each comment to it. Leave its existing comments alone.

```bash
gh api graphql -f query='mutation($id:ID!,$path:String!,$start:Int,$line:Int!,$body:String!){
  addPullRequestReviewThread(input:{pullRequestReviewId:$id,path:$path,
    startLine:$start,startSide:RIGHT,line:$line,side:RIGHT,body:$body}){thread{id}}}' \
  -f id=<node_id> -f path=<path> -F start=<first line> -F line=<last line> -f body=<comment>
```

In both calls, `line` is the last line of the range. If the selection is a single
line, omit the start line and start side.

If the pending review already exists, don't touch its body. Show the
review-body summary for the user to paste at submit time.

Build the payload with `jq -n --arg`. Never write the JSON by hand. Comment
bodies hold backticks, quotes, and newlines that break hand-built strings.

If a call returns 422, show the error and the draft it rejected. Continue
with the rest.

## 4. Report

- Link the PR's "Files changed" tab.
- List each comment added, as `path` lines N-M.
- List each comment moved into the review body, and why.
- List each comment GitHub rejected, with its draft text.
- List each default, under "Decided by default".
- Remind the user that nothing is visible to others until they submit.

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

- **Never submit.** Never pass `event`. Never call the
  `/reviews/<id>/events` endpoint or the `submitPullRequestReview` mutation.
- **Never delete** a pending review or a comment the user already had in it.
- **Never invent a comment.** Every body comes from the chat. If a draft is
  ambiguous, take the most likely reading. Add it to "Decided by default".
