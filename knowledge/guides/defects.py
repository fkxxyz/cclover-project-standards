from .._meta import Guide, Point, Section
from .. import guides
from ..requirements.features import engineering
from ..requirements import users

defects = Guide(
    summary="Investigating, tracing upstream, fixing, and reporting a behaviour discrepancy.",
    when=users.defect,
    title="Defects",
    why=(
        "A fix that makes the symptom or the test go away is where most defect work wrongly stops, leaving the weak constraint, hidden assumption, or split source that allowed it.",
        "Treat each defect as evidence about the system, not only about one line.",
    ),
    serves=(engineering.cause_named,),
)

before_you_start = Section(
    of=defects,
    summary="Before you investigate",
    items=(
        Point(
            "An error whose message already gives the fix needs only the fix and the Route question.",
            see=lambda: trace_upstream,
        ),
        Point(
            "Label every material claim as fact (observed, with its scope), inference (follows from facts), hypothesis (needs evidence), or unknown.",
            why="Never promote a report, a test, current behaviour, or a plausible story to truth, because a test failure proves disagreement with the test, not that the implementation is wrong.",
        ),
    ),
)

define = Section(
    of=defects,
    summary="Define",
    items=(
        Point(
            "Before searching broadly or guessing, state the problem so it can be falsified: under condition C, S does A, but E is expected, with impact I.",
            more=(
                "Keep the observation, the proposed cause, the frequency, and the impact apart.",
                "Name where E comes from, such as a requirement, contract, document, or the user.",
            ),
        ),
        Point(
            "Bound which inputs, environments, versions, and symptoms belong to this problem, and do not merge similar symptoms before evidence says they share a cause.",
        ),
        Point(
            "If E is itself unsettled, report it and continue only with work that does not depend on it.",
            why="Expected behaviour is the user's decision, not yours to invent.",
        ),
        Point(
            "Return to Define whenever later evidence changes A, E, I, or the boundary."
        ),
    ),
)

localize = Section(
    of=defects,
    summary="Find where it first goes wrong",
    opens="you have not observed the first wrong state yourself",
    items=(
        "Narrow the discrepancy along three dimensions: time, space, and cause.",
        Point(
            "Time: find when the discrepancy becomes true, including trigger, event order, threshold, and last good versus first bad version, by bisecting history or minimizing the input.",
            more=(
                "The first bad version is when the fault became visible, not necessarily when it was introduced: where the exposing change is itself correct, ask what else depended on the old behaviour and since which commit.",
                "Two errors that cancelled each other are one fault, introduced at the first of them.",
            ),
        ),
        Point(
            "Space: find the earliest boundary (component, call, data flow, or persistence) where reality departs from expectation.",
            why="Compare inputs and outputs at boundaries to halve the remaining range rather than reading every implementation, because a suspicious line is not automatically the first wrong boundary.",
        ),
        Point(
            "Cause: compare minimally different working and failing cases, then change one candidate factor at a time."
        ),
        Point(
            "First try to turn the discrepancy into an executable target: a failing test, script, or command.",
            why="An exact reproduction narrows more than reading does.",
            more=(
                "Each time you create a repro or diagnostic script outside the repo, note its path immediately so it is not forgotten in a temp directory when the session ends.",
            ),
            see=lambda: guides.recording.placing,
        ),
        Point(
            "Choose each next action by how much its outcomes would change what you do next, at acceptable cost, with no fixed order of tools.",
            more=(
                "Before acting, be able to say which unknown it targets and how different results would update your picture.",
                "Adding logs to see is not an action: instrument a specific unknown.",
            ),
        ),
        Point(
            "Probe a missing link cheaply before reporting it, rather than handing the user the most valuable unknown as needing instrumentation.",
            more=(
                "A wrapper that prints a value at a boundary, or a patch applied at run time without touching a source file, is investigating even when the task forbids fixing.",
                "Stop short only when the probe is costly, risky, or reaches external state, and say which.",
                "Preserve evidence and external state, and remove temporary instrumentation before finishing.",
            ),
        ),
        Point(
            "One tool round holds only actions that need no decision in between, and never hides investigating, changing, and verifying in one compound command.",
            more=(
                "When a result can change whether or how the next action should run, stop, read it, restate the current picture in a line, and only then continue.",
            ),
        ),
    ),
)

explain = Section(
    of=defects,
    summary="Explain",
    items=(
        Point(
            "Build the causal mechanism, not a location: precondition -> input or event -> state transition -> first wrong state -> propagation -> symptom.",
            more=(
                "Mark each link as fact, inference, or hypothesis.",
                "Check that it explains the failing cases, the working cases, and every counterexample, narrowing the claim if it covers only part.",
                "Derive and test a prediction that could disprove it, and look for a materially different explanation instead of accepting the first coherent story.",
                "If the mechanism cannot be established, report the scoped result and the unresolved links.",
            ),
        ),
    ),
)

