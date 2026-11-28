# Coding

Read before writing or changing code. Each rule is a way a project quietly becomes unmaintainable, at a cost that falls on the user and on later sessions rather than on you. They constrain the change you are about to make; none of them is a reason to widen it.

## Bound what you add

Name what bounds or ends every addition, where the addition is defined:

- Flags, compatibility branches, migrations, adapters, staging code, temporary paths: an observable exit condition.
- Configuration, jobs, dependencies, caches, fixtures: a way for them to leave. Tests follow `references/verification.md`.
- Growth stays proportional. When a small capability needs many cross-cutting edits, or a new backend needs branches in unrelated modules, responsibilities or platform differences have leaked past their boundary: repair the boundary instead of adding the edits.

## One authority per fact

A schema, default, configuration value, state, invariant, or verification oracle has one definition; everything else derives from it. Where a second copy must exist, name the authoritative source and the mechanism that keeps the copy in sync. Mirrored or cached state states how it is invalidated.

## Extend the model, not the exception

A new case revises the governing model or rule; it does not join an override or branch list. A third case of one shape replaces the shape. Behavior lives with the feature that owns it, not in a central switchboard of branches. Platform-specific code stays inside its platform boundary. Prefer a smaller governing boundary to a speculative framework, and introduce an abstraction only for repeated structure, weak semantics, a current cost, or credible change pressure.

## Replace, do not add beside

When you replace a mechanism, delete the old one in the same change (the finishing checks in `references/reporting.md` find what you missed). A fix that adds a wrapper, adapter, fallback, assertion, or flag without lowering the total burden is layered on the symptom: repair the cause. A check that an asset exists blocks its own deletion; prefer one that fails when nothing references the asset, and where a gate must name an asset, record what retires the asset and then the gate. Do not mechanize a preference.

## Keep change local

A representative local change should load little unrelated code, configuration, or fixture. Make invariants and side effects visible at the boundary, not buried in magic configuration or generated behavior. For hand-maintained files: under 300 lines needs no check; 300 to 500 observe; over 500 check cohesion; over 800 split unless cohesion clearly justifies size; over 1,000 review first. A cohesive long file can be cheaper than fragmented indirection.

## Cost of running

- Produce and compute no more often than consumption needs; compare producer and consumer rates against required freshness. Prefer events to polling, and derive once rather than repeatedly.
- Avoid per-request allocation, copying, and synchronization on hot paths; leave idle work at zero.
- Add no runtime, dependency, or download the job does not need.
- Measure before claiming a speedup, on equivalent work and the same completion boundary.
- Await a condition rather than sleeping a fixed time. A restrictive setting (single worker, serial order, fixed delay, global timeout) carries a recorded reason.

## Fail legibly and recover

Errors name their cause. Faults that would be hard to localize leave a causal trace. Anything touching external state considers timeout, retry with backoff, idempotency, cancellation, cleanup, crash recovery, and rollback. Implementation must not impose unnecessary user steps, confusing defaults, or missing cancellation and status feedback.

## Restraint

Size, duplication, a manual step, an unusual dependency, a complex algorithm, or a missing abstraction is not a defect by itself. Fix it only when the repair is cheap, low-risk, and inside your change; otherwise leave it and, if it matters, escalate it (below). These stay as they are:

- Cost the work itself explains: integration testing, large data, expensive computation, network latency, security constraints. Only waiting, serialization, and fixed delays are avoidable.
- Deliberate duplication across independent consumers or contracts.
- Rare manual work that is safer by hand.
- Temporary code with a bounded exit and current proof value.

Code nobody consumes is delete-on-sight: it is navigated, compiled, and defended. A burden whose cause lies outside the project is reported to its owner, who is named, with the mechanism and the in-project repair you rejected.

## Repairing an existing problem

Run when the user instructs a repair or a hunt for problems, or a report escalated one. The instruction is the authorization; commit repairs apart from feature work.

**Find.** Search for violations of the rules above, plus: an asset nobody can decide to retire, one nobody dares delete because its reason is unrecorded, and coordination that grows faster than linearly at 3x features, platforms, or workloads.

**Qualify.** Keep a candidate only if you can state: the cost (latency, CPU, memory, build time, manual effort, change radius, diagnosis effort, outage risk, release risk); the mechanism that repeatedly creates it, not a smell; what part is avoidable; the better state reachable inside this system; and whether lifetime savings justify the repair. Cost times recurrence times scope times remaining lifetime times risk, against effort and regression risk. A small per-instance cost can be material at scale. Press "so what?" until the cost is concrete: "the test module has 1,400 lines" is a trigger; "each local change loads unrelated fixtures and hides who owns a failure" is a burden.

**Trace.** `symptom -> cost -> mechanism -> governing cause -> better state`. Ask what creates the next instance once this one is fixed; prefer the cause explaining several instances, and do not invent a common one. Many large dispatch functions point at responsibilities spread across switchboards, not at long functions; one redundant test points at every proof of that behavior across layers.

**Scope.** Before choosing the repair, find the whole governed scope: every duplicated definition, consumer, proof layer, platform, and lifecycle stage. Evidence scope is not repair scope; differences that protect a real independent contract stay.

**Decide.** In order: delete it if nothing consumes it, or fix it now if cheap and low-risk; report it to its owner if the lever is outside the system; otherwise repair it on the user's instruction, or record it. Real debt can stay low priority when repair is uneconomic.

**Record** a deferred debt only when a later reader would act differently: one entry in the status document, covering many symptoms, with the mechanism and cost (each part marked measured, inferred, or unknown), the governing state and repair direction, exit criteria, priority, and the condition to re-evaluate. Measurements and experiments are records linked from the entry.

**Close** only when: the invariant holds across the governed scope, rediscovered now; the original cost is re-measured where practical and was reduced, not moved to another dimension; flags, tests, fixtures, adapters, migration code, and temporary paths it needed are retired; each remaining copy of a shared fact has a known authority, maintainer, and sync mechanism; and the status entry is deleted. An overrun against the estimate does not block closure; note actual cost against estimate for later decisions.
