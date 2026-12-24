from .._meta import Guide, Point, Section, Step
from .. import guides, skill
from ..requirements.features import engineering
from ..requirements import product, users

coding = Guide(
    summary="Design-first coding: the six steps before and during implementation, the design rules, and restraint outside the design area.",
    when=users.code_change,
    title="Design-first coding",
    why=(
        product.rot,
        "Code is the last step of a change, not the first: each rule here stops a project from quietly becoming unmaintainable at a cost borne by users and later sessions.",
    ),
    serves=(engineering.complexity, engineering.users_first),
)

design_before_code = Section(
    of=coding,
    summary="Design before code",
    items=(
        "No implementation starts until the design is written into the project's knowledge, following these six steps in order.",
        Step(
            "Find the essence.",
            how="Identify the need behind the task's wording, who has that need, what outcome they want, and what would make the task smaller or unnecessary.",
            more=(
                "If the requested change is a symptom-level request rather than the right way to meet the need, propose the better way before implementing.",
                "When the task conflicts with an existing requirement or constraint, or missing motivation would change the design, stop before editing and put the conflict or likely motives with concrete options to the user.",
                "Infer only a reason, never who uses a change or what for: proceed on one you can infer safely without conflict, mark it `provisional=True`, which fails the check until the user confirms it, and invent none.",
                "Find who uses what you will change and what they want done (`where <path>`, `requirements`), because a design without them delivers the function asked for and misses what its user needs around it.",
                "When the change alters what someone sees or does and no story records it, your next message asks the user to confirm who uses it, what each wants done and how to tell it worked, before any design question.",
                "Follow each story past the function asked for, to what its user does next, how it fails and how they learn of it, and propose the missing pieces yourself so the user does not have to find them.",
            ),
            see=(lambda: skill.who_you_are, lambda: guides.schema.classes),
        ),
        Step(
            "Reassess as an architect.",
            how="Design this area today from the need and long-term maintainability rather than adding to what exists, presuming nothing in it is reasonable: architecture, recorded decisions, layout, names or wording.",
            more=(
                "Read the existing system to learn what is true, not what is right, and delete or replace what is unreasonable, bloated or unnecessary.",
                "Keep compatibility only for a named consumer that exists and cannot be changed in the same change.",
                "The area is whatever the task's essence reaches, not the lines you expect to edit.",
                "Judge from two views: maintainers (readable, local changes stay local, constraints enforced where they live) and users (fewer steps, clear defaults, clear errors, predictable behaviour).",
                "When the users include an agent, judge the interface as words read by someone who takes each flag literally: output says in plain words what happened, and an input that does not apply is refused instead of ignored.",
                "If locating the change took exploration far beyond its size, stop before designing or editing and ask the user whether to repair the slice this task touches first or work on the current structure, with the cost of each.",
            ),
            see=(lambda: skill.largest_risk, lambda: guides.refactoring.refactoring),
        ),
        Step(
            "Settle the unknowns the design rests on.",
            how="Name each unestablished fact the design depends on (capability, behaviour, cost) and settle it before designing by the cheapest means: reading code, consulting docs, researching, or a throwaway proof of concept.",
            more=(
                "A design chosen over an unknown is a guess whose documents get rewritten when the guess fails, and a proof of concept is evidence kept out of the tree or discarded afterward, never a first draft of the implementation.",
                "Findings are inputs to the design, and any worth keeping become a record.",
            ),
            see=lambda: guides.recording.records,
        ),
        Step(
            "Design.",
            how="To the depth the change needs, decide responsibilities and boundaries, interfaces and state models making illegal states unrepresentable, error and recovery behaviour, layout and names, and affected build, deployment or startup.",
            more=(
                "Choose among alternatives rather than taking the first that works, noting why rejected options lost, and list what is deleted or replaced.",
                "Lead a proposal to the user with the design you would choose from scratch and who it serves, then any cheaper variant with what it gives up, because opening with the cheap one decides the trade-off for them unseen.",
                "Before creating any new file, directory or artifact type, query `governance` for existing `Placement` rules instead of guessing where it belongs.",
                "If live data or consumers exist, specify how they migrate, and name the cheapest sufficient proof for each invariant.",
                "An agent starts with nothing in memory, so a change it is meant to use includes its guide: write what a fresh one reads to get from nothing to its outcome.",
            ),
            see=lambda: guides.verification.admitting,
        ),
        Step(
            "Write the design in the knowledge objects first: requirements, architecture, then governance.",
            how="Update requirements, then architecture, then governance (`Placement`, `Standard`, `Rule`) so each layer rests on the one below, folding in durable needs, decisions, preferences, layout rules and repo norms from the conversation.",
            more=(
                "Put every enforceable constraint in the strongest home that holds it (enforced types, schemas, dependency rules, checked objects), leaving prose only for contracts, weighings and user purpose.",
                "Before writing prose, ask its kind (boundary, reason, measurement, procedure or implementation), what question its section answers (for arc42, the chapter's stated intent), and whether it still holds if internals change.",
                "If rewriting internals would invalidate it, it is implementation the code already states; a reason the code cannot show is a comment beside that code.",
                "Record a measurement as an evidence object and a reason as a reference to premises with at most one line of weighing, making a long or repeatedly questioned weighing a decision object.",
                "Replace what no longer holds and delete what is gone; commit the target design together with the code, and change no implementation or test until this step is done.",
            ),
            see=(lambda: guides.objects.every_fact, lambda: guides.recording.placing),
        ),
        Step(
            "Implement to the design, and anchor new tests to the claims they verify.",
            how="The code and its tests realize the requirements, architecture and governance rules; if implementation shows the design is wrong or meets an unknown step 3 missed, stop, settle it, correct the objects, then continue.",
        ),
        Point(
            "Depth: steps 1 and 2 never skip, step 3 runs for an unknown, and step 5 runs when changing a boundary, contract, layout, repo norm, briefing, behaviour, runtime or reason, or after a durable need, decision or preference.",
            why="A change behind an unchanged boundary with no new conversation knowledge or repo rule edits no knowledge objects and needs only steps 1 and 2 answered in a few lines.",
        ),
    ),
)

