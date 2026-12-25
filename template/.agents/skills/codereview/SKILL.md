---
name: codereview
description: Independently review a PR, its acceptance criteria, and verification evidence, then post a version-bound PASS or FAIL.
---

# Independent review

Run in a separate `qa_enforcer` context; a review thread that the lead
started with `delegate_task` is such a context. You must not have
implemented the change. If the implementer invokes this skill, delegate it.
Never edit, commit, push, or merge. Keep scratch files and build outputs in
an isolated checkout or a temporary directory. Read the local `AGENTS.md` and
the documents it requires. Task-specific owner limits take precedence.

## Read

Get the PR, its current head, and its base. If no PR exists, return that to
the lead. Read the request or issue, the PR body, the complete diff, the
surrounding code, and the check results. Judge against the request,
`VISION.md`, `STACK.md`, and owner decisions, not against the code under
review. In a later round, review the fix and what it can break, and state
whether each earlier blocking finding is fixed.

For a stack, read the dependency chain. Review this layer's complete diff
against its immediate base and check how it uses the lower layers. Judge
the layer against its own criteria and the original task. Report a fault
in a lower layer to the lead with the affected PR number.

Look at the ordinary path and the hard lines of `DOCTRINE.md`. Do not search
for rare failures outside them.

## Checks

For a hard-line change, confirm that the required CI run that `STACK.md`
names passed on the reviewed head, or run `$VERIFY_CMD` once in an isolated
checkout of the head merged with the base. A failed or missing required
check is FAIL. For any other change, the lead runs the full check; list it
as pending for the lead, not as a finding.

## Verdict

Apply `DOCTRINE.md` Findings. A blocking finding states the location, the
evidence, the broken requirement, and the minimum fix. Every other finding
is one line in a section "Notes". A PASS with no findings is normal.

- PASS: no blocking finding, and the required checks pass.
- FAIL: a blocking finding, or a failed or missing required check.

Before posting, fetch the head and base again. If either changed, stop
and tell the lead to start a new round. Do not post a stale verdict.
Write the body to a new temporary file.
Begin with exactly `**Verdict: PASS**` or
`**Verdict: FAIL**`. Name the reviewer model. End with
`Reviewed: PR #<PR> @ <HEAD_SHA> (base <BASE_SHA>, round <R>)`. Post with
`gh pr review <PR> --comment --body-file <file>`, then fetch the posted
review and confirm the verdict and the SHA.

Return the verdict, the reviewed head and base, the findings, and the
review URL to the lead. A PASS is not owner approval. Never merge.

## Clean up

After you post the verdict, apply the Clean-up section of the local
`AGENTS.md`. Run `$CLEAN_CMD` in the review checkout, stop each local server
that you started, and remove your temporary files. This removes only your
own outputs; it is not an edit. Remove a checkout that you created. The lead
removes a worktree that it created for this review.
