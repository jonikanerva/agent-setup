# STACK.md — Swift 6 / SwiftUI / Xcode profile

> Native Swift 6 + SwiftUI applications for iOS and macOS. Use Apple frameworks by default. Select the applicable targets when adopting this profile.

Use with `DOCTRINE.md` and the selected host contract. This is an
example profile, not evidence that a project has implemented its checks. On
adoption, confirm its scope, pin versions, define each command, and complete
§14–15. Record exclusions and gaps. A profile does not grant merge or release
authority beyond the adopted project contract.

---

## 0. Project shape

- **Hard-line surfaces** (`DOCTRINE.md` → Hard lines). Examples; replace them on adoption:
  - Stored data that the app cannot fetch again: SwiftData stores and files that hold user records.
  - Secrets and private data: Keychain credentials, private fields in logs.
  - Access control and spending: entitlements, in-app purchases, paid API calls.
  - The release path and its checks: signing, archive, and distribution jobs.
- A hard line is about the consequence, not the file path.

- **Shape:** native iOS and/or macOS UI app. Declare the supported targets; remove inapplicable platform examples.
- **Critical execution path:** the main actor / UI thread (one display frame).
- **Applicable states:** Handle the loading, empty, and error states the owner can meet in that view.

---

## 1. Language & Runtime

- **Primary language:** Swift 6 language mode with the compiler bundled in the project-pinned Xcode release
- **Strictness mode:** `SWIFT_VERSION = 6.0`, `SWIFT_STRICT_CONCURRENCY = complete`. No new warnings; no `@preconcurrency` ratchet-loosening.
- **Target runtime:** selected iOS 26+ and/or macOS 26+ targets
- **Minimum runtime version:** declare the floor per selected target; defaults are iOS 26.0 and macOS 26.0. Do not lower an adopted floor without assessing compatibility and product impact.
- **Package manager:** Swift Package Manager (`Package.resolved`)
- **Lockfile:** `<AppName>.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved` (or workspace equivalent), when packages exist.
- **Environment:** pin the Xcode version/build and required SDKs, simulator runtimes, and formatter in the project setup instructions. Provide `make setup` to check prerequisites and resolve pinned packages. Document signing requirements without storing credentials.

---

## 2. Frameworks

| Concern             | Framework / library                                                           | Notes                                                                                          |
| ------------------- | ----------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| UI / view layer     | SwiftUI                                                                       | AppKit (macOS) or UIKit (iOS) adapters when needed                                             |
| Design language     | Platform system components and materials                                      | Do not reimplement chrome by hand                                                              |
| State / observation | Observation (`@Observable`, `@State`, `@Bindable`, `@Environment`)            | No `ObservableObject` / `@StateObject` / `@ObservedObject` / `@EnvironmentObject` for new code |
| Concurrency         | async / await, `AsyncSequence`, actors, structured concurrency                |                                                                                                |
| Navigation          | `NavigationStack`, `NavigationSplitView`, windows and sheets as supported     | No `NavigationView`                                                                            |
| Networking          | `URLSession` async / await                                                    |                                                                                                |
| Persistence         | Platform storage selected for the data                                        | UserDefaults for preferences; SwiftData/files when justified                                   |
| Ephemeral cache     | `NSCache` wrapped in an actor                                                 |                                                                                                |
| Localization        | String Catalogs (`.xcstrings`) + `LocalizedStringResource`                    | No `.strings`                                                                                  |
| System integration  | WidgetKit, TipKit; ActivityKit where supported                                | If the product needs them                                                                      |
| Haptics             | Platform haptics; `UIImpactFeedbackGenerator` on iOS                          | If the product needs them                                                                      |
| Logging             | `os.Logger` per subsystem / category; `OSSignposter` for hot paths            | No `print()` in shipped code                                                                   |
| Telemetry           | MetricKit where supported                                                     | Declare availability and collection/retention needs                                            |
| Testing             | Swift Testing (`@Test`, `@Suite`, `#expect`); XCTest / XCUI for end-to-end UI |                                                                                                |
| Formatting          | `swift-format` with repo `.swift-format`                                      | No SwiftLint                                                                                   |
| Build               | Xcode 26+, Swift 6 language mode, complete strict concurrency                 |                                                                                                |

