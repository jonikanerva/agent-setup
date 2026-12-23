---
name: plan-together
description: Orchestrate a multi-model planning panel in T3 Code. Spawn Codex (gpt-6.3-astra), Grok (grok-4.7), and Claude (claude-fable-5-2) as delegated tasks. Each model writes an independent plan, the models debate in file-based rounds until they agree, and the orchestrator presents one consensus plan with the decisions that the owner must make. Use when the user asks for a plan, a design, or a comparison that several models must agree on. Planning only; nothing is implemented. Requires the T3 Code orchestration tools.
---

# Plan together

Produce one plan that three models from different providers agree on. You are
the orchestrator. You write the brief, start the planners, run the debate
rounds, and present the result. You do not write a competing plan yourself.
Nothing in this skill implements, commits, files issues, or opens PRs.

This is a T3 Code skill. It uses `orchestrator_capabilities`,
`delegate_task`, and `task_cancel`. These tools are deferred: load them with
ToolSearch before the first call. If the tools are not available, stop and
tell the user that the skill needs T3 Code.

## Inputs

The minimum input is the assignment, for example "plan an iOS version of this
app". Optional inputs:

- **Owner decisions:** given facts and choices that are binding for all
  planners, for example "iPhone only" or "use the newest OS".
- **Context:** files, documents, or URLs that the planners must read.
- **Panel:** other models or settings than the default panel.
- **Rounds:** the maximum number of debate rounds. The default is 3.
- **Language:** the language of the final presentation. The default is the
  user's chat language. Planner files are in English.

Do not ask routine planning questions. Ask the user before the start only when
an answer changes the plan materially and nobody can derive it from the
repository or a sensible default. Ask all such questions at once. Put the
answers into the brief as owner decisions.

## Default panel

| Name | providerInstanceId | model | options |
| --- | --- | --- | --- |
| codex | `codex` | `gpt-6.3-astra` | `reasoningEffort: high` |
| grok | `cursor` | `grok-4.7` | `reasoning_effort: high` |
| claude | `claudeAgent` | `claude-fable-5-2` | `effort: high` |

Call `orchestrator_capabilities` once before the first `delegate_task`.
Confirm that each provider and model is available. If one is not available,
tell the user and ask how to continue. Never replace a model silently. Never
fall back to native subagents or CLI calls.

## Workspace

Create one session folder in your scratchpad directory, or in `$TMPDIR` when
no scratchpad exists:

```text
<scratch>/plan-together/<topic-slug>-<YYYYMMDD-HHMM>/
  BRIEF.md
  plans/<name>.md            independent plans
  ROUND<n>.md                the brief of each debate round
  round<n>/<name>.md         the responses of each round
  FINAL.md                   the consensus plan
  signoff/<name>.md          the final approvals
```

Use the absolute path in every task. Each planner writes only its own output
file. A planner never writes in the repository.

## Step 1: Orient and write the brief

Read the project contracts that apply (for example `CLAUDE.md`, `AGENTS.md`,
and the product and stack documents) and look at the code structure. Read only
enough to write a precise brief. Then write `BRIEF.md` with these sections:

1. **Role:** "You are one of three independent planners. You write your own
   plan first, without reading the plans of the others. Later rounds compare
   and converge. This is planning only."
2. **Hard rules:**
   - Do not modify the repository: no edits, branches, commits, issues, PRs,
     or builds that write to it. Read-only access is allowed.
   - Write only the output file that your task names.
   - Do not run builds, test suites, or UI tests. Do not read `.env` files or
     other secrets.
   - Write in English. Use short sentences, one claim per sentence, and
     active voice. Do not add filler or repeat the brief. Use the terms and
     the numbers of the brief.
   - Ground each claim in the sources. For code, cite file paths and type
     names. For other topics, cite the document or URL.
   - Verify external facts in current sources. Mark each unverified claim
     as an assumption.
3. **Context to read:** the governance documents and the code areas that the
   assignment touches.
4. **Owner decisions (binding):** a numbered list.
5. **Questions the plan must answer:** a numbered list. Cover structure,
   reuse of the current code, data and state, security and privacy, testing
   and gates, release, required governance changes, phased delivery in small
   reversible steps with a risk class for each step, and risks. Remove the
   questions that do not apply to the assignment.
6. **Output format:** a 10-line executive summary, one section per question,
   and a final "Decisions for the owner" section. Each decision has options
   and a recommendation. Set a word limit, for example 4,000 words.
   When the limit is tight, keep the decisions and the evidence, and cut
   the background.

## Step 2: Independent plans

Start the three planners in one message with `delegate_task`. Use
`mode: "async"`, `role: "design"`, and the panel target. Task text:

