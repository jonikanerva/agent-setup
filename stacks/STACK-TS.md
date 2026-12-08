# STACK.md — Strict TypeScript / Node LTS / Hono / React / Vite / Vitest profile

> Strict TypeScript monorepo with a Hono backend (`apps/api`), a React + Vite frontend (`apps/web`), and a shared `packages/shared` module. pnpm workspaces, Vitest for tests.

Use with `DOCTRINE.md` (P1–P9) and the selected host contract. This is an
example profile, not evidence that a project has implemented its checks. On
adoption, confirm its scope, pin versions, define each command, and complete
§14–15. Record exclusions and gaps. A profile does not grant merge or release
authority beyond the adopted project contract.

---

## 0. Project shape

- **Project risk rationale:** identify affected people, data, and dependent systems. Record failure consequences, material uncertainty, and reversibility.
- **Change risk:** `DOCTRINE.md` (introduction) decides the risk class of each changed surface. High-class surfaces of this project: `<paths and concerns: stored data, schema and migrations, secrets and access control, private data, spending, the release path, and the check and CI gates>`. Every other surface has the light class. A class does not waive a required check.

- **Shape:** UI app (`apps/web`) + backend service (`apps/api`).
- **Critical execution path:** the browser main thread / React render path on the web; the per-request hot path on the API.
- **Applicable states:** web surfaces handle awaiting-first-data, success, empty, degraded, offline, error (plus product-specific); API responses are typed success / typed error.

---

## 1. Language & Runtime