---

## 3. Build & verify commands

| Variable      | Command                                                                                |
| ------------- | -------------------------------------------------------------------------------------- |
| `$FORMAT_CMD` | `make format`                                                                          |
| `$LINT_CMD`   | `make lint`                                                                            |
| `$BUILD_CMD`  | `make build`                                                                           |
| `$TEST_CMD`   | `make test`                                                                            |
| `$VERIFY_CMD` | `make test-all` (format-check → lint/build → required unit/UI tests → security checks) |
| `$CLEAN_CMD`  | `make clean` (removes `.build`, including the DerivedData of this checkout)            |

Implement these targets in the adopting project's `Makefile`; this profile does not supply one. Set schemes and destinations for all supported targets. `$VERIFY_CMD` runs all applicable §14 checks. Run required tests and verification locally. Existing required CI must also pass. Record hardware gaps; missing required local evidence blocks merge. Invoke the build tools through these targets. Builds pass `-derivedDataPath .build/DerivedData`, so the build output of each worktree stays inside the checkout and `make clean` removes it.

**Fast check:** `make light` for development: the static checks and the tests that need no network, container, or external service. Implement it in the project. It does not replace `$VERIFY_CMD`. Name here each required test that CI does not run.

**Dependency freshness check:** `swift package update --dry-run` for a Swift package. For packages that the Xcode project manages, compare each `Package.resolved` pin with the latest upstream release. Compare the pinned Xcode release and SDKs with the latest stable Xcode release. Also compare each infrastructure version in §15 with its latest stable release.

**Vulnerability check:** Match each `Package.resolved` pin against version-matched advisory databases, with a compatible scanner where one exists. Compare the pinned Xcode release, SDKs, and each infrastructure version in §15 with vendor security advisories. Record each surface without scanner coverage.

---

## 4. Performance budgets

Targets. Measure one when the request, `VISION.md`, or a §14 check names it.
Set budgets for representative supported hardware. These are starting
examples, not universal limits:

- **UI frame:** 16.7 ms at 60 Hz; 8.3 ms at 120 Hz where supported.
- **iOS example:** cold start < 1 s on iPhone 13; journey memory < 200 MB; launch IPA < 50 MB.
- **macOS:** declare cold-start, resident-memory, and bundle-size limits for the minimum supported Mac.
- **Energy:** define allowed sustained work from product needs. An active Live Activity is not a general background-execution grant.

---

## 5. Persistence shape

- **Storage primitive:** choose from the data contract. Use `UserDefaults` for small preferences, Keychain for credentials, and a justified platform store such as SwiftData or files for durable records. Do not force all products into one stored value.
- **Persisted entities:** declared by `VISION.md → Persistence and Privacy Posture`. Record purpose, retention, deletion, and ownership.
- **Schema migration:** version stored formats. Test upgrades and recovery. Decode errors must preserve recoverable user data and produce an actionable state. Reset only disposable caches or data covered by an approved reset policy.
- **Forbidden persistence:** anything declared forbidden in `VISION.md → Persistence and Privacy Posture`.

Record a storage choice in the PR. Adding a store is a technical choice
within authority; external providers, material product changes, and
irreversible production-data changes still escalate.

---

## 6. Approved dependencies

Prefer Apple frameworks. Each new dependency needs a one-line reason. The
lead can approve routine packages within project authority. New providers,
external data transfers, costs, or material lock-in need owner approval.

| Dependency                       | Version | Why it earns its place | Approver | Date |
| -------------------------------- | ------- | ---------------------- | -------- | ---- |
| _(none — Apple frameworks only)_ | —       | —                      | —        | —    |

---

## 7. Stack-specific reject-list additions

Each entry ends with how it is enforced: a compiler or type-checker setting, a named lint rule, a test, or `review only`. A mechanism named here must be enabled in the project's checks (§3, §14); `review only` is an enforcement gap that the reviewer checks by hand. A narrow inline reason names the constraint. It does not grant a deviation (§13).