```text
Read the brief at <session>/BRIEF.md and follow it exactly. You are the
<name> planner. Work independently: do NOT read anything in the plans/ or
round*/ folders. Do not start subagents. Write your plan to
<session>/plans/<name>.md. Planning only: never modify the repository
<repo>. When done, reply with one line: the output path and a one-sentence
summary.
```

Do not poll. A completion notification wakes you. Tell the user in one or two
sentences which planners run, with each task link. Then end your turn.

## Step 3: Debate rounds

When all planners of a round are done, read the executive summaries, the
"Decisions for the owner" sections, and the revised recommendations. Compare
them. Do not read every file in full when the summaries settle the
comparison.

Write `ROUND<n>.md`:

- The files that each planner must read: all outputs of the previous round,
  and the earlier files as needed.
- A reminder that the hard rules of `BRIEF.md` still apply.
- **Consensus so far:** the points that all planners share. In round 2 and
  later, ask each planner to sign this list or object to an item.
- **Disagreements:** a numbered list. For each item, name each planner's
  position and the factors that decide it. Ask the planners to verify
  disputed facts in the sources, not to split the difference.
- **Output format:** for each item, "AGREE with X" or "PROPOSE Y" with the
  decisive evidence. Then "Remaining objections", which is empty when there
  are none. Then the revised recommendation as a short list. In the last
  planned round, also ask for the ordered milestone list.
- A word limit that gets smaller each round, for example 2,000, then 1,200,
  then 800.

Start a NEW `delegate_task` for each planner in each round. Do not send
messages to an earlier task thread. Task text:

```text
You are the <name> planner. Read <session>/ROUND<n>.md and follow it
exactly. Write <session>/round<n>/<name>.md. Do not read other files in
round<n>/. Planning only: never modify the repository <repo>. Reply with one
line: the output path and whether you have any remaining objection (or, in
round 1, the positions you changed).
```

Keep the prompts neutral. Do not tell the planners which position you
prefer. Put only the disagreements that are still open into the next round.

**Convergence rule.** The debate ends when every planner reports no remaining
objection and the positions match on every open item. When the maximum number
of rounds is used and items stay open, stop the debate. Each open item becomes
a decision for the owner, with each planner's position and reason.

## Step 4: Consensus plan and sign-off

Write `FINAL.md` in English. Do not add your own new positions. "No remaining
objection" in a round does not mean that all details of each planner's
proposal are agreed. Before you call an item agreed, check that all three
planners state it, or that each one accepts it explicitly. Put each other item
into "open items" with each planner's position. A detail that only one planner
proposed and nobody discussed is open, not agreed. Structure:

1. Executive summary.
2. The agreed decisions, one section per question of the brief.
3. The agreed delivery checkpoints, and the milestone list: title, scope,
   risk class, rough size, and dependency. Label the milestone cuts as a
   proposal unless all planners gave the same list.
4. Required governance changes.
5. Risks.
6. Open items, with the attributed position of each planner and the step
   that decides each item.
7. Decisions for the owner: the options, the panel recommendation, and any
   dissent.

Then run one sign-off round. Start a new `delegate_task` for each planner:

```text
You are the <name> planner. Read <session>/FINAL.md. It must state only what
the panel agreed. Write <session>/signoff/<name>.md with "SIGN" or "OBJECT"
on the first line. For an objection, give the exact text, the correction,
and the evidence. Planning only: never modify the repository <repo>. Reply
with one line: SIGN or OBJECT and the reason.
```

Correct `FINAL.md` for each valid objection. When an objection changes a
decision, run the sign-off again, at most once. A remaining objection goes
into the owner decisions as dissent.

## Step 5: Present to the user

Write the presentation in the user's language. Start with what the owner must
decide or know first. Then give:

- the consensus plan in a compact form: structure, the key decisions, and the
  milestones;
- the decisions for the owner as a numbered list, with the options and the
  panel recommendation;
- how the consensus formed, in one or two sentences: the rounds and the main
  positions that changed;
- links to `FINAL.md` and the session folder.

Do not implement anything. Do not create issues or PRs unless the user asks
in a later turn.

## Rules for the orchestrator

- Stay neutral. Your job is the process and an accurate synthesis.
- Check a fact yourself before you put it in a round brief as settled.
- Do not poll a running task. Do not use sleep loops or watchers.
- Cancel with `task_cancel` a task that you no longer need.
- When a planner fails or produces no file, start it again once with the
  same task. If it fails again, continue with the other planners and tell the
  user.
- Tell the user about the expected cost before the start: about three tasks
  per round, plus the sign-off round.
