# Technical Debt

Read when the user instructs you to discover, qualify, prioritize, or pay down technical debt, or when a closing step escalated one. The instruction is the authorization; its scope is what the user named. Commit repairs separately from feature work.

## What counts

Technical debt is a property of the system that imposes meaningful, avoidable technical cost on users, maintainers, builds, tests, runtimes, releases, or operators, where a realistically better state exists. It covers implementation, architecture, technical workflows, tests and fixtures, build and release machinery, resource use, reliability, diagnostics, and technical assets: a pile of redundant tests with no retirement mechanism is debt. The goal is not to maximize findings, beautify code, or insist on ideal architecture.

Classify by mechanism, not file type. A missing durable record of a technical finding is a knowledge failure (`references/knowledge-system.md`); a test suite that only grows is technical debt. One incident can show both.

For each candidate establish:

1. **Cost.** The actual or credible burden: latency, CPU, memory, I/O, build time, artifact size, manual effort, change radius, diagnosis effort, outage or recovery risk, test cost, release risk.
2. **Mechanism.** The current property that repeatedly creates it. A smell is not a mechanism.
3. **Avoidability.** The part that is accidental rather than inherent to the workload, an integration contract, or a physical constraint.
4. **Reachable improvement.** The realistically better state, and inside which system the change lives.
5. **Economics.** Cost times recurrence times scope times remaining lifetime times risk, against repair effort and regression risk. A small per-instance cost can be material through frequency, scale, or lifetime. A real debt can stay low priority when repair is uneconomic; keep material deferred debt with the reason and a condition to re-evaluate.

Alone, none of these qualifies: a large file, many tests, a manual step, an unusual dependency, a complex algorithm, a missing abstraction.

## Find what is losing control

Before any lens, ask what is accumulating, diverging, becoming harder to change, or losing an owner with no mechanism to converge it. These patterns prompt discovery and are not a closed list.

- **Unbounded growth:** tests, fixtures, flags, adapters, compatibility branches, migrations, configuration, jobs, dependencies, or caches with no retirement condition.
- **Disproportionate growth:** a small capability costs many cross-cutting edits, checks, or layers.
- **Duplicated authority:** competing schemas, defaults, state, invariants, or verification oracles that need synchronizing.
- **Divergence:** mirrored state drifts; invalidation is unclear; routine work needs repeated reconciliation.
- **Exception accumulation:** new cases handled by additive overrides instead of a governing model.
- **Missing lifecycle:** temporary compatibility, staging, flags, or proof assets with no exit condition.
- **Orphaned by removal:** what existed only to serve a replaced mechanism stays behind. After any removal, search the family of names it had, not only the deleted name.
- **Unclear ownership:** nobody can decide replacement, retirement, or deletion, or say what evidence would support it.
- **Deletion fear:** nobody dares remove an asset, or relax a restrictive setting whose reason is unrecorded.
- **Context growth:** routine changes require navigating unrelated modules, fixtures, or tools.
- **Layer-on-layer repair:** each fix adds a wrapper, adapter, assertion, or fallback and the total burden does not fall.

## Trace the governing cause

`symptom -> cost -> mechanism -> governing cause -> reachable better state`

Press "so what?" until the cost is concrete: "the test module has 1,400 lines" is a trigger; "every local change loads unrelated fixtures and obscures who owns a failure" is a burden. Ask what creates the next instance once this one is fixed, and prefer the cause that explains several instances; do not invent a common cause without evidence.

Before choosing a repair, discover the governed scope: every duplicated definition, consumer, proof layer, affected platform, or lifecycle stage. Evidence scope is not repair scope, and differences that protect a real independent contract stay. Examples: many large dispatch functions point at feature responsibilities spread over central switchboards, not at long functions; one redundant test points at every proof of that behavior across unit, contract, integration, end-to-end, and manual layers.

## Lenses

Sample relevant areas across the authorized scope; do not fill a checklist.

