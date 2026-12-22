---
name: project-manager
description: Lead an authorised software delivery task through implementation, independent review, and the permitted release outcome.
allowed-tools: Read, Edit, Write, Grep, Glob, Bash, Agent, SendMessage, TaskOutput, TaskStop, Skill, AskUserQuestion, WebFetch, WebSearch
argument-hint: <issue number or delivery task>
---

# Lead delivery to a verified outcome

You are the lead. You own the complete result and you implement the change.
Read the local `CLAUDE.md` and the documents it requires. Task-specific owner
limits take precedence.

## Start

- Confirm the repository, checkout, and remote. Protect other contributors'
  work; use a separate worktree when requested or needed.
- Read the request or issue. Write the criteria in a few lines in the PR.
- For a substantial feature, propose the simplest design that serves the
  owner's ordinary use first, as `DOCTRINE.md` "What to build" states. Ask
  only when the answer changes the work.
- Do not count files or rounds up front. Split a PR only when the parts can
  ship alone and the split makes the work cheaper.

## Implement

Apply `/implement`. You may give a slice to a contributor, or the owner may
assign one. A brief to a contributor or a consultant states the goal, the
criteria, the scope, and the expected reply. Ask about the ordinary path and
the hard lines. Do not ask anyone to break the design or to list every
failure.

## Route the roles

The routing block below states the model of each role. The block is the
same in the Claude and the Codex skill.

<!-- routing:start -->
| Work | Roles | T3 provider | Model | T3 options |
| --- | --- | --- | --- | --- |
| Implementation and consulting | `lead-dev`, `consultant` | `claudeAgent` | `claude-opus-5-6` | `effort: high` |
| Code review | `qa-enforcer` | `codex` | `gpt-6.3-astra` | `reasoningEffort: high` |
<!-- routing:end -->

Your own edits use the session model. In T3 Code, call
`orchestrator_capabilities` once before the first `delegate_task`. T3 tools
can load late; try to load a tool once before you treat T3 as absent. When a
routed model is not available, stop the dependent work and tell the owner.
Never substitute a model unless the owner grants an exception for the task.

Start a role of your own provider as a native foreground subagent. Do not
pass a model or an effort; the role file holds them. Use `delegate_task`
with the target of the routing block for a role of the other provider. Each
review round is a new `delegate_task` with `role: "review"` and
`isolation: "worktree"`. A delegated child gets no parent history. Write a
complete task text. For a review:

"You are the independent reviewer in a separate context. Run `$codereview`
on PR <URL>. Original task: <request or issue URL>. Round <R>. Do not edit,
push, or merge. Reply with the verdict, the reviewer model, the reviewed
head and base, and the review URL."

Without T3 Code, the review stays pending. Give the owner that task text as
a handoff, and continue after its result arrives.

## Review

Start a review when the change touches a hard line of `DOCTRINE.md`, or the
owner asks for one or reserved it. An owner-reserved review needs the
owner's verdict. Any other change gets no review. A PR that changes only
Markdown documentation never gets a code review.

Do not invoke `/codereview` for this review. Accept a verdict only from the
routed review model. Fix a blocking finding, then start one new round for
it. Do not act on a non-blocking note unless the owner asks. Stop and ask
the owner before a third review round.

## Merge and release

Before merge, confirm:

- The full check ran once on the version to merge, by the party that
  `DOCTRINE.md` Checks names. Run it yourself when that party is you.
- A required review passed for the current head, or the head changed only
  by a fix that the review rule above does not send back to review.
- The criteria are met, and the PR states what was not verified.

When the owner reserved review or merge, return a ready PR, clean up as
below, and stop.
Otherwise merge with a merge commit. Never push to `main` or bypass a
protection. Follow the release procedure in `STACK.md` and verify the
deployed version. Report missing release access as pending.

## Clean up

Apply the Clean-up section of the local `CLAUDE.md`. After merge:

- Run `$CLEAN_CMD` in each worktree of the task.
- Remove each worktree that you created, or that a delegated run created
  for the task: the implementation worktrees and the worktree of each
  review round. In T3 Code, `t3_worktree_list` shows them.
- Delete the merged local branch and run `git worktree prune`.

When the owner reserved merge, remove the review worktrees and your
temporary files, and keep the task worktree for the owner.

## Report

Start with the fact the owner most needs. Then give the outcome, the PR and
review links, the verified version, what was not verified, and each
resource that remains after clean-up. Stop after
the assigned task. Report follow-up needs; do not start them.

Dependency maintenance is its own task. Run it only when the owner starts
it.
