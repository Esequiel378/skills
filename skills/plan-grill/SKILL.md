---
name: plan-grill
description: Use when the user wants to stress-test a plan or design, asks to be grilled, says "grill me", or needs decisions interrogated branch-by-branch before implementation.
---

Stress-test the plan. Walk down each branch of the design tree. Resolve dependencies between decisions one at a time. For each question, form a recommended answer.

Run in sort mode by default. Follow the steps below.

If the user's own message says "grill me" or asks for one question at a time, run in interactive mode:

1. Apply the Sort block to each question.
2. Ask only the blocking questions, one at a time. Give your recommended answer with each question.
3. Take your recommended answer for every other question. Do not ask about it.
4. After the last blocking answer, show the defaults as one numbered list the user can override.

A skill or a session that runs plan-grill is not the user asking to be grilled.

1. If a question can be answered by exploring the codebase, explore the codebase instead of asking.
2. If a blocking criterion appears mid-run or an input is missing, apply the Queue block.
   Exclude queued questions from the remaining steps.

   > If a blocking criterion appears mid-run, queue it instead of blocking.
   > If no default exists because an input is missing, queue a ticket naming the missing input.
   > Continue with other work.

3. Apply the Sort block to each remaining question.
   At planning time, collect blocking questions for step 6 before blocking.
   If a blocking criterion appears mid-run, apply step 2 instead of blocking.

   > Sort every open decision. If it is irreversible, block. If it changes scope or destination, block.
   > If it spends money, block. If it touches secrets or credentials, block.
   > If it is a taste call on something users see, block. Otherwise decide by default.

4. Take your recommended answer for each remaining question that does not block. Do not ask the user.
5. Apply the Record block to each default.

   > Add each default to "Decided by default". Write the choice, the alternative rejected, and one line of why.
   > Put the list in the ticket resolution comment. Put the same list in the PR body.

6. Apply the Question set block to every question that blocks.

   > At planning time, collect every must-ask question. If the question set is nonempty, send it as one numbered message.
   > If the question set is nonempty, block until the user answers.

Run domain-modeling alongside the grill. When a domain term or a hard-to-reverse decision resolves, capture it as that skill directs.
