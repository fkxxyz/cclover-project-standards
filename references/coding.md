# Coding

Read before designing, writing, or changing code. Code is the last step of a change, not the first. Each rule here is a way a project quietly becomes unmaintainable, at a cost that falls on users and later sessions rather than on you.

## Design before code

No implementation starts until the design is written into the project's documents. Every change follows this order.

**1. Find the essence.** What is the task for: the need behind its wording, who has that need, what outcome they want. Is the requested change the right way to meet it, or a symptom-level request whose real answer is elsewhere? What would make the task smaller or unnecessary? If the requested change is not the right way to meet the need, propose the better way before implementing (SKILL.md, "An instruction names an outcome"). Ask about the need itself only when evidence cannot settle it; that is the user's decision, not yours to invent.

**2. Reassess as an architect.** Act as a professional architect designing this area today, from the need and from long-term maintainability, not as a maintainer adding to what exists. Presume nothing in the area is reasonable: not the architecture or its recorded decisions, not the design, layout, file names, or identifiers, not the wording of documents. Read the existing system to learn what is true, not what is right. What is unreasonable, bloated, or unnecessary (compatibility code, abstraction, design, document text) is deleted or replaced boldly. Keep compatibility only for a named consumer that exists and cannot be changed in the same change. The area is whatever the task's essence reaches, not the lines you expect to edit.

Judge from two views:

- **Maintainers, including later agents:** easy to understand, readable, clear structure, a local change stays local, each constraint enforced where it lives.
- **Users, whoever calls, runs, or operates the thing:** fewer steps, clear defaults, clear errors and status, predictable behavior.

**3. Design.** To the depth the change needs, decide:

- responsibilities and boundaries: who owns each fact, the source of truth, the dependencies;
- interfaces, types, and the state model, so that illegal states cannot be represented;
- error and recovery behavior;
- file and directory structure, and names;
- build, deployment, and startup, where affected.

Choose among alternatives, not the first that works; note those you weighed and why they lost. List what is deleted or replaced. If live data or consumers exist, say how they migrate. Say how each invariant will be proved, by the cheapest sufficient proof (`references/verification.md`).

**4. Write it in the documents first.** Edit the authority documents (architecture, design, requirements, structure map) to state the target design: replace text that no longer holds, delete what is gone. Rationale and rejected alternatives go to a record (`references/knowledge-system.md`). If no document owns the area, create one. The documents describe the target and become current when the code lands; commit them together. Until this step is done, only documents change.

**5. Validate technically when the design rests on an unknown.** Read code, consult documentation, research, or build a throwaway proof of concept kept out of the project tree or discarded afterward. The result changes the design documents; a finding worth keeping becomes a record. A proof of concept is evidence, not a first draft of the implementation.

**6. Implement to the design.** The code realizes the documents. If implementation shows the design is wrong, stop, correct the design documents, then continue.

**Depth.** Steps 1 and 2 are never skipped. Step 4 is required whenever the change alters a boundary, interface, name, structure, behavior a user sees, or how the system runs, or any fact that should be documented. A change that alters none of these needs steps 1 and 2 answered in a few lines and no document edit.

## Design rules

The design and the code satisfy these.

### Bound what you add

Name what bounds or ends every addition, where the addition is defined:

- Flags, compatibility branches, migrations, adapters, staging code, temporary paths: an observable exit condition.
- Configuration, jobs, dependencies, caches, fixtures: a way for them to leave. Tests follow `references/verification.md`.
- Growth stays proportional. When a small capability needs many cross-cutting edits, or a new backend needs branches in unrelated modules, responsibilities or platform differences have leaked past their boundary: repair the boundary instead of adding the edits.

### One authority per fact

A schema, default, configuration value, state, invariant, or verification oracle has one definition; everything else derives from it. Where a second copy must exist, name the authoritative source and the mechanism that keeps the copy in sync. Mirrored or cached state states how it is invalidated.

### Extend the model, not the exception

A new case revises the governing model or rule; it does not join an override or branch list. A third case of one shape replaces the shape. Behavior lives with the feature that owns it, not in a central switchboard of branches. Platform-specific code stays inside its platform boundary. Prefer a smaller governing boundary to a speculative framework, and introduce an abstraction only for repeated structure, weak semantics, a current cost, or credible change pressure.

### Replace, do not add beside

When you replace a mechanism, delete the old one in the same change (the finishing checks in `references/reporting.md` find what you missed). A fix that adds a wrapper, adapter, fallback, assertion, or flag without lowering the total burden is layered on the symptom: repair the cause. A check that an asset exists blocks its own deletion; prefer one that fails when nothing references the asset, and where a gate must name an asset, record what retires the asset and then the gate. Do not mechanize a preference.

### Keep change local