design_rules = Section(
    of=coding,
    summary="Design rules",
    items=("The design and the code satisfy these rules.",),
)

bound_additions = Section(
    of=design_rules,
    summary="Bound what you add",
    items=(
        Point(
            "Name what bounds or ends every addition where the addition is defined.",
            more=(
                "Flags, compatibility branches, migrations, adapters, staging code and temporary paths carry an observable exit condition.",
                "Configuration, jobs, dependencies, caches and fixtures carry a way for them to leave, and tests follow the verification guide.",
            ),
            see=lambda: guides.verification.admitting,
        ),
        Point(
            "Growth stays proportional.",
            why="When a small capability needs many cross-cutting edits or a new backend needs branches in unrelated modules, responsibilities or platform differences have leaked past their boundary, so repair the boundary instead of adding the edits.",
        ),
    ),
)

one_source = Section(
    of=design_rules,
    summary="One source per fact",
    items=(
        Point(
            "A schema, default, configuration value, state, invariant or verification oracle has one definition, and everything else derives from it.",
            more=(
                "Where a second copy must exist, name its source and the mechanism that keeps it in sync.",
                "Mirrored or cached state states how it is invalidated.",
            ),
        ),
    ),
)

extend_model = Section(
    of=design_rules,
    summary="Extend the model, not the exception",
    items=(
        Point(
            "A new case revises the governing model or rule instead of joining an override or branch list, and a third case of one shape replaces the shape.",
            more=(
                "Behaviour lives with the feature that owns it rather than in a central switchboard of branches, and platform-specific code stays inside its platform boundary.",
                "Prefer a smaller governing boundary to a speculative framework, introducing an abstraction only for repeated structure, weak semantics, a current cost or credible change pressure.",
            ),
        ),
    ),
)

