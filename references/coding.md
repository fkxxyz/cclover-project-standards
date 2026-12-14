# Coding

Read before designing, writing, or changing code. Code is the last step of a change, not the first. Each rule here is a way a project quietly becomes unmaintainable, at a cost that falls on users and later sessions rather than on you.

## Design before code

No implementation starts until the design is written into the project's documents. Every change follows this order.

**1. Find the essence.** What is the task for: the need behind its wording, who has that need, what outcome they want. Is the requested change the right way to meet it, or a symptom-level request whose real answer is elsewhere? What would make the task smaller or unnecessary? If the requested change is not the right way to meet the need, propose the better way before implementing (SKILL.md, "An instruction names an outcome"). Ask about the need itself only when evidence cannot settle it; that is the user's decision, not yours to invent.

**2. Reassess as an architect.** Act as a professional architect designing this area today, from the need and from long-term maintainability, not as a maintainer adding to what exists. Presume nothing in the area is reasonable: not the architecture or its recorded decisions, not the design, layout, file names, or identifiers, not the wording of documents. Read the existing system to learn what is true, not what is right. What is unreasonable, bloated, or unnecessary (compatibility code, abstraction, design, document text) is deleted or replaced boldly. Keep compatibility only for a named consumer that exists and cannot be changed in the same change. The area is whatever the task's essence reaches, not the lines you expect to edit. If locating the change took exploration far beyond its size (a dozen files read to change one), the area is out of control (SKILL.md, "The largest risk"): stop here, before any design or edit, and put the choice to the user, with your recommendation and the cost of each: repair the slice of the area this task touches first and then do the task on it (`references/refactoring.md`), or do the task on the current structure.

Judge from two views:

- **Maintainers, including later agents:** easy to understand, readable, clear structure, a local change stays local, each constraint enforced where it lives.
- **Users, whoever calls, runs, or operates the thing:** fewer steps, clear defaults, clear errors and status, predictable behavior.

**3. Settle the unknowns the design rests on.** Name each fact the choice of design depends on that nobody has established yet: whether a library or platform can do something, how a system behaves under some condition, what a change would cost. Settle each before designing, by the cheapest means that answers it: read code, consult documentation, research, or build a throwaway proof of concept kept out of the project tree or discarded afterward. A design chosen over an unknown is a guess, and the documents written for it are rewritten when the guess fails. The findings are inputs to the design; one worth keeping becomes a record (`references/knowledge-system.md`). A proof of concept is evidence, not a first draft of the implementation.

**4. Design.** To the depth the change needs, decide:

- responsibilities and boundaries: who owns each fact, the source of truth, the dependencies;
- interfaces, types, and the state model, so that illegal states cannot be represented;
- error and recovery behavior;
- file and directory structure, and names;
- build, deployment, and startup, where affected.

Choose among alternatives, not the first that works; note those you weighed and why they lost. List what is deleted or replaced. If live data or consumers exist, say how they migrate. Say how each invariant will be proved, by the cheapest sufficient proof (`references/verification.md`).

**5. Write the design where it stays true, first.** State each part of the target design in the strongest home that can hold it. A type, a schema, or a dependency rule the gate enforces comes first, and so does a knowledge object (`references/briefing.md`), whose references the language checks and whose `check()` compares it with the code: what is checked cannot drift. Prose is an attribute of an object and holds only what structure cannot say: a contract no check expresses, the weighing behind a decision, the user's purpose. Before writing each sentence of prose, answer three things. What kind of statement is it: boundary or contract, reason, measurement, procedure, or implementation? What question does the section it goes to exist to answer? For a standard structure such as arc42, that is the chapter's stated intent, not what the chapter already holds. Would the sentence still hold if the internals behind the same boundary were rewritten? If not, it is implementation and the code already says it; a reason the code cannot show is a comment beside that code. A measurement is an evidence object. A reason is a reference from the object to its premises, with at most a line of weighing; a weighing that is long or keeps being questioned is a decision object. Replace what no longer holds and delete what is gone. These statements describe the target and become current when the code lands; commit them together. Until this step is done, nothing else changes.

**6. Implement to the design.** The code realizes the documents. If implementation shows the design is wrong or meets an unknown step 3 missed, stop, settle it, correct the design documents, then continue.

**Depth.** Steps 1 and 2 are never skipped. Step 3 runs only when the design rests on an unknown. Step 5 is required whenever the change alters what a document or check holds: a boundary, contract, or invariant; a name or structure the briefing shows; behavior a user sees; how the system runs; a reason. A change behind an unchanged boundary edits no architecture document: it needs steps 1 and 2 answered in a few lines.

## Design rules

The design and the code satisfy these.

### Bound what you add

Name what bounds or ends every addition, where the addition is defined:

- Flags, compatibility branches, migrations, adapters, staging code, temporary paths: an observable exit condition.
- Configuration, jobs, dependencies, caches, fixtures: a way for them to leave. Tests follow `references/verification.md`.
- Growth stays proportional. When a small capability needs many cross-cutting edits, or a new backend needs branches in unrelated modules, responsibilities or platform differences have leaked past their boundary: repair the boundary instead of adding the edits.

### One source per fact

A schema, default, configuration value, state, invariant, or verification oracle has one definition; everything else derives from it. Where a second copy must exist, name the source and the mechanism that keeps the copy in sync. Mirrored or cached state states how it is invalidated.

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

Inside the area the design covers, nothing is presumed reasonable (above). Outside it, size, duplication, a manual step, an unusual dependency, a complex algorithm, or a missing abstraction is not a defect by itself: fix it only when the repair is cheap, low-risk, and inside your change; otherwise leave it and, if it matters, put it to the user (`references/refactoring.md`, "Decide"). This covers what is unrelated to a defect in hand: a design flaw that produced a defect is not a burden to leave, and goes to Decide there. These stay as they are:

- Cost the work itself explains: integration testing, large data, expensive computation, network latency, security constraints. Only waiting, serialization, and fixed delays are avoidable.
- Deliberate duplication across independent consumers or contracts.
- Rare manual work that is safer by hand.
- Temporary code with a bounded exit and current proof value.

Code nobody consumes is delete-on-sight: it is navigated, compiled, and defended. A burden whose cause lies outside the project is reported to its owner, who is named, with the mechanism and the in-project repair you rejected.