- **Primary language:** TypeScript 6.0
- **Strictness mode:** `"strict": true`, `"noUncheckedIndexedAccess": true`, `"exactOptionalPropertyTypes": true`, `"noImplicitOverride": true`, `"verbatimModuleSyntax": true`. ESLint with `@typescript-eslint/strict-type-checked`.
- **Target runtime:** Node.js 24 LTS; pin the supported patch version in `mise.toml`
- **Minimum runtime version:** Node 24.0 (no back-deployment to Node 22 / 20)
- **Package manager:** pnpm (workspaces)
- **Lockfile:** `pnpm-lock.yaml`
- **Dev-environment provisioning:** [`mise`](https://mise.jdx.dev/) is the single bootstrap. `mise install` provisions **every pinned tool and runtime version** from `mise.toml` — the exact Node.js 24 interpreter and `pnpm` — so a fresh checkout reaches a reproducible environment with one command. Wire dependency install as a mise task (e.g. `mise run setup` → `pnpm install`) so `mise install` followed by that task fully bootstraps. `mise.toml` is the source of truth for tool/runtime versions; commit it alongside the lockfile.
- **Pinning surfaces (two layers, each owns one):** `mise.toml` pins tool/runtime versions (Node, pnpm); `pnpm-lock.yaml` pins the resolved dependency graph. Never rely on a globally-installed Node or pnpm — go through mise so local and any CI use identical versions.

---

## 2. Frameworks

| Concern                  | Framework / library                                                                 | Notes                                                                     |
| ------------------------ | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| Backend HTTP framework   | Hono                                                                                | Edge-runtime-friendly, web-standards-aligned                              |
| Frontend UI              | React 19                                                                            | Function components only                                                  |
| Build tool               | Vite 8                                                                              | For `apps/web`                                                            |
| State / observation      | React built-ins (`useState`, `useReducer`) + signals where appropriate              | No Redux / MobX by default                                                |
| Routing                  | TanStack Router (frontend) / Hono router (backend)                                  |                                                                           |
| Data fetching (frontend) | TanStack Query                                                                      |                                                                           |
| Validation               | Zod                                                                                 | Boundary validation for every external input (HTTP, env, persisted state) |
| Persistence              | declared per project — common defaults: SQLite via Drizzle, IndexedDB via idb, none |                                                                           |
| Testing                  | Vitest 4 (unit + integration)                                                       | Playwright optional for end-to-end                                        |
| Logging                  | pino                                                                                | structured, JSON-friendly                                                 |
| Telemetry                | none by default                                                                     | Add only with explicit `STACK.md` approval                                |
| Formatting               | Prettier 3                                                                          |                                                                           |
| Linting                  | ESLint 10 with @typescript-eslint flat config                                       |                                                                           |

---

## 3. Build & verify commands

| Variable      | Command                                                                             |
| ------------- | ----------------------------------------------------------------------------------- |
| `$FORMAT_CMD` | `pnpm format`                                                                       |
| `$LINT_CMD`   | `pnpm lint`                                                                         |
| `$BUILD_CMD`  | `pnpm build`                                                                        |
| `$TEST_CMD`   | `pnpm test`                                                                         |
| `$VERIFY_CMD` | `pnpm test-all` (format-check → type/lint/security checks → build → required tests) |

Implement these scripts in the adopting project; this profile does not supply `package.json`. Bootstrap with `mise install` (pinned Node/pnpm versions). The `package.json` scripts are the single source of truth. Never invoke `eslint`, `tsc`, `vitest`, or `vite` directly from commits, CI, or agent scripts.

**Fast check:** `pnpm light` for development: the static checks and the tests that need no network, container, or external service. Implement it in the project. It does not replace `$VERIFY_CMD`. Name here each required test that CI does not run.

**Local services:** a task that needs a local service, for example PostgreSQL, starts the service itself and waits until it is ready (`DOCTRINE.md` P7). When the service runs in a container, the task also starts a stopped container runtime without a question to the user. Each run uses a server of its own on a free local port, so parallel worktrees share no state. When an agent sandbox blocks the container runtime, the task reports that cause and that it must run outside the sandbox.

**Dependency freshness check:** `pnpm outdated --recursive` and `mise outdated --bump`. The first command lists newer package releases. The second command lists newer Node, pnpm, and other mise tool releases outside the current pins. Also compare each infrastructure version in §15 with its latest stable release.

**Vulnerability check:** `pnpm audit` and `osv-scanner scan source -r .` for the lockfile and mise tools. `osv-scanner scan image <image>` for each container image. Compare each runtime and infrastructure version in §15 with its vendor security advisories. Record each surface without scanner coverage.

---

## 4. Performance budgets

- **API request p99:** 100 ms (per route, excluding upstream calls).
- **API request p50:** 30 ms.
- **Cold start (edge runtime):** < 500 ms.
- **Cold start (Node):** < 2 s.
- **Web bundle:** < 200 KB gzipped initial JS, < 50 KB gzipped initial CSS.
- **Time to Interactive (web, slow 4G simulation):** < 3 s.
- **Memory ceiling (API container):** < 512 MB resident.

---

## 5. Persistence shape

- **Storage primitive:** declared per project. Common defaults:
  - Backend: SQLite via Drizzle ORM, or PostgreSQL via Drizzle if multi-instance.
  - Frontend: IndexedDB via idb, or `localStorage` for tiny single-user state.
- **Persisted entities:** declared by `VISION.md → Persistence and Privacy Posture`.
- **Schema migration policy:** numbered migrations under `apps/api/db/migrations/` (or equivalent). Drizzle generates them; agents review them before applying.
- **Forbidden persistence:** anything declared forbidden in `VISION.md → Persistence and Privacy Posture`.

---

## 6. Approved dependencies

Prefer supported platform capabilities. New dependencies need a PR rationale for necessity, provenance, maintenance, licence, transitive cost, and replacement cost. The lead can approve routine libraries within project authority. New providers, external data transfers, costs, or material lock-in need owner approval. The list is a starting point, not a requirement to install unused packages.

| Dependency               | Version | Why it earns its place                                | Approver  | Date       |
| ------------------------ | ------- | ----------------------------------------------------- | --------- | ---------- |
| `hono`                   | `^4.12` | Backend HTTP framework — the project's chosen default | (default) | (template) |
| `react`                  | `^19`   | Frontend UI framework                                 | (default) | (template) |
| `vite`                   | `^8`    | Frontend build tool                                   | (default) | (template) |
| `vitest`                 | `^4`    | Test runner                                           | (default) | (template) |
| `zod`                    | `^4`    | Boundary validation for every external input          | (default) | (template) |
| `pino`                   | `^10`   | Structured logging                                    | (default) | (template) |
| `@tanstack/react-query`  | `^5`    | Frontend data fetching cache                          | (default) | (template) |
| `@tanstack/react-router` | `^1`    | Frontend routing                                      | (default) | (template) |
| `eslint`                 | `^10`   | Linter                                                | (default) | (template) |
| `@typescript-eslint/*`   | `^8`    | TS-aware lint rules                                   | (default) | (template) |
| `prettier`               | `^3`    | Formatter                                             | (default) | (template) |
| `typescript`             | `^6.0`  | Language                                              | (default) | (template) |

---

## 7. Stack-specific reject-list additions

Each entry ends with how it is enforced: a compiler or type-checker setting, a named lint rule, a test, or `review only`. A mechanism named here must be enabled in the project's checks (§3, §14); `review only` is an enforcement gap that the reviewer checks by hand. A narrow inline reason names the constraint. It does not grant a deviation (`DOCTRINE.md` P8; §13).

- `any` (explicit or implicit via `@typescript-eslint/no-explicit-any`) without an inline `// reason: ...` justification. Enforced by: `@typescript-eslint/no-explicit-any` (in `strict-type-checked`) for explicit `any`; tsc `noImplicitAny` (part of `strict`) for implicit `any`. The inline reason is review only.
- `as` casts that bypass type checking — use `satisfies` or a runtime guard. Enforced by: `@typescript-eslint/consistent-type-assertions` with `assertionStyle: "never"`. This rule is not in `strict-type-checked`, so the project turns it on.
- `// @ts-ignore` / `// @ts-expect-error` without an inline explanation that names the underlying constraint. Enforced by: `@typescript-eslint/ban-ts-comment` (in `strict-type-checked`). It bans `@ts-ignore` and requires a description of at least 10 characters on `@ts-expect-error`. Whether the description names the constraint is review only.
- `moment` / `moment.js` in new code — use supported platform APIs or an approved time library. Enforced by: ESLint `no-restricted-imports` with `moment` listed.
- Treating local calendar values as UTC instants without their required calendar/zone, or manual UTC-offset arithmetic (see §10). Enforced by: review only.
- Host-local `Date` arithmetic for zoned calendar rules; parsing a local-format string as an instant without a declared timezone. Enforced by: review only.
- Full-import of `lodash` (`import _ from 'lodash'`) — import single functions only, or use the standard library equivalent. Enforced by: ESLint `no-restricted-imports` for the `lodash` default import.
- Raw `fetch` without zod-validated response parsing for any external network call. Enforced by: review only.
- `console.log` / `console.warn` / `console.error` in shipped code — use the `pino` logger. Enforced by: ESLint `no-console`. The choice of `pino` is review only.
- Default exports for non-component, non-route modules — prefer named exports for tree-shakability and refactor safety. Enforced by: review only.
- `useEffect` with empty dependency arrays for data fetching — use TanStack Query. Enforced by: review only.
- Class-based React components — function components only. Enforced by: review only.
- Redux, MobX, Recoil, Jotai unless `Section 6 → Approved Dependencies` explicitly authorises them. Enforced by: ESLint `no-restricted-imports` for those packages.
- `process.env.X` reads outside a single `env.ts` module that validates with zod and re-exports a typed constant. Enforced by: ESLint `no-restricted-properties` on `process.env`, with an override that allows `env.ts`. Validation with zod in `env.ts` is review only.
- Hidden retries, unbounded timeouts, and uncontrolled randomness, clock, or live network access in tests. Enforced by: review only.

---

## 8. Logging & privacy

- **Logger:** `pino` with structured JSON output and per-environment formatters.
- **PII redaction:** `pino` `redact` paths configured in the logger setup. Allowlist log fields; default is to drop unknown fields rather than log them.
- **Crash / error reporter:** none by default. If added (e.g. Sentry), declare it in `Section 6 → Approved Dependencies` with explicit data-flow justification.

---

## 9. Background & lifecycle

- **Allowed background work:** scheduled cron jobs (defined in code, not the deploy platform), declared explicitly per service in `apps/api/src/jobs/`.
- **Forbidden background work:** long-polling websockets that keep a connection alive without active user interaction; background tabs that drive expensive computation; service workers that retain data forbidden by `VISION.md`.

---

## 10. Time & timezones

- **Instant:** `Date`, or `Temporal.Instant` where runtime support or an approved polyfill is declared. Validate external values with Zod. Store and exchange instants as UTC ISO-8601 (`Z`) or explicitly typed epoch values.
- **Calendar value:** use validated date-only or local-time fields. With Temporal, use `PlainDate` / `PlainTime`; use a named IANA zone for schedules that resolve to instants. Do not turn a birthday or recurring local schedule into a fixed UTC timestamp.
- **Duration:** use a typed value with an explicit unit, or `Temporal.Duration` when selected. Use a monotonic clock for elapsed-time measurement; distinguish elapsed hours from calendar days.
- **Conversion:** use supported calendar/zone APIs. Set `timeZone` explicitly for `Intl.DateTimeFormat`. Define handling for missing and repeated local times. Never compute timezone offsets by hand.
- **Tests:** inject the clock or use Vitest fake timers. Cover DST and zone changes when relevant. Test results must not depend on the host timezone.

---

## 11. Design guidelines & UX thresholds

- **Design authority:** WCAG 2.2 AA + native HTML semantics (browser platform conventions). Semantic elements first; ARIA only when no native element fits.
- **Documented thresholds to exercise at the threshold:**
  - Pointer target size ≥ 24×24 CSS px (WCAG 2.5.8).
  - Text contrast ≥ 4.5:1 body / 3:1 large text (WCAG 1.4.3).
  - Visible focus indicator on every interactive element (WCAG 2.4.7).
- **Input paths:** full keyboard operability; focus order follows DOM order; no pointer-only interactions.

---

## 12. Best practices source

Consult current, version-relevant MDN, Node.js, TypeScript, and the selected framework documentation for uncertain APIs, platform rules,
and material design decisions. Use the documentation tools available in the
current host. Cite the relevant section in the decision or review. Do not
require every role to repeat the same lookup or assume host-specific tools.

---

## 13. Scoped exceptions

Do not weaken a rule or check to make a change pass. The responsible lead
resolves exceptions within project authority, with an independent reviewer.
The change author must not approve their own weaker acceptance or checks.
Escalate changes beyond that authority and unresolved material risks to the
owner. Record significant design decisions separately in concise `docs/adr/`
files. Read them when relevant; keep backlog and change history in GitHub.

| Rule / scope | Reason and consequences | Compensating evidence | Responsible lead / reviewer / approval | Expiry or reassessment |
| ------------ | ----------------------- | --------------------- | -------------------------------------- | ---------------------- |
| _(none)_     | —                       | —                     | —                                      | —                      |

---

## 14. Applicability and evidence

On adoption, fill in local commands, environments, known gaps, and any
existing required CI jobs. P1–P9 refer to `DOCTRINE.md`. Run required tests
and the full `$VERIFY_CMD` locally for the exact mergeable version against
the current integration base. Failed or missing required local checks block
merge. Existing required CI must also pass; follow `DOCTRINE.md` P6 and
the local host contract for the full verification and CI policy.
To make a required CI run the full run (`DOCTRINE.md` P6), name that run
in §3; the local full run is then the fallback.
Keep this matrix current. Assign each applicable check a phase:
before merge or after release. Missing pre-merge evidence blocks merge;
missing post-release evidence blocks a claim of successful release. A future
production deployment is not a prerequisite for approving its PR.
Do not report full acceptance from a local subset. Record results for the exact commit and
environment; missing required evidence blocks acceptance without a reviewed
§13 exception. Reviewers assess whether checks detect meaningful violations.
Apply P6 to material claims: retain procedures or scripts,
safe inputs or reconstruction steps, expected outcomes, and results. Link the
evidence location from the PR. Trace expectations to original requirements,
independent source evidence, or labelled provisional assumptions. Passing a
test of an assumption does not establish its validity. Include challenge
cases beyond supplied examples. Report unrepeatable claims and their limits;
they cannot count as passed required checks.

For §14–15, a release, monitoring, migration, or recovery item may be
`not applicable` with a short reason tied to project purpose. A CLI or library
label does not waive these duties as a group. An unsupported tool is a gap,
not a reason to claim the requirement does not apply.

| Doctrine / applicability             | Required evidence                                                                                                                                                    | Environment / gap to resolve                                                                                                    |
| ------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| P1, P6: every task                   | Acceptance criteria, material failure cases, assumptions, and their check mapping in the issue or PR                                                                 | Lead prepares; independent review for material changes                                                                          |
| P2–P5: changed code and dependencies | Strict types, format/lint, module-boundary checks, boundary validation, deterministic tests, dependency rationale                                                    | Required locally; existing required CI also passes; declare checks that rely on review                                          |
| P5–P6: changed data boundaries       | Meaning-preserving normalisation; declared independent-item or atomic failure containment; tests for transformations, mixed valid/invalid items, and atomic failures | Preserve decision-relevant distinctions, precision, and uncertainty; test containment per boundary, not a universal skip policy |
| P3, P7: security and dependencies    | Gitleaks for changed files/history; locked-dependency vulnerability scan; supported static-security rules                                                            | Wire pinned tools into `pnpm test-all`; name scanner/rules and uncovered surfaces on adoption                                   |
| P5–P7: API and web journeys          | Vitest integration/contract tests; Playwright for critical flows, keyboard and supported accessibility checks; migration/recovery tests when storage changes         | Local with representative browser/service; existing required CI also passes; record hardware or external-service gaps           |
| P7: release and recovery             | Before merge: release readiness and migration/recovery evidence. After release: deployed version and required health/smoke results (§15)                             | Target environment; a successful build does not prove release success                                                           |
| P8–P9: material changes              | Current setup instructions, significant ADRs, independent review of the integrated result, explicit limitations                                                      | Separate reviewer context; no read-all-ADR prerequisite                                                                         |

### Example check configuration

These tools and numeric limits are examples, not universal mandates. On
adoption, select and justify the applicable checks, scope, and acceptance
conditions. Record required checks in the §3 entry points; optional example
tools need the normal dependency assessment. Do not lower an adopted gate
merely to make a change pass. Existing §13 exception rules still apply.

| Check                 | Tool                                                                                    | Threshold / acceptance condition                                                    | Principle |
| --------------------- | --------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- | --------- |
| Formatting            | Prettier check mode                                                                     | No format differences                                                               | P3, P8    |
| Types                 | TypeScript compiler with §1 strict flags                                                | No type errors or new warnings                                                      | P3        |
| Lint                  | ESLint with typescript-eslint                                                           | No violations of selected rules                                                     | P3        |
| Complexity            | [ESLint complexity](https://eslint.org/docs/latest/rules/complexity)                    | Example: cyclomatic complexity ≤ 10 per function                                    | P3, P4    |
| Dead code             | typescript-eslint unused checks; [Knip](https://knip.dev/) if selected                  | No unexplained unused symbols, exports, files, or dependencies                      | P3, P7    |
| Dependency directions | [ESLint restricted imports](https://eslint.org/docs/latest/rules/no-restricted-imports) | No forbidden edges between API, web, and shared packages                            | P4        |
| Secrets               | Gitleaks over declared source/history scope                                             | No confirmed exposed secrets                                                        | P3, P7    |
| Vulnerabilities       | [pnpm audit](https://pnpm.io/cli/audit)                                                 | Example: no unresolved high/critical advisories; triage all findings                | P2, P7    |
| Tests                 | Vitest; Playwright for required user journeys                                           | All required cases pass locally; challenge material assumptions and transformations | P5, P6    |

Knip needs correct entry points. Restricted-import rules do not cover all
dynamic loading. Record these gaps; inspect affected loading paths and test
the relevant integration. A clean scan does not prove complete coverage.

Pin scanner versions and configuration with the project tools. Scanners must
redact findings. Do not send source or dependency data to a new
external provider without the required authorization. An unavailable scanner
is a recorded gap, not a successful check. Select proportionate property,
mutation, and coverage analysis when it tests a named risk; scores do not
replace behavioural evidence.

---

## 15. Release, recovery, and maintenance

Apply §14's purpose-based applicability assessment to each item below.
Record a short reason for each `not applicable` item; retain the relevant
distribution, compatibility, diagnosis, and data obligations.

- **Release:** declare the web/API deployment jobs, environments, immutable version identifier, configuration validation, and required permissions. Record whether merging `main` deploys automatically.
- **Observe:** verify deployed versions, API health, and one critical web journey. Declare a bounded observation window and the diagnostic source.
- **Recover:** define rollback or roll-forward to a known artifact. For database changes, test migration from supported schemas and backup restoration; preserve compatibility during rollout.
- **Data:** document each store's purpose, retention/deletion rules, credentials, and access boundary. A cache reset is not a recovery plan for durable data.
- **Dependencies:** apply `DOCTRINE.md` P7. Set pnpm `minimumReleaseAge` (for example 1440 minutes). Exclude a version from it only for a security fix. Move to a new Node LTS line when that line is in active LTS and a tooling trial passes. Record each infrastructure component, for example a database, cache, message broker, object storage, or container base image, with its version in each environment. Keep test and production on the same major version.

The responsible lead verifies the integrated release within the adopted
project authority. Main remains production-ready. Added cost, a new provider
or external data transfer, material lock-in or product change, and irreversible
production-data changes require owner approval unless already authorized by
an applicable policy. Required owner tests block merge. Stop after the agreed
task and release checks; report follow-up needs without taking new backlog
work. Apply the same evidence requirements to maintenance updates.
