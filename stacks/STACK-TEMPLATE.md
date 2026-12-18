# STACK.md — `<stack name>` profile

> **Template — copy to your project as `STACK.md` and replace every `<…>` placeholder.**
> `<One-sentence summary: language + frameworks + build tooling.>`
>
> `DOCTRINE.md` holds the shared rules. The selected host contract defines agent operation and authority. This file gives their concrete application: types, boundaries, commands, budgets, release controls, and evidence. Define all six `$*_CMD` variables in §3. Complete §14–15 before adoption. This profile does not grant authority beyond the project contract.

---

## 0. Project shape

- **Hard-line surfaces** (`DOCTRINE.md` → Hard lines):
  - Stored data that the app cannot fetch again: `<tables, files, or stores>`.
  - Secrets and private data: `<credentials, private fields, logs>`.
  - Access control and spending: `<auth checks, paid API calls>`.
  - The release path and its checks: `<deploy pipeline, required CI jobs>`.
- A hard line is about the consequence, not the file path.

- **Shape:** `<UI app | backend service | CLI | library | …>`
- **Critical execution path:** `<the surface that must never block — UI thread / event loop / request hot path>`
- **Applicable states:** Handle the loading, empty, and error states the owner can meet in that view. `<product-specific states, if any>`
- **Recommended repository layout:** `<optional — a directory sketch with module responsibilities and permitted dependency directions; each layer needs a current purpose>`

---

## 1. Language & Runtime

- **Primary language:** `<language + version>`
- **Strictness mode:** `<the strictest type / concurrency mode the toolchain offers — exact compiler flags or lint config. The doctrine requires the strictest mode declared here, with no new warnings.>`
- **Target runtime:** `<runtime + version>`
- **Minimum runtime version:** `<the floor — agents may never lower it; it is user-owned>`
- **Package manager:** `<tool>`
- **Lockfile:** `<path>`
- **Dev-environment provisioning:** `<how a fresh checkout reaches a working environment with one command — e.g. mise install, and which file pins the tool/runtime versions>`

---

## 2. Frameworks

| Concern              | Framework / library | Notes                              |
| -------------------- | ------------------- | ---------------------------------- |
| UI / interface layer | `<…>`               |                                    |
| State / observation  | `<…>`               | `<patterns forbidden in new code>` |
| Concurrency          | `<…>`               |                                    |
| Networking           | `<…>`               |                                    |
| Persistence          | `<…>`               |                                    |
| Logging              | `<…>`               | `<the banned debug-output calls>`  |
| Testing              | `<…>`               |                                    |
| Formatting / linting | `<…>`               |                                    |

---

## 3. Build & verify commands

All six variables MUST be defined — every skill and agent dereferences them. Route them through one declared entry point (package scripts, Makefile, …) that is the single source of truth; never invoke the underlying tools directly from commits, CI, or agent scripts.

| Variable      | Command                                                                            |
| ------------- | ---------------------------------------------------------------------------------- |
| `$FORMAT_CMD` | `<…>`                                                                              |
| `$LINT_CMD`   | `<…>`                                                                              |
| `$BUILD_CMD`  | `<…>`                                                                              |
| `$TEST_CMD`   | `<…>`                                                                              |
| `$VERIFY_CMD` | `<one command: format-check → lint/type/security checks → build → required tests>` |
| `$CLEAN_CMD`  | `<one command: remove the build outputs, dependency installs, caches, and temporary files of this checkout>` |

`$CLEAN_CMD` frees the disk space of one checkout. It removes the build output, dependency installs, caches, test reports, and temporary files that the commands above create inside the checkout. It stops and removes the local servers that this checkout started. It names each path explicitly. It never runs `git clean`, and it keeps tracked files, uncommitted source files, and ignored files that hold local configuration or secrets, such as `.env`. It does not touch shared caches outside the checkout. A second run does nothing.

Name additional checks below. A dependency maintenance task uses the freshness and vulnerability checks.

- **Fast check:** `<one command for development: the static checks and the tests that need no network, container, or external service; it does not replace $VERIFY_CMD>`
- **Tests that CI does not run:** `<each required test outside CI and the surface that triggers it, or none>`
- **Local services:** `<each local service that a command needs (database, cache, container runtime); the task that starts it without a question to the user and waits until it is ready; its isolation for parallel checkouts; what the task removes; and whether an agent sandbox blocks the service, with the action for that case>`
- **Dependency freshness check:** `<read-only command or procedure that lists newer stable releases for every pinned runtime, toolchain, infrastructure component, and dependency surface>`
- **Vulnerability check:** `<read-only commands that match every pinned dependency, toolchain, runtime, container image, and infrastructure version against version-matched advisory databases, including known malicious package versions; name each uncovered surface>`