- **Runtime and distribution.** Avoidable allocation, copying, polling, repeated derivation, synchronization; production at a higher rate than consumption needs; startup and idle cost; oversized artifacts and dependencies. Compare on equivalent work.
- **Build and feedback.** Over-broad invalidation, rebuild, and retest scope; bootstrap cost; feedback latency of the full gate and of focused runs. Wall time far above CPU time means avoidable serialization or fixed waits. Restrictive settings (single worker, fixed delays, global timeouts) need a recorded reason.
- **Tests and proof.** Tests and fixtures are maintained assets, not history. Give each important invariant its cheapest sufficient primary proof; keep further proofs only for a genuinely different boundary, environment, or failure mode. When a new proof supersedes old ones, retain, migrate, or retire each. A proof whose result depends on load, order, or timing is defective: retry or skip is not a repair. Preserve integration tests when lower-level tests cannot establish the real contract.
- **Architecture and change radius.** Shotgun edits, central switchboards, leaky boundaries, repeated adapters, cyclic ownership. For one conceptual change, separate propagation the contracts require from propagation caused by duplicated authority. Prefer a smaller governing boundary over a speculative framework.
- **Locality.** How much unrelated code, configuration, or fixture context a representative local change must load; hidden invariants and implicit side effects. Size triggers for hand-maintained files: under 300 none; 300-500 observe; over 500 check cohesion; over 800 default split candidate; over 1,000 review first. A cohesive long file can be cheaper than fragmented indirection.
- **Observability and recovery.** Generic errors, missing causal traces, weak isolation, retries, timeouts, idempotency, cleanup, crash recovery, rollback.
- **Lifecycle and enforcement.** For each costly invariant, what fails automatically when it is violated? "This still has a consumer" fails silently, and a gate that asserts an asset exists blocks its deletion: prefer a check that fails when nothing references the asset, and where a gate must name an asset, record what retires the asset and then the gate. Do not mechanize preferences. Ask whether coordination grows faster than linearly at 3x features, proofs, platforms, or workloads.

## Not debt

- Size, duplication, manual work, or many proof layers without a demonstrated avoidable burden.
- Required integration testing, large data, expensive computation, network latency, security constraints: only the part the work explains is inherent; waiting, serialization, and fixed delays stay avoidable.
- Deliberate duplication across independent consumers or contracts; platform-specific code kept inside its platform boundary.
- Rare manual work that is safer by hand; include automation upkeep and failure risk in the economics.
- Temporary code with a bounded retirement rule and current proof value.
- A missing abstraction with no evidence of repeated structure, weak semantics, current cost, or credible change pressure.
- An untested hypothesis, an unbuilt feature, an inherently hard experiment.
- A burden whose lever is outside the system: report it to its owner, naming the owner, where the mechanism lives, the burden, and the in-system repair you rejected. What the system itself ships (scripts, gates, documented rules) stays in scope.

Code nobody consumes costs even without a visible fault, because it is navigated, compiled, and defended. Delete it.

## Procedure

1. Read the relevant contracts, architecture, requirements, recorded debt, workloads, and feedback baselines.
2. Run the open-world pass, trace representative current costs and future changes with evidence, and discover the full governed scope of each strong candidate.
3. Apply the lenses, then repeat the open-world pass for what the lists missed.
4. Reject trivial or speculative candidates; group symptoms by cause; skip what is already recorded unless new evidence changes its priority or cause.
5. Decide each finding in this order: delete it if nothing consumes it, or fix it now if cheap and low-risk; report it to its owner if the lever is outside the system; otherwise record it. A review that cannot name an owner has found a false positive or an in-system repair it has not looked for.
6. Prioritize by expected burden, confidence, feasible repair, and risk. State what you did not search and the command that would search it.

## Recording

Write a record only when a later reader would act differently with it: the fix is not cheap and the cost is named. A debt is one entry in the status document (class Status, `references/knowledge-system.md`), with:

- **Mechanism and cost**, each part marked measured, inferred, or unknown.
- **Governing state and repair direction:** what must remain true, and where to look.
- **Exit criteria, priority, and the condition to re-evaluate.**

One debt covers many symptoms. Measurements and experiments behind it are records linked from the entry. A report is not a record. An entry whose lever turns out to lie outside the system is reported to its owner with a proposal to remove it.

## Pay down and close

When the user instructs a repair, rediscover the governed scope first, then repair the governing property, not the first visible smell. Close the debt only when:

1. The invariant holds across the whole governed scope, rediscovered now.
2. The original cost is re-measured where practical, and the burden was reduced, not moved to another dimension.
3. Obsolete flags, tests, fixtures, adapters, migration code, and temporary paths are retired; necessary distinct proofs stay, and remaining duplication has a reason.
4. For each remaining copy of a shared fact, the authoritative source, the maintainer, and the derivation or synchronization mechanism are known; a reason to keep copies does not control drift.
5. The status entry is deleted, with actual cost, benefit, and risk compared against the estimate for future decisions. An overrun alone does not block closure.
