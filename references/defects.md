# Defects

Read when behavior differs from what is expected: a bug report, a failing test, an error you meet while working. Read before investigating or fixing.

A fix that makes the symptom or the test go away is where most defect work wrongly stops. It suppresses one manifestation and leaves the weak constraint, hidden assumption, or split source that allowed it, so the next defect is a patch away. Treat each defect as evidence about the system, not only about one line. An error whose message already gives the fix needs only the fix and the Route question in section 4.

Label every material claim as **fact** (observed, with its scope), **inference** (follows from facts), **hypothesis** (needs evidence), or **unknown**. Never promote a report, a test, current behavior, or a plausible story to truth. A test failure proves disagreement with the test, not that the implementation is wrong.

## 1. Define

Before searching broadly or guessing, state the problem so it can be falsified:

> Under condition C, S does A, but E is expected, with impact I.

Keep the observation, the proposed cause, the frequency, and the impact apart. Name where E comes from (a requirement, contract, document, the user). Bound which inputs, environments, versions, and symptoms belong to this problem, and do not merge similar symptoms before evidence says they share a cause. If E is itself unsettled, that is the user's decision: report it, do not invent it, and continue only with work that does not depend on it. Return here whenever later evidence changes A, E, I, or the boundary.

## 2. Localize

Narrow along three dimensions:

- **Time:** when the discrepancy becomes true: trigger, event order, threshold, last good and first bad version. Bisect history or minimize the input. The first bad version is when the fault became visible, which may not be when it was introduced: where the change that exposed it is itself correct, ask what else depended on the old behavior, and since which commit. Two errors that cancelled each other are one fault, introduced at the first of them.
- **Space:** the earliest boundary (component, call, data flow, persistence) where reality departs from expectation. Compare inputs and outputs at boundaries to halve the remaining range; do not read every implementation. A suspicious line is not automatically the first wrong boundary.
- **Cause:** compare minimally different working and failing cases, then change one candidate factor at a time.

First try to turn the discrepancy into an executable target: a failing test, script, or command. An exact reproduction narrows more than reading does. Choose each next action by how much its outcomes would change what you do next, at acceptable cost; there is no fixed order of tools. Before acting, be able to say which unknown it targets and how different results would update your picture. "Add logs and see" is not an action: instrument a specific unknown. A missing link that a cheap probe would settle is probed before it is reported, because "this needs instrumentation" hands the user the most valuable unknown to resolve: a wrapper that prints a value at a boundary, or a patch applied at run time without touching a source file, is investigating, even when the task forbids fixing. Stop short only when the probe is costly, risky, or reaches external state, and say which. Preserve evidence and external state, and remove temporary instrumentation before finishing.

One tool round holds only actions that need no decision in between. When a result can change whether or how the next action should run, stop, read it, restate the current picture in a line, and only then continue. Never hide investigating, changing, and verifying in one compound command.

## 3. Explain

Build the mechanism, not a location:

`precondition -> input or event -> state transition -> first wrong state -> propagation -> symptom`

Mark each link fact, inference, or hypothesis. Check that it explains the failing cases, the working cases, and every counterexample; narrow the claim if it covers only part. Derive a prediction that could disprove it and test that, and look for a materially different explanation instead of accepting the first coherent story. If the mechanism cannot be established, report the scoped result and the unresolved links.

## 4. Trace upstream

Before fixing, use the defect as a counterexample. The located fault explains how this instance happened; it does not show that the system's constraints, boundaries, or intent were sufficient. Read only what could express, constrain, own, detect, contain, or explain this mechanism; read-only, no new reproduction, no general review. Ask at each layer, moving up from the code:

- **Implementation:** does the code realize the constraint faithfully, or duplicate it, hide a coupling, or defend locally?
- **Contract:** do the boundary's types, schemas, and interface semantics carry the constraint, or must callers reconstruct it from implementation knowledge?
- **Ownership:** which component guarantees this invariant, and is it one place or enforced by several in coordination?
- **Model:** can the representation hold illegal, contradictory, or implicit states?
- **Architecture:** are sources of truth, consistency, and communication placed so that errors stay local and ordinary changes stay understandable?
- **Requirement:** is the acceptance intent stated clearly, completely, and currently, or must it be reconstructed from scattered or stale statements?
- **Route:** could a session starting from the briefing have avoided this, or did a fact it needed live where no route led?

Judge cost and effort out of the question; ask only whether a concrete improvement in clarity, constraint, boundary, representation, or single source would have prevented, limited, detected, contained, or eased recovery from this fault. Finding one at a layer does not rule out others there, and a lower layer is not clear until the layers above it have been checked. Before stopping, set aside your first conclusion and search the higher layers again for a smaller, still relevant improvement. Grammar, style, and elegance with no tie to this fault are not findings, and neither is a criticism that holds only after you invent a requirement or design.

Rank where the constraint should live by strength: **contract code** (type, schema, enforced invariant) over **a fast, deterministic, in-process test** (side-effect-free, well under the test-group limit) over **one comment or documentation item**. Settle for the weaker form only when the stronger cannot express the constraint. A defensive guard is not contract code.

Support each finding with anchors: path, lines, symbol or section, and the smallest excerpt that survives line drift. A claim that an expression is missing names the file where it belongs and the scope you searched, not global absence.

## 5. Fix

Fix the highest-layer improvement your change is authorized to make, which is the one inside the code and documents it affects, not the first line that turns the test green. Follow `references/coding.md`: replace the faulty mechanism instead of wrapping it, and put the constraint in the strongest form from section 4. A finding beyond your authorization is not made unasked; it goes to the user in the same report with the mechanism, the cost of repairing it, the cost of leaving it, your recommendation, and the instruction that authorizes it (`references/reporting.md`). Size is a reason to plan the repair, not to leave it.

Verify the fix with the proof that failed, plus the minimal checks of `references/verification.md`. Add a regression test only when no existing proof covers the risk, as one cheap deterministic test, and only when contract code cannot carry the constraint. A test added to freeze one symptom is a patch.

## 6. Report

Report through `references/reporting.md`, and state: what was wrong, in the Define form; the mechanism with each link's status; the upstream findings by layer, with anchors; what you fixed and where; and unresolved links, residual risk, and findings left for the user to authorize. A passing test is not the report.
