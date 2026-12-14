# Refactoring

Read when the user instructs a repair, a refactor, or a hunt for problems, when a report escalated one, or when a task stopped because its area is out of control and the user chose to repair it first. The instruction is the authorization; commit repairs apart from feature work. The design-before-code order of `references/coding.md` applies.

## Diagnosing

**Find.** Search for violations of the rules in `references/coding.md`, plus: an asset nobody can decide to retire, one nobody dares delete because its reason is unrecorded, coordination that grows faster than linearly at 3x features, platforms, or workloads, and an area where locating a small change takes wide exploration.

**Qualify.** Keep a candidate only if you can state: the cost (latency, CPU, memory, build time, manual effort, change radius, diagnosis effort, outage risk, release risk); the mechanism that repeatedly creates it, not a smell; what part is avoidable; the better state reachable inside this system; and whether lifetime savings justify the repair. Cost times recurrence times scope times remaining lifetime times risk, against effort and regression risk. A small per-instance cost can be material at scale. Press "so what?" until the cost is concrete: "the test module has 1,400 lines" is a trigger; "each local change loads unrelated fixtures and hides who owns a failure" is a burden.

**Trace.** `symptom -> cost -> mechanism -> governing cause -> better state`. Ask what creates the next instance once this one is fixed; prefer the cause explaining several instances, and do not invent a common one. Many large dispatch functions point at responsibilities spread across switchboards, not at long functions; one redundant test points at every proof of that behavior across layers.

**Scope.** Before choosing the repair, find the whole governed scope: every duplicated definition, consumer, proof layer, platform, and lifecycle stage. Evidence scope is not repair scope; differences that protect a real independent contract stay.

## Deciding

**Decide.** In order: delete it if nothing consumes it, or fix it now if cheap and low-risk; report it to its owner if the lever is outside the system; otherwise put it to the user with the cost of repairing it, the cost of leaving it, and your recommendation, and let them choose to repair, schedule, or decline it. Repairing is on their instruction; leaving it is their decision, not yours.

**Record** only what the user has decided to defer or decline, stating the decision, the event that brings it back, and the cost until then; a flaw not yet decided is a proposal awaiting their reply, kept with status `candidate` so it is not lost. Record it only when a later reader would act differently: one entry in the status document, covering many symptoms, with the mechanism and cost (each part marked measured, inferred, or unknown), the governing state and repair direction, exit criteria, priority, and the condition to re-evaluate. Measurements and experiments are records linked from the entry.

## Regaining control

When the project is losing control (SKILL.md, "The largest risk"), repair in this order.

1. **Repair the knowledge first.** Fix the briefing and what it is built from, the documents, and the project's prompts: route what is missing, correct or delete what is false, cut what is bloated or restates the code, and give each rule its reason or put it to the user (`references/knowledge-system.md`, "Tidy"). It is cheap, the agent's own control depends on it, and much exploration is missing routes, not bad structure.
2. **Let later tasks measure it.** The knowledge-system line each report states (`references/reporting.md`) shows whether the knowledge was the problem. What stays costly once the map is right is structure: a change that must touch many places however well it is documented.
3. **Restructure one slice.** State the target direction in a sentence or two in the design documents, without the steps to reach it. Restructure one small slice, the one the current task touches when there is one. The slice is done only when the project could stop there for good: its old code deleted, its documents current, nothing half-migrated for a later reader to tell apart. Do not plan further slices: a plan written before the first slice teaches anything goes stale. The next slice is chosen after this one, from what it taught and what later tasks cost, on the user's instruction.

## Closing

**Close** only when: the invariant holds across the governed scope, rediscovered now; the original cost is re-measured where practical and was reduced, not moved to another dimension; flags, tests, fixtures, adapters, migration code, and temporary paths it needed are retired; each remaining copy of a shared fact has a known source, maintainer, and sync mechanism; and the status entry is deleted. An overrun against the estimate does not block closure; note actual cost against estimate for later decisions.
