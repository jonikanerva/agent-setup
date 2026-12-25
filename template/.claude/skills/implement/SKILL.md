---
name: implement
description: Implement an authorised change on a feature branch and produce a verified PR.
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, WebFetch
argument-hint: <authorised change>
---

# Implement an authorised change

Make the scoped change and open a PR with evidence. The lead or a
contributor applies this skill. Read the local `CLAUDE.md` and the documents
it requires. Task-specific owner limits take precedence.

## Branch

Use a task-owned feature branch. On `main`, create
`feat|fix|chore|docs/<topic>`. Use a separate worktree when requested or
needed to protect other work. Never revert another contributor's edits.

## Stacked PRs

Create one branch per layer in the same repository. Start from the
integration branch, then branch from the preceding layer each time.
Open PRs in that order with the same bases. Create the native GitHub stack
and verify its membership and order on GitHub. Branch targets alone do
not prove membership. Report unavailable native support to the lead.
Record the chain, layer scope, criteria and evidence in each PR. Use a
closing keyword only on the PR that completes the issue.

## Build

- Follow `DOCTRINE.md` "What to build" and "Code", and the `STACK.md`
  sections that the change touches.
- Keep the change inside the request. No unrelated cleanup.
- A task changes a dependency version only when the task needs it.
- A change that can destroy stored data states in the PR how to recover,
  and shows the recovery before it applies to real data.
- When a check fails, fix the cause. Do not remove a test, suppress a
  finding, or lower a threshold.

## Verify

Use `$FORMAT_CMD`, `$LINT_CMD`, `$BUILD_CMD`, `$TEST_CMD`, and `$VERIFY_CMD`
from `STACK.md`. Run the fast check and the tests of the changed parts while
you work. Run the full check once, when `DOCTRINE.md` Checks gives it to
you. Do not repeat a valid run.

## Commit and PR

- Stage only task files. Never use `git add .` or `git add -A`. Keep
  secrets out of commits.
- Use Conventional Commits with a reason and
  `Co-Authored-By: <agent display name> <noreply@anthropic.com>`.
- A feature-branch rewrite uses `--force-with-lease`.
- Never push to `main` or bypass a hook.
- Open or update the PR with the project PR template: what, why, how you
  verified it, and what you did not verify. Link a resolved issue with
  `Closes #<N>`.
- A contributor returns the PR URL, head and base SHAs, and evidence to the lead.
  The contributor does not merge.

## Clean up

Apply the Clean-up section of the local `CLAUDE.md`.

- When the checks are done, stop each local server and container that you
  started, and remove your temporary directory.
- A contributor runs `$CLEAN_CMD` in its worktree before it returns. The
  lead removes a worktree that it created for a contributor.
- The lead runs `$CLEAN_CMD` and removes its own task worktree after merge,
  or when the task stops.

## Fix a finding

Fix a blocking finding by removal or by reuse of an existing mechanism
first. When a requested rule conflicts with the code, a test, or a
documented contract, report the conflict instead of implementing the rule.