trace_upstream = Section(
    of=defects,
    summary="Required for every defect: find what let it happen, not just the broken line",
    opens="you face any defect, before you explain it or suggest anything",
    items=(
        "Before explaining or fixing it, use the defect as a counterexample: the located fault explains how this instance happened, not that the system's constraints, boundaries, or intent were sufficient.",
        "Read only what could express, constrain, own, detect, contain, or explain this mechanism, read-only, with no new reproduction and no general review, asking upward from the code:",
        Point(
            "Implementation:",
            why="does the code realize the constraint faithfully, or duplicate it, hide a coupling, or defend locally?",
        ),
        Point(
            "Contract:",
            why="do the boundary's types, schemas, and interface semantics carry the constraint, or must callers reconstruct it from implementation knowledge?",
        ),
        Point(
            "Consumer:",
            why="who uses this boundary and what do they need from it, since a boundary shaped without its consumer in mind is a model fault?",
            more=(
                "Ask `where` on the implementation file as well as the failing test, since the test's own entry names no caller, then `requirements` for the actor.",
                "The consumer may be an agent reading the product's words, who takes each flag and each line literally and has no code to consult.",
            ),
        ),
        Point(
            "Ownership:",
            why="which component guarantees this invariant, and is it one place or enforced by several in coordination?",
        ),
        Point(
            "Model:",
            why="can the representation hold illegal, contradictory, or implicit states?",
        ),
        Point(
            "Architecture:",
            why="are sources of truth, consistency, and communication placed so that errors stay local and ordinary changes stay understandable?",
        ),
        Point(
            "Requirement:",
            why="is the acceptance intent stated clearly, completely, and currently, or must it be reconstructed from scattered or stale statements?",
        ),
        Point(
            "Route:",
            why="could a session starting from the briefing have avoided this, or did a fact it needed live where no route led?",
        ),
        Point(
            "Keep cost and effort out of this step: ask only whether a concrete improvement in clarity, constraint, boundary, representation, or single source would have prevented, limited, detected, contained, or eased recovery from this fault.",
            more=(
                "Finding an improvement at one layer does not rule out others there, and a lower layer is not clear until the layers above it have been checked.",
                "Before stopping, set aside your first conclusion and search the higher layers again for a smaller, still relevant improvement.",
                "Grammar, style, and elegance with no tie to this fault are not findings, and neither is a criticism that holds only after you invent a requirement or design.",
            ),
        ),
        Point(
            "Rank where the constraint should live by strength: contract code (type, schema, enforced invariant) over a fast, deterministic, in-process test (side-effect-free, well under the test-group limit) over one comment or documentation item.",
            why="Settle for the weaker form only when the stronger cannot express the constraint, and a defensive guard is not contract code.",
            see=lambda: guides.verification.admitting,
        ),
        Point(
            "A recommended fix that changes a boundary (a signature, a report, an option, a schema) is a design, and an investigation that forbids fixing still ends in one.",
            why="The cheapest patch that silences the symptom is the option a recommendation tilts to unless the design is made first.",
            more=(
                "Before ranking fixes, design the boundary from scratch for its real consumers, as `coding` steps 1 and 2 do.",
                "Recommend that design first; list a cheaper variant beside it with what it gives up, never as the first choice and never as 'later', which defers to nobody.",
            ),
            see=lambda: guides.coding.coding,
        ),
        Point(
            "Support each finding with anchors: path, lines, symbol or section, and the smallest excerpt that survives line drift.",
            more=(
                "A claim that an expression is missing names the file where it belongs and the scope you searched, not global absence.",
            ),
        ),
    ),
)

fix = Section(
    of=defects,
    summary="Fix",
    items=(
        Point(
            "Fix the highest-layer improvement your change is authorized to make, inside the code and documents it affects, not the first line that turns the test green.",
            more=(
                "Replace the faulty mechanism instead of wrapping it, and put the constraint in the strongest form its layer allows.",
            ),
            see=(lambda: guides.coding.coding, lambda: trace_upstream),
        ),
        Point(
            "Do not make a finding beyond your authorization unasked: put it to the user in the same report with its mechanism.",
            why="Size is a reason to plan the repair, not to leave it.",
            see=lambda: guides.reporting.found,
        ),
        Point(
            "Verify the fix with the proof that failed plus the minimal checks required.",
            more=(
                "Add a regression test only when no existing proof covers the risk, as one cheap deterministic test, and only when contract code cannot carry the constraint.",
                "A test added to freeze one symptom is a patch.",
            ),
            see=(
                lambda: guides.verification.when_to_stop,
                lambda: guides.verification.admitting,
            ),
        ),
    ),
)

report = Section(
    of=defects,
    summary="Report",
    items=(
        Point(
            "Report through the reporting guide, because a passing test is not the report.",
            more=(
                "State what was wrong in the Define form.",
                "State the mechanism with each link's status.",
                "State the upstream findings by layer, with anchors.",
                "State what you fixed and where.",
                "State unresolved links, residual risk, and findings left for the user to authorize.",
                "Account for every script created outside the repo: promoted to a `Command`, test or `Rule`, confirmed one-off, or—when read-only—MUST be proposed for saving alongside any verified non-generic finding costly to redo.",
            ),
            see=lambda: guides.reporting.reporting,
        ),
    ),
)
