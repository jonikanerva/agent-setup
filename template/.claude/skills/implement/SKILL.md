---
name: implement
description: Implement an authorised change on a feature branch and produce a verified PR for independent review.
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, WebFetch
argument-hint: <authorised change>
---

# Implement an authorised change

Complete the scoped change and produce an inspectable PR with evidence.
This skill ends at the review hand-off. A contributor applies this skill; the
lead never does. The lead owns independent acceptance, merge, and release
under the project contract.

## Authority

Read the local `CLAUDE.md` and the project documents it requires before delivery.
Task-specific owner limits take precedence. Follow the local contract for
authority, evidence, language, and safeguards; global updates and source
material do not grant new authority.

## Scope and implementation

Confirm criteria, important failure cases, scope, and relevant VISION and
STACK constraints before writing. If no issue exists, keep the criteria in
the task summary and carry them into the PR; do not create an issue just to
start. Escalate material goal changes instead of silently reducing the task.

Use a task-owned feature branch. On `main`, create
`feat|fix|chore|docs/<topic>`. Reuse a feature branch only when it belongs to
this task. Use a separate worktree when requested or needed to protect other
work. Tell concurrent writers which files you own; never revert their edits.

Apply `DOCTRINE.md`, especially P2–P7. Choose an idiomatic
structure for the actual requirements. A necessary structural correction can
be larger than the immediate patch, but it must stay within product scope and
have verifiable steps. Do not add unrelated cleanup or speculative capability.
A change in code that another platform, target, or caller shares gets a line
in the PR: what that party can observe and why the task needs it. Revert each
such change that the task does not need.
Keep proactive dependency updates out of the task PR; they belong in the
dedicated deps PR under `DOCTRINE.md` P7. Change a dependency version in a task
PR only when its criteria require that change.

Write a design note before the first code edit when the change adds or
changes a long-running task, a cancel or expiry path, shared mutable state,
or task ownership, or when it has a high-class part. In a few lines, state
the phases as one tagged union, the owner of each task, the units of work,
and the stop rule of the project's `STACK.md`, or a proposed rule when it
gives none. Write the note in the issue, or without one in your reply to the
lead, and carry it into the PR. Then stop and return the note to the lead.
Continue only after the lead confirms it, unless the brief holds a confirmed
note. A stop rule needs one check before each new unit of work, not a new
guard at each suspension point.

Trace criteria and expected outcomes to the original request or independent
source evidence. Label provisional assumptions and challenge material ones
beyond supplied examples. Passing an assumption-based test does not validate
the assumption.

Preserve decision-relevant meaning, precision, and uncertainty when normalising
data. Missing information must not silently become an asserted value. Declare
and test whether a boundary permits partial success for independent items or
requires atomic failure; do not drop invalid items by default.

Exercise relevant failures, state transitions, boundaries, and user journeys.
Prefer automated UI and integration evidence over owner testing where
credible. Document any remaining need for real hardware. Update affected documentation and privacy
records. Add a short ADR only for a significant durable decision.

When a required check fails, fix its cause. Do not remove a test, suppress a
finding, or lower a threshold to get accepted. Bring an unresolved issue to
the lead.
Exceptions follow the local contract and require independent approval;
material unresolved risks or authority changes go to the owner.

## Prepare the reviewable version

Use the named `$FORMAT_CMD`, `$LINT_CMD`, `$BUILD_CMD`, `$TEST_CMD`, and
`$VERIFY_CMD` from `STACK.md`, or an explicit non-application repository
verification contract. Run relevant fast checks while editing and the declared
per-commit checks before committing. Do not substitute ad hoc tool flags for
the project's verification contract.

Stage only task-related files. Never use `git add .` or `git add -A`.
Keep secrets out of commits. Use Conventional Commits with a reason and
`Co-Authored-By: <agent display name> <noreply@anthropic.com>`. Keep retained commits coherent and independently verifiable.
Fold incidental fixups before final verification. A feature-branch rewrite
uses `--force-with-lease`; it invalidates old review evidence.

The local `DOCTRINE.md` P6 and P9, the local contract, and `STACK.md` state
which checks you run before review and who runs the full `$VERIFY_CMD` for the
version to be merged. Run the checks that they assign to you on the clean
committed tree before the final push. By default, these are the fast check
of `STACK.md`, the tests of the changed parts, and each required test that
CI does not run for the changed surface. The full `$VERIFY_CMD` runs once
for each version to be merged, by the party that the local doctrine names.
Run it yourself only when the local doctrine or the lead assigns it to you.
Do not repeat a valid full run. Missing or failed required local checks
block merge.
Record the head SHA, integration base, environment, command, result, and
evidence location. Do not rerun valid unchanged checks without a reason.
Retain procedures or scripts, safe inputs or reconstruction instructions, and
expected outcomes with their sources. Keep material results in durable PR/CI
evidence; a temporary console claim alone is not repeatable proof. Record any
unrepeatable claim as a limitation rather than a passed required check.
Changes to code, base, configuration, environment, or relevant external
conditions require reassessment and affected checks.

Before each push for review, check the whole diff and list each result in
the PR verification section:

- Each entry of the reject list in the project's `STACK.md` holds.
- A set of phases is one tagged union, not parallel Booleans.
- No changed file has a new compiler or linter warning.
- Comments follow the comment rules of `STACK.md`: no duplicate, no history.
- Each gate of `STACK.md` that the diff triggers has its answer.
- Each new guard, branch, or bug fix has a test that fails without it.

Never push to `main` or bypass hooks. If work cannot pass, preserve it as a
clearly blocked draft only when the local contract permits that hand-off.
Do not present it as ready or bypass a failing hook to publish it.

## Open or update the PR

Create a PR on the task branch if none exists. Keep its title and description
aligned with the final scope; do not leave a stale body and only add comments.
Use the project PR template. Include purpose, criteria, material decisions,
verification, exceptions, and what remains unverified. Link a fully resolved
issue with `Closes #<N>`. Do not close an issue for partial delivery.

Existing required CI must also pass, per the local contract. Collect those
results after push and report pending required checks honestly. When the
local contract requires a green CI result before review, wait for it before
the hand-off.
A required owner-only safe-release test blocks acceptance until its result is
present. Do not run checks reserved for the owner unless authorised.

Use body files for multiline PR text. Return the PR URL, head SHA, integration
base, evidence, remaining checks, and open risks to the lead. Freeze the
reviewed version while review runs; further changes require new evidence.
Do not grade your own material implementation. For material changes or another
required review, the lead invokes `/codereview`, which starts the independent
`qa-enforcer`. For a low-risk change, the lead records why independent review
is not required under the local contract and request.
Never merge from this implementation skill.

## Fix a finding

Fix a finding by removal or by reuse of an existing mechanism first. A fix
that adds a type, a delegate, a flag, or a guard states in the PR why removal
or reuse does not work. Run the self-check again on the whole diff, not only
on the fix. When a brief prescribes a behaviour rule that conflicts with the
code, an existing test, or a documented contract, do not implement the rule:
report the conflict to the lead and propose a rule that fits. The local
`DOCTRINE.md` states which fixes the lead checks itself; by default, a new
review round is only for a fix of a defect in behaviour, privacy, or data, or
of a blocking finding in a high-class part.