---

## 4. Performance budgets

Targets. Measure one when the request, `VISION.md`, or a §14 check names it.

- **Critical-path budget:** `<frame time / request p99 / event-loop stall limit>`
- **Cold start:** `<…>`
- **Memory ceiling:** `<…>`
- **Bundle / binary size:** `<…>`

---

## 5. Persistence shape

- **Storage primitive:** `<the one allowed primitive; name the ones that are not the default>`
- **Persisted entities:** declared by `VISION.md → Persistence and Privacy Posture`.
- **Schema migration policy:** `<how decode / migration failures degrade gracefully instead of crashing>`
- **Forbidden persistence:** anything declared forbidden in `VISION.md → Persistence and Privacy Posture`.

---

## 6. Approved dependencies

Prefer supported platform capabilities. Each new dependency needs a one-line reason. The lead can approve routine libraries within project authority; new providers, external data transfers, costs, or material lock-in need owner approval.

| Dependency | Version | Why it earns its place | Approver | Date  |
| ---------- | ------- | ---------------------- | -------- | ----- |
| `<…>`      | `<…>`   | `<…>`                  | `<…>`    | `<…>` |

---

## 7. Stack-specific reject-list additions

Hard rules for this stack; the code-review workflow checks applicable entries. End each entry with `Enforced by:` and the mechanism: a compiler or type-checker setting, a named lint rule, a test, or `review only`. Name only a mechanism that exists in this stack's tools; when unsure, write `review only`. When an entry has several parts, mark each part.

Prefer a mechanical check to a prose rule. When you add an entry, add its check in the same change. Use `review only` when no practical check exists. A mechanism named here must be enabled in the project's checks (§3, §14). A narrow inline reason names the constraint. It does not grant a deviation (§13).

- `<the type / concurrency escape hatches that are banned without an inline justification naming the underlying-API constraint>`. Enforced by: `<lint rule, compiler setting, or review only>`.
- `<the banned debug-output calls>`. Enforced by: `<lint rule or review only>`.
- `<framework patterns forbidden in new code>`. Enforced by: `<lint rule, test, or review only>`.
- `<implicit timezone conversion, mixing instants/calendar values/durations, and manual UTC-offset arithmetic — see §10>`. Enforced by: `<lint rule, test, or review only>`.
- Hidden retries, unbounded timeouts, and uncontrolled randomness, clock, or live network access in tests. Enforced by: `<lint rule, test, or review only>`.
- `<…>`. Enforced by: `<…>`.

---

## 8. Logging & privacy

- **Logger:** `<the one logger>`
- **PII redaction:** `<the concrete mechanism>`
- **Crash / error reporting:** `<none by default; anything added is an approved dependency with a data-flow justification>`

---

## 9. Background & lifecycle

- **Allowed background work:** `<…>`
- **Forbidden background work:** `<…>`

---

## 10. Time & timezones

Choose the time type by meaning. Calendar values are not necessarily instants.

- **Instant:** `<absolute instant type; UTC wire and storage format>`.
- **Calendar value:** `<date-only / local-time types; explicit calendar and IANA zone when conversion to an instant is required>`.
- **Duration:** `<duration type and unit; monotonic clock for elapsed time>`.
- **Conversion:** `<boundary validation and named conversion functions; policy for missing or repeated times at DST transitions>`.
- **Tests:** `<injectable clock; date-only, DST, zone-change, and elapsed-time cases where relevant>`.

---

## 11. Design guidelines & UX thresholds _(optional — UI-facing projects)_

_Declare the platform's design authority and the documented numeric thresholds to design to. Remove this section for projects with no user-facing surface._

- **Design authority:** `<the platform's design guidelines, e.g. Apple HIG, Material Design, WCAG>`
- **Documented thresholds to design to:** `<component → threshold, e.g. "dialog option count → verified platform limit and source">`
- **Input paths:** `<what must stay fully operable — keyboard / pointer / touch / screen reader>`

---