A representative local change should load little unrelated code, configuration, or fixture. Make invariants and side effects visible at the boundary, not buried in magic configuration or generated behavior. For hand-maintained files: under 300 lines needs no check; 300 to 500 observe; over 500 check cohesion; over 800 split unless cohesion clearly justifies size; over 1,000 review first. A cohesive long file can be cheaper than fragmented indirection.

### Cost of running

- Produce and compute no more often than consumption needs; compare producer and consumer rates against required freshness. Prefer events to polling, and derive once rather than repeatedly.
- Avoid per-request allocation, copying, and synchronization on hot paths; leave idle work at zero.
- Add no runtime, dependency, or download the job does not need.
- Measure before claiming a speedup, on equivalent work and the same completion boundary.
- Await a condition rather than sleeping a fixed time. A restrictive setting (single worker, serial order, fixed delay, global timeout) carries a recorded reason.

### Fail legibly and recover

Errors name their cause. Faults that would be hard to localize leave a causal trace. Anything touching external state considers timeout, retry with backoff, idempotency, cancellation, cleanup, crash recovery, and rollback. Implementation must not impose unnecessary user steps, confusing defaults, or missing cancellation and status feedback.

## Restraint

Inside the area the design covers, nothing is presumed reasonable (above). Outside it, size, duplication, a manual step, an unusual dependency, a complex algorithm, or a missing abstraction is not a defect by itself: fix it only when the repair is cheap, low-risk, and inside your change; otherwise leave it and, if it matters, put it to the user (see Decide). This covers what is unrelated to a defect in hand: a design flaw that produced a defect is not a burden to leave, and goes to Decide. These stay as they are:

- Cost the work itself explains: integration testing, large data, expensive computation, network latency, security constraints. Only waiting, serialization, and fixed delays are avoidable.
- Deliberate duplication across independent consumers or contracts.
- Rare manual work that is safer by hand.
- Temporary code with a bounded exit and current proof value.

Code nobody consumes is delete-on-sight: it is navigated, compiled, and defended. A burden whose cause lies outside the project is reported to its owner, who is named, with the mechanism and the in-project repair you rejected.

## Repairing an existing problem

Run when the user instructs a repair or a hunt for problems, or a report escalated one. The instruction is the authorization; commit repairs apart from feature work. The design-before-code order applies.

**Find.** Search for violations of the rules above, plus: an asset nobody can decide to retire, one nobody dares delete because its reason is unrecorded, and coordination that grows faster than linearly at 3x features, platforms, or workloads.

**Qualify.** Keep a candidate only if you can state: the cost (latency, CPU, memory, build time, manual effort, change radius, diagnosis effort, outage risk, release risk); the mechanism that repeatedly creates it, not a smell; what part is avoidable; the better state reachable inside this system; and whether lifetime savings justify the repair. Cost times recurrence times scope times remaining lifetime times risk, against effort and regression risk. A small per-instance cost can be material at scale. Press "so what?" until the cost is concrete: "the test module has 1,400 lines" is a trigger; "each local change loads unrelated fixtures and hides who owns a failure" is a burden.

**Trace.** `symptom -> cost -> mechanism -> governing cause -> better state`. Ask what creates the next instance once this one is fixed; prefer the cause explaining several instances, and do not invent a common one. Many large dispatch functions point at responsibilities spread across switchboards, not at long functions; one redundant test points at every proof of that behavior across layers.

**Scope.** Before choosing the repair, find the whole governed scope: every duplicated definition, consumer, proof layer, platform, and lifecycle stage. Evidence scope is not repair scope; differences that protect a real independent contract stay.

**Decide.** In order: delete it if nothing consumes it, or fix it now if cheap and low-risk; report it to its owner if the lever is outside the system; otherwise put it to the user with the cost of repairing it, the cost of leaving it, and your recommendation, and let them choose to repair, schedule, or decline it. Repairing is on their instruction; leaving it is their decision, not yours.

**Record** only what the user has decided to defer or decline, stating the decision, the event that brings it back, and the cost until then; a flaw not yet decided is a proposal awaiting their reply, kept with status `candidate` so it is not lost. Record it only when a later reader would act differently: one entry in the status document, covering many symptoms, with the mechanism and cost (each part marked measured, inferred, or unknown), the governing state and repair direction, exit criteria, priority, and the condition to re-evaluate. Measurements and experiments are records linked from the entry.

**Close** only when: the invariant holds across the governed scope, rediscovered now; the original cost is re-measured where practical and was reduced, not moved to another dimension; flags, tests, fixtures, adapters, migration code, and temporary paths it needed are retired; each remaining copy of a shared fact has a known authority, maintainer, and sync mechanism; and the status entry is deleted. An overrun against the estimate does not block closure; note actual cost against estimate for later decisions.
