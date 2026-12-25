---
name: codereview
description: Hand a PR review off to the routed review model; this Claude context issues no verdict.
context: fork
agent: qa-enforcer
user-invocable: true
allowed-tools: Read, Grep, Glob, Bash, WebFetch
argument-hint: <PR number or URL>
---

# Review handoff

This project routes code review to the review model in the routing block of
the `project-manager` skill. This Claude context issues no verdict. Do not
edit, push, or merge.

Read the PR and return a review handoff to the lead:

- the PR URL, the current head and base SHAs;
- for a stack, the dependency chain and the scope of this layer;
- the request or issue, and the criteria in the PR;
- a pointer to the routing block of the `project-manager` skill.

Then stop.