## 12. Best practices source

Name official, version-relevant documentation for this stack. Consult it when
an API, platform rule, or material technology decision is uncertain. Use the
documentation tools available in the current host; do not assume another
agent has the same tools. Cite relevant sections in the decision or review.

- **Sources:** `<official documentation URLs>`.

---

## 13. Scoped exceptions

Do not weaken a rule or check to make a change pass. Only the owner approves
an exception. Record each lasting exception as one row. No ADR is required.

| Rule or check (scope) | Reason (substitute evidence, approving PR) | Expiry or reassessment condition |
| --------------------- | ------------------------------------------ | -------------------------------- |
| _(none)_              | —                                          | —                                |

---

## 14. Applicability and evidence

Evidence for a change is these checks and a test of the promised behaviour
(`DOCTRINE.md` → Checks). Run the fast check while you work. Run the full
check once on the version to merge: the required CI run named here, or
`$VERIFY_CMD`. A failed or missing required check blocks the merge. An
unavailable tool is a gap, not a pass.

- **Fast check:** `<the §3 fast check>`.
- **Full check:** `$VERIFY_CMD`, or the required CI run: `<CI job name, or none>`.
- **Security:** `<pinned secret, dependency-vulnerability, and static-security scanners in $VERIFY_CMD>`.
- **Interfaces and journeys:** `<integration, contract, migration, and recovery checks that apply>`. Run a journey check when the request or `VISION.md` names a journey.
- **Release:** after release, the deployed version and the §15 health or smoke check.

### Example check configuration

These tools are examples. On adoption, select the checks that apply and wire
them into §3. Do not lower an adopted check to make a change pass.

| Check                 | Tool                                               | Threshold / acceptance condition                           |
| --------------------- | -------------------------------------------------- | ---------------------------------------------------------- |
| Formatting            | `<formatter check mode>`                           | `<no differences>`                                         |
| Types                 | `<strict compiler/type checker>`                   | `<no errors or new warnings; identify untyped boundaries>` |
| Lint                  | `<selected ecosystem rules>`                       | `<no rule violations>`                                     |
| Dead code             | `<unused-code analyser>`                           | `<no unexplained findings; dynamic entry points checked>`  |
| Dependency directions | `<module visibility/import checker>`               | `<no forbidden edges; list unenforced boundaries>`         |
| Secrets               | `<secret scanner and scan scope>`                  | `<no confirmed exposed secrets>`                           |
| Vulnerabilities       | `<resolved-dependency scanner/advisory procedure>` | `<declared risk threshold; all findings triaged>`          |
| Tests                 | `<unit/integration/critical-flow tools>`           | `<required cases pass>`                                    |

For every unsupported tool or platform, name the enforcement gap and credible
replacement evidence, such as independent boundary review and targeted
failure tests. State what the replacement cannot show. Missing required
evidence still blocks merge.

Pin scanner versions and configuration with the project tools. Scanners must
redact findings. Do not send source or dependency data to a new
external provider without the required authorization. An unavailable scanner
is a recorded gap, not a successful check. Use property, mutation, or
coverage analysis only when the request or a hard line needs it.

---

## 15. Release, recovery, and maintenance

Mark an item below `not applicable` with a short reason tied to the project
purpose.

- **Release:** `<trigger, target environments, command/job, required permissions, and version identifier>`.
- **Observe:** `<health/smoke check, diagnostic source, and bounded observation window>`.
- **Recover:** `<rollback/roll-forward command, data backup/restore checks, compatibility window, and responsible lead>`.
- **Data:** `<persisted data, purpose, retention/deletion policy, migration and recovery tests; explain exclusions>`.
- **Infrastructure:** `<each infrastructure component (database, cache, message broker, object storage, container base image, build or deployment platform, managed service), its version in each environment, and how to read that version>`.
- **Dependencies:** `<update policy under DOCTRINE.md → Dependencies: minimum release age, packages that upgrade together, and the trial for a new runtime or toolchain line>`.

The responsible lead verifies the integrated release within the adopted
project authority. Main remains production-ready. Added cost, a new provider
or external data transfer, material lock-in or product change, and irreversible
production-data changes require owner approval unless already authorized by
an applicable policy. Required owner tests block merge. Stop after the agreed
task and release checks; report follow-up needs without taking new backlog
work. Apply the same evidence requirements to maintenance updates.