- `ObservableObject`, `@StateObject`, `@ObservedObject`, `@EnvironmentObject`, `@Published` in **new** code — Observation framework only. Enforced by: review only.
- `@unchecked Sendable`, `nonisolated(unsafe)`, `@preconcurrency`, `MainActor.assumeIsolated` without an inline-justified, audited reason. Enforced by: review only. The Swift 6 compiler (§2) checks isolation but does not ban these escape hatches.
- `DispatchQueue.main.async` "to fix a warning" — fix isolation properly. Enforced by: review only.
- `print()` in shipped code; `os.Logger` lines that interpolate PII values without `.private`. Enforced by: review only. This profile uses no SwiftLint (§2), and `swift-format` has no rule for either part.
- `AnyView`, broad type erasure, reflection tricks unless there is a measured benefit. Enforced by: review only.
- Force-unwraps (`!`) and `try!` outside tests and `#Preview`. Enforced by: `swift-format` `NeverForceUnwrap` and `NeverUseForceTry`, enabled in `.swift-format`. Both rules skip test code as their documentation defines it. `#Preview` is review only.
- Using a `Date` instant for a date-only value or recurring calendar rule; implicit timezone conversion or manual UTC-offset arithmetic (see §10). Enforced by: review only.
- New SwiftPM packages without the §6 reason and an updated resolved dependency graph. Enforced by: review only.
- Hidden retries, unbounded timeouts, and uncontrolled randomness, clock, or live network access in tests. Enforced by: review only.

---

## 8. Logging & privacy

- **Logger:** `os.Logger` with per-subsystem / category loggers; `OSSignposter` for hot-path measurement.
- **PII redaction:** `os.Logger` `.private` interpolation for any value derived from identifiers or other PII. In release builds the substituted value must not leak PII.
- **Crash diagnostics:** use platform crash reports and MetricKit where supported. Document platform coverage gaps. A new external crash reporter requires owner approval for the provider and data transfer.
- Maintain `PrivacyInfo.xcprivacy` accurately. Every required-reason API call is declared.

---

## 9. Background & lifecycle

- **Ownership:** tie tasks, observers, and subscriptions to an explicit app, scene, document, or operation lifecycle. Cancel or close them when that owner ends.
- **iOS:** use supported background capabilities only for a declared product need. Respect expiration and cancellation. A Live Activity can display updates; it does not itself authorize continuous app execution.
- **macOS:** define behaviour when windows close, the app quits, or the system sleeps. Helpers, login items, and persistent background work need an explicit product purpose and minimum permissions.
- **Forbidden:** orphan tasks, silent long-running work without a product need, and work that retains data forbidden by `VISION.md`.

---

## 10. Time & timezones

- **Instant:** Foundation `Date` represents an absolute point in time. Use explicit UTC ISO-8601 or epoch encoding for instant wire/storage values.
- **Calendar value:** validated `DateComponents` or dedicated date-only/local-time value types preserve the intended fields. Use explicit `Calendar` and `TimeZone` when resolving them to an instant. A birthday or recurring local schedule is not a fixed `Date`.
- **Duration:** Swift `Duration` for elapsed time, or explicitly named units where platform APIs use `TimeInterval`. Use a monotonic `Clock` for timeouts and elapsed-time tests.
- **Conversion:** use Foundation calendar/zone APIs, including declared handling for repeated and missing local times. Set the target zone for display. Never hand-roll timezone offset arithmetic.
- **Tests:** inject current time and clocks. Cover DST, zone changes, and calendar boundaries where relevant without host-locale assumptions.

---

## 11. Design guidelines & UX thresholds

- **Design authority:** Apple Human Interface Guidelines for each supported platform. Use system components and platform interaction patterns.
- **Thresholds:** design to product-specific limits from a current platform source or measured evidence. Do not invent universal picker-option or alert-button counts.
- **iOS input:** touch, VoiceOver, Dynamic Type, and Reduced Motion.
- **macOS input:** keyboard, pointer, focus, menus, window resizing, VoiceOver, and Reduced Motion.
- **Verification:** Run an accessibility audit when the request, `VISION.md`, or a §14 check names it. Use a manual device check only for a gap that automation cannot cover; required owner tests block merge.

---

