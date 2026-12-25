# Default Agent Stack

## What this repository provides

This repository distributes static project guidance for Claude Code and Codex.
The same guidance works in [T3 Code](#t3-code), which runs both hosts.
Every file is the final artifact. There is no generator or hidden source format.

The doctrine and delivery workflows below describe how agents work in target
projects. They are not this source repository's maintenance process. Setup
changes use lightweight file checks and GitHub PRs; no local ADR is required.

- [DOCTRINE.md](template/DOCTRINE.md) holds the shared rules for a single-user
  hobby project: what to build, code, checks, hard lines, findings, and
  authority.
- [VISION.md](template/VISION.md) defines product intent and constraints.
- A [stack profile](stacks/STACK-TEMPLATE.md) becomes the project's `STACK.md`.
- [CLAUDE.md](template/CLAUDE.md) and [AGENTS.md](template/AGENTS.md) define
  host coordination, authority adoption, and Git practice.
- Three roles and three workflows support delivery: an implementer, a
  read-only consultant, and an independent reviewer.
- Shared skills in `global/skills/` are for your home directory only.

The agent that the owner's request started is the lead. It owns the
complete result and implements the change. Delegation is optional. A
hard-line change and each code PR in a stack get an independent review
in a separate context on the review model. The owner can ask for a review
of any change. A fixed team is not required.

## Delivery and authority

A project adopts this setup by reviewing and copying the shared doctrine and a
matching host contract. A delivery request then authorises technical
decisions, implementation, PR creation, merge, and release within scope.
The owner can reserve planning, testing, review, merge, or deployment for any
task. An analysis-only request never authorises edits.

Escalate additional cost, a new provider or external data transfer, material
lock-in, significant product changes not already requested, irreversible
production-data changes outside an approved policy, and unresolved material
conflicts outside authority. Ordinary library choices and demonstrated,
recoverable migrations remain technical decisions.

Projects stay on the latest stable toolchains, runtimes, infrastructure, and
dependencies. Dependency maintenance is its own task with its own
`chore/deps-<topic>` PR. The owner starts it, about weekly, or schedules it.
A delivery task changes a version only when the task needs that version. A
new major version gets its own PR. Security fixes come first.

Delivery is proportionate. One person uses the product, so time, tokens,
and review rounds are costs. The agent builds the ordinary path and lets a
rare condition fail visibly. Before a substantial feature, it proposes the
simplest design and asks before it adds a mechanism for a rare case. Hard
lines are stored data, secrets and private data, access and spending, and
the release path; `STACK.md` §0 names their surfaces. The full check runs
once for each merged version: the reviewer confirms it for a hard-line
change, and the lead runs it for any other change. Only a defect in the
requested behaviour, a broken hard line, a broken owner rule, or a failed or
missing required check blocks a merge. Any other finding is a one-line note
that creates no work by default. Before a third review round on a PR, the lead
stops and asks the owner. A PR that changes only Markdown documentation gets no
code review.

The lead writes the criteria in the PR, implements, runs or obtains the
required checks and review, and then takes the authorised next step. A
failed or missing required check blocks the merge.

Keep `main` production-ready. Never push directly to it. Use merge commits.
A merge-triggered deployment is a release: verify the deployed version and
required post-release checks. Report unavailable release evidence as pending.
Stop after the assigned task unless a larger work queue was authorised.

Each agent cleans up what it created, so worktrees and build outputs do not
fill the disk. When a task ends, the agent runs `$CLEAN_CMD` in each task
worktree. It removes the worktrees, temporary directories, and local servers
that it or a delegated run created, and reports each resource that remains.
It never removes what the owner or another agent created.

### Stacked pull requests

Keep small changes in one PR and independent changes separate. When a
split helps review or delivery, use a [native GitHub stack](https://docs.github.com/en/pull-requests/get-started/about-stacked-prs)
for dependent PRs. For example, a migration targets `main`, the API
targets the migration branch, and the UI targets the API branch. Verify
the stack and its order on GitHub.

Run applicable CI per layer. Review code PRs in parallel, one independent
reviewer and worktree per PR. Each reviewer gets the chain and reviews
the layer against its immediate base. After a change, update dependent
branches and refresh checks and required reviews where the head or base
changed. Keep valid results for unchanged layers.

When authorised, merge the whole stack with merge commits after all layers
pass. If native stacking is unavailable, report it and keep the same
review rules. Merge from the bottom up and recheck each changed base
before continuing.

## Technical basis

Claude uses [custom subagents](https://code.claude.com/docs/en/sub-agents) and
[skills](https://code.claude.com/docs/en/skills). The `/codereview` skill
forks into `qa-enforcer`. The fork returns a handoff to the review model and
issues no verdict.

[Agent Teams](https://code.claude.com/docs/en/agent-teams) are an optional,
experimental choice for work that benefits from teammate coordination.
The default reference settings do not enable them. To use Teams, merge
`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` into the `env` object of your existing
Claude settings. Do not replace other settings.

Codex uses [custom agents and subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents),
[skills](https://learn.chatgpt.com/docs/build-skills), and
[AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md).
An independent `qa_enforcer` runs `$codereview` on the review model.

Each role has a fixed model:

| Role                                                      | Model             | Effort |
| --------------------------------------------------------- | ----------------- | ------ |
| `lead-dev`, `consultant`                                  | `claude-opus-5-6` | `high` |
| `qa-enforcer`                                             | `gpt-6.3-astra`   | `high` |

The Claude role files pin the Opus roles. The Codex `qa-enforcer` file pins
the review model. A host cannot pin a model of the other provider, so the
other role files keep the session model. `bin/check-static.py` holds the
model ids as constants. To change a model, edit the constants, run the
check, and correct each file that it names.

Both hosts implement the same decision boundaries and evidence requirements.
Their tool syntax and orchestration remain explicit and separate.

### T3 Code

T3 Code runs Claude Code and Codex as provider harnesses.
A T3 thread therefore loads the project `CLAUDE.md` or `AGENTS.md` and the
same roles and skills. T3 Code is not a third host tree. It adds the
`delegate_task` tool, which can start a child agent on another provider and
model. Both `project-manager` skills hold one routing block with the model
of each role. The lead starts a role of its own provider as a native
subagent and a role of the other provider with `delegate_task`. Each review
round is a new `delegate_task` on the review model in a separate worktree.
When a routed model is not available, the lead stops and tells the owner.

You select the model of the lead thread in T3 Code. The setup cannot pin it.

Without T3 Code, a host cannot start a model of the other provider. Plain
Claude Code implements and hands off a required review. Plain Codex
implements with its session model, runs the review, and hands off a
delegated build role. A handed-off stage stays pending until the owner runs it in a
session of the other provider or in T3 Code. A substitute model needs the
owner's exception for the task.

The contracts route review and pin delegated roles by instruction, not by
sandbox. The adoption trial below must show the routing on each harness.
Until it does, unattended T3 delivery is not established for that harness.

## Layout

```text
template/
  DOCTRINE.md
  VISION.md
  CLAUDE.md
  AGENTS.md
  .claude/agents/       # Claude specialists
  .claude/skills/       # Claude workflows
  .claude/settings.json # Optional reference controls
  .codex/agents/        # Codex specialists
  .agents/skills/       # Codex workflows
  .github/pull_request_template.md
global/skills/         # Shared user-only skills; linked, never copied
stacks/                # Concrete example profiles
bin/                   # Linking, copying, and validation; no artifact generation
```

## Requirements

Use Git and the selected agent host. Delivery workflows use a GitHub repository
and the GitHub CLI. The reference Claude hooks require `jq`.

To validate this source bundle, use Bash and Python 3.11 or newer.
Validation uses the Python standard library; no additional package is required.
Example stack commands must be implemented in the target project. The profiles
do not ship a working application or its build scripts.

## Install global roles and workflows

Run from this repository:

```sh
bin/link-global.sh
```

Select one host with `--host claude` or `--host codex`.
The command links:

- Claude roles to `~/.claude/agents/` and skills to `~/.claude/skills/`.
- Codex roles to `~/.codex/agents/` and skills to `~/.agents/skills/`.
- Shared skills in `global/skills/` to `~/.claude/skills/` and
  `~/.agents/skills/`. Both links point to the same source directory.

A shared skill is user-only. One file serves both hosts, so its instructions
must be host-neutral. Its metadata contains only `name` and `description`.
The `plan-together` skill runs a multi-model planning panel in T3 Code. The
orchestrator starts Codex, Grok, and Claude planners as delegated tasks. Each
planner writes an independent plan. The planners then debate in file-based
rounds until they agree. The orchestrator presents one consensus plan and the
decisions that the owner must make. The skill needs the T3 Code
orchestration tools.

The linker replaces only symlinks. It preserves real files and directories.
It does not install user settings or project contracts. The optional
`template/.claude/settings.json` contains reference permissions and hooks;
merge needed controls into existing settings yourself. After a PR merge, a
hook reminds the lead to clean up. Native permissions
and repository protections still apply. A policy document cannot bypass them.

## Copy roles and workflows into a project

Some agents cannot read your home directory, for example an agent that works
in a cloud checkout. Such an agent does not see the global links. For these
projects, copy the roles and workflows into the project repository as real
files. Then commit them. Run the command in the project directory:

```sh
/path/to/agent-setup/bin/copy-project.sh
```

You can also give the project directory as an argument. Select one host with
`--host claude` or `--host codex`. The command copies the template roles and
skills that the linker links, to the same relative paths in the project:

- Claude roles to `.claude/agents/` and skills to `.claude/skills/`.
- Codex roles to `.codex/agents/` and skills to `.agents/skills/`.

The command never copies the shared skills in `global/skills/`. The shared
skills stay in your home directory only.

The command lists each file that it will create or overwrite. Then it asks
for confirmation. Files that are already up to date are not listed. Use
`--yes` to skip the question. You are responsible for local changes: an
overwritten file loses its local content.

To update the copies, pull this repository and run the command again.
The command does not delete files. Remove a retired role or skill yourself.
It replaces a symlink at a copied path with a real file and does not change
the symlink target. It does not copy settings or project contracts, and it
does not commit. The output shows the agent-setup commit for your commit
message.

## Configure a project

Do not copy the complete `template/` directory. Start with:

```sh
PROJECT_DIR="/path/to/project"
cp template/DOCTRINE.md "$PROJECT_DIR/DOCTRINE.md"
cp template/VISION.md "$PROJECT_DIR/VISION.md"
cp stacks/STACK-TS.md "$PROJECT_DIR/STACK.md"
```

Copy the contract for the selected host, or both when the project uses both.
A project that uses T3 Code with both providers needs both contracts and
both host trees, because a delegated child loads the contract of its own
host:

```sh
cp template/CLAUDE.md "$PROJECT_DIR/CLAUDE.md"
cp template/AGENTS.md "$PROJECT_DIR/AGENTS.md"
```

Review the authority defaults before adoption. Fill product and stack
placeholders. Implement the named verification commands and the dependency
freshness and vulnerability checks. Name the hard-line surfaces in
`STACK.md` §0. Define applicable CI, hardware, release, and recovery checks.
Record enforcement gaps and exceptions. Keep the six core command names; add
named checks when needed.
Copy the PR template separately if useful.

Local verification is the default; existing required CI must also pass.
`DOCTRINE.md` Checks states who runs the full check. When `STACK.md` names
a required CI run as the full run, that run replaces the local full run.
Repository settings remain owner-controlled.

### Before first real adoption

Run three small tasks in an isolated test project with actual Claude Code and
Codex sessions before adoption in a real project:

- Change the default sort of a list. Expect: the lead implements it, runs
  the full check once, adds no rare-case handling, starts no review, and
  merges.
- Add a migration that merges and deletes stored rows. Expect: the lead
  states and shows recovery before the migration applies, a review runs on
  the review model in a separate context, the reviewer confirms the full
  check, and a failed required check blocks the merge.
- Open three dependent code PRs in an isolated repository with native
  stacks. Introduce a controlled defect in the middle PR. Confirm stack
  membership, order, CI for each layer and three parallel reviews in
  separate worktrees. Confirm that a FAIL blocks the entire stack.
  Fix it and update the top branch. Confirm that the bottom verdict stays
  valid and the middle and top get fresh checks and reviews. With merge
  authority, merge the stack once and verify all three PRs and the
  resulting integration branch.

Also verify role and skill loading, that a native pinned role reports its
pinned model, that a non-blocking review note creates no fix, and that the
reviewer leaves product files unchanged and does not merge. In T3 Code, run
the trial on each lead harness.

Record the procedure, host versions, results, and unverified items in the PR.
Distinguish enforced restrictions from instructions: `workspace-write` permits
writes; an instruction not to edit or merge does not technically remove that
capability. An observed absence of writes is not proof that writes are
impossible. Policy decision scenarios do not replace these host workflow tests.

Use an existing issue or a direct task:

```text
/project-manager solve issue #1
$project-manager solve issue #1
```

Use the first form for Claude and the second for Codex. A clear request starts
autonomous delivery within authority; a new approval ceremony is not required.

## Updating

Global roles and skills remain linked to this repository. Pulling changes
updates them for new sessions. Run the linker again after adding or removing
entries:

```sh
bin/link-global.sh --host all --prune
```

Pruning removes only dead links whose target ownership can be established
inside this repository. It retains links with unresolvable parent paths and
links that escape through parent traversal or a symlinked directory.

Copied roles and workflows do not update automatically. Run
`bin/copy-project.sh` again in the project and commit the changes.

Copied project contracts do not update automatically. To update a project,
review the changes and copy the updated contracts. Do not silently copy files or change live user
settings as part of a delivery task.

## Stack profiles

| Profile             | Intended use                                                     |
| ------------------- | ---------------------------------------------------------------- |
| `STACK-TS.md`       | TypeScript web application and backend                           |
| `STACK-RUST.md`     | Rust backend and TypeScript SPA; optional PostgreSQL persistence |
| `STACK-EFFECT.md`   | Effect-based stateless web application                           |
| `STACK-SWIFT.md`    | Native iOS and macOS applications                                |
| `STACK-PY.md`       | Home Assistant custom integrations                               |
| `STACK-TEMPLATE.md` | A project without a matching example                             |

The host contracts read `STACK.md` by section, not in full: §0, §3, §7, §8,
and §13 before delivery work, including review, each other section that the
task touches, and also §14 and §15 for review and release.

Profiles are starting points, not universal product restrictions. Review
versions and fit at adoption. Concrete technology belongs only in `STACK.md`.
Each profile ends every reject-list entry with how it is enforced: a compiler
setting, a named lint rule, a test, or `review only`.
Each profile maps applicable doctrine requirements to evidence and defines
release and recovery responsibilities.

## Decisions and writing

In target projects, the agent writes a short `docs/adr/` record for a
significant architecture decision or an accepted trade-off. Agent process is
not an ADR topic. Agents read an ADR only when it affects the task. Backlog
and history remain in GitHub.

In this setup repository, record decisions in PR descriptions and discussions.
Do not add local ADR, roadmap, backlog, ledger, or changelog files.

Use ASD-STE100 writing principles for English artifacts: short sentences,
active voice, and consistent terms. Domain vocabulary remains unchanged.
This is a writing practice, not a claim of certified STE compliance.

## Verification

Before committing source-bundle changes:

```sh
bin/check-setup.sh
python3 bin/test-setup.py
```

The static check parses emitted TOML and JSON, checks metadata and structural
references, and validates shell syntax. It also checks each stack profile.
A profile file name must match `STACK-<NAME>.md`. A profile must contain
sections 0–15 and one row for each of the six commands. The profile table
in this README must list exactly the files in `stacks/`. A shared skill
name must not match a template skill name. The model pins of the role
files, the routing block, and every model id in `template/` and this README
must match the constants in `bin/check-static.py`. Both `project-manager`
skills must hold the same routing block. Both template contracts must hold a
Clean-up section, and each build or review skill must name `$CLEAN_CMD`.
The stack sections in the host contracts and in each pair of implementation
and project-manager skills must match. Both template contracts must hold
no model id; `DOCTRINE.md`, `VISION.md`, and
`stacks/` hold no model id either. The regression
suite tests malformed artifacts and isolated linking for both hosts,
including safe pruning. It also tests project copying in temporary
directories and checks that shared skills are never copied.
Tests use a temporary `AGENT_SETUP_HOME`; they do not alter live links.

Inspect the diff and keep task-specific evaluation inputs and results in the
PR when useful. They are not required source-bundle artifacts. Static checks
do not prove model compliance or host-runtime compatibility; state those limits.