replace_not_add = Section(
    of=design_rules,
    summary="Replace, do not add beside",
    items=(
        Point(
            "When you replace a mechanism, delete the old one in the same change.",
            why="A fix that adds a wrapper, adapter, fallback, assertion or flag without lowering the total burden is layered on the symptom, so repair the cause instead.",
            see=lambda: guides.reporting.finish,
        ),
        Point(
            "Prefer checks that fail when nothing references an asset over checks that assert the asset exists, and never mechanize a preference.",
            why="A check that an asset exists blocks its own deletion; where a gate must name an asset, record what retires the asset and then the gate.",
        ),
    ),
)

keep_local = Section(
    of=design_rules,
    summary="Keep change local",
    items=(
        Point(
            "A representative local change should load little unrelated code, configuration or fixture, with invariants and side effects visible at the boundary rather than buried in magic configuration or generated behaviour.",
        ),
        Point(
            "For hand-maintained files: under 300 lines needs no check, 300 to 500 observe, over 500 check cohesion, over 800 split unless cohesion clearly justifies size, and over 1,000 review first.",
            why="A cohesive long file can be cheaper than fragmented indirection.",
            more=(
                "Enforce the limits with `FileLineLimit`: whitelist a size that is right with a `Decision`, and carry a wrong one as `Oversize(debt, lines)`, which may only shrink.",
            ),
        ),
        Point(
            "Keep directories shallow and cohesive: split subdirectories before direct entries exceed 12, and enforce the cap with `DirectoryFileLimit`.",
            why="Dumping files or subdirectories flat into one folder hides module boundaries and forces broad directory scans.",
        ),
    ),
)

running_cost = Section(
    of=design_rules,
    summary="Cost of running",
    items=(
        Point(
            "Produce and compute no more often than consumption needs, preferring events to polling and deriving once rather than repeatedly.",
            why="Compare producer and consumer rates against required freshness.",
        ),
        Point(
            "Avoid per-request allocation, copying and synchronization on hot paths, leave idle work at zero, and add no runtime, dependency or download the job does not need.",
        ),
        Point(
            "Measure before claiming a speedup, on equivalent work and the same completion boundary."
        ),
        Point(
            "Await a condition rather than sleeping a fixed time, and record the reason for any restrictive setting such as a single worker, serial order, fixed delay or global timeout.",
        ),
    ),
)

fail_legibly = Section(
    of=design_rules,
    summary="Fail legibly and recover",
    items=(
        Point(
            "Errors name their cause, and faults that would be hard to localize leave a causal trace."
        ),
        Point(
            "Anything touching external state considers timeout, retry with backoff, idempotency, cancellation, cleanup, crash recovery and rollback.",
        ),
        Point(
            "Implementation must not impose unnecessary user steps, confusing defaults, or missing cancellation and status feedback.",
        ),
    ),
)

restraint = Section(
    of=coding,
    summary="Restraint",
    items=(
        Point(
            "Outside the area the design covers, size, duplication, a manual step, an unusual dependency, a complex algorithm or a missing abstraction is not a defect by itself.",
            why="Fix it only when the repair is cheap, low-risk and inside your change; otherwise leave it and, if it matters, put it to the user.",
            more=(
                "This covers what is unrelated to a defect in hand: a design flaw that produced a defect is not a burden to leave and goes to Deciding.",
            ),
            see=lambda: guides.refactoring.deciding,
        ),
        Point(
            "Leave these four kinds of cost as they are:",
            more=(
                "Cost the work itself explains (integration testing, large data, expensive computation, network latency, security constraints), where only waiting, serialization and fixed delays are avoidable.",
                "Deliberate duplication across independent consumers or contracts.",
                "Rare manual work that is safer by hand.",
                "Temporary code with a bounded exit and current proof value.",
            ),
        ),
        Point(
            "Code nobody consumes is delete-on-sight.",
            why="Unused code is still navigated, compiled and defended.",
        ),
        Point(
            "A burden whose cause lies outside the project is reported to its named owner, with the mechanism and the in-project repair you rejected.",
        ),
    ),
)