## 12. Best practices source

Consult current, version-relevant [Apple developer documentation](https://developer.apple.com/documentation/) and [Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/) for uncertain APIs, platform rules,
and material design decisions. Use the documentation tools available in the
current host. Cite the relevant section in the decision or review. Do not
require every role to repeat the same lookup or assume host-specific tools.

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

- **Fast check:** `make light`.
- **Full check:** `make test-all`, or the required CI run: `<CI job name, or none>`.
- **Security:** Gitleaks, a vulnerability review of `Package.resolved` when present, and entitlement and privacy-manifest checks in `make test-all`.
- **App:** Swift Testing for the promised behaviour. XCUI flows, when the request or `VISION.md` names a journey. Migration and recovery tests when stored data changes.
- **Release:** after release, the deployed version and the §15 health or smoke check.

### Example check configuration

These tools are examples. On adoption, select the checks that apply and wire
them into §3. Do not lower an adopted check to make a change pass.

| Check                 | Tool                                                                                  | Threshold / acceptance condition                                                         |
| --------------------- | ------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| Formatting            | [swift-format lint --strict](https://github.com/swiftlang/swift-format#linting)       | No format diagnostics                                                                    |
| Types and concurrency | Swift compiler through Xcode build targets                                            | No errors or new warnings with §1 strict settings                                        |
| Lint                  | swift-format rules in the project configuration                                       | No violations of selected style rules                                                    |
| Dead code             | [Periphery](https://github.com/peripheryapp/periphery) if selected                    | No unexplained unused-code findings across supported configurations                      |
| Dependency directions | Swift module visibility, target graph and import review                               | No forbidden target/import edges; internal rules need explicit review or a project check |
| Secrets               | Gitleaks over declared source/history scope                                           | No confirmed exposed secrets                                                             |
| Vulnerabilities       | Package.resolved inventory, upstream advisories and a compatible scanner if available | All packages assessed; no findings that violate declared security acceptance             |
| Tests                 | Swift Testing and required XCTest/XCUI plans                                          | Required cases pass on declared macOS/simulator/device targets                           |

Periphery can miss dynamic or Objective-C references and synthesized usage.
Validate findings against entry points and supported build configurations.
Lizard is not the Swift compiler; record unsupported syntax. Compiler and
formatter success do not prove security or enforce all architecture rules.
For unsupported checks, retain a scoped independent review of imports,
permissions and trust boundaries plus targeted tests. Record scanner and
device gaps without presenting manual evidence as an automated pass.

Pin scanner versions and configuration with the project tools. Scanners must
redact findings. Do not send source or dependency data to a new
external provider without the required authorization. An unavailable scanner
is a recorded gap, not a successful check. Use property, mutation, or
coverage analysis only when the request or a hard line needs it.

---

## 15. Release, recovery, and maintenance

Mark an item below `not applicable` with a short reason tied to the project
purpose.

- **Release:** declare per-target archive/signing and distribution jobs, channels, version identifiers, entitlements, and any store review dependency. Keep credentials outside the repository.
- **Observe:** verify the delivered build on the declared target, a critical launch/journey, and available crash diagnostics. Define the observation window; upload success does not prove store availability.
- **Recover:** declare available rollback or expedited forward-fix paths for each channel. Test store migrations and recovery from a backup; App Store distribution may not permit immediate rollback.
- **Data:** record each stored field's purpose, retention/removal, privacy declarations, and migration limits. Preserve recoverable records on decode failure.
- **Dependencies:** follow `DOCTRINE.md` → Dependencies. Adopt a new stable Xcode release after its build, test, and signing trial passes. A change to a minimum runtime version follows §1. Record each infrastructure component, for example a database, cache, message broker, object storage, or container base image, with its version in each environment. Keep test and production on the same major version.

The responsible lead verifies the integrated release within the adopted
project authority. Main remains production-ready. Added cost, a new provider
or external data transfer, material lock-in or product change, and irreversible
production-data changes require owner approval unless already authorized by
an applicable policy. Required owner tests block merge. Stop after the agreed
task and release checks; report follow-up needs without taking new backlog
work. Apply the same evidence requirements to maintenance updates.
