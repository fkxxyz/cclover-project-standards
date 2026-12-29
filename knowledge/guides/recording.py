from .._meta import Case, Guide, Point, Section
from .. import guides, skill
from ..requirements.features import governance
from ..requirements import facts, product, users
from . import objects

recording = Guide(
    summary="What knowledge deserves keeping in a project, and where each kind is recorded.",
    when=(users.knowledge_change, users.learned),
    title="What stays and where to record it",
    why=(
        product.knowledge_rot,
        product.forgotten,
        "So every entry earns its reading cost, carries a reason a later reader can check, and lands in one place where later sessions find it.",
    ),
    serves=(governance.written,),
)

what_stays = Section(
    of=recording,
    summary="What stays",
    items=(
        "Test every sentence or object, yours or inherited, against six criteria before keeping it.",
        Point(
            "Floor: a fresh agent starting from the briefing alone must be able to locate, interpret and act on all knowledge of continuing value.",
            why="That covers decisions, findings and failed attempts with their boundaries, procedures, constraints, couplings, user preferences and authorization boundaries, external assets with how to obtain them, and recovery routes.",
            more=(
                "Every claim carries a reason (measurement, derivation, consequence or cost) so a later reader can check or correct it, and no record names who said, chose, approved or accepted it.",
                "A name adds nothing to a sound reason and keeps a stale one obeyed; a quotation is a name too, so the date and the commit are the only provenance.",
                "Write a decision as its trade-off and reason, whoever made it; ask when none was given, and leave the check failing if no reason follows.",
                "When the user corrects a practice that will recur, write it down in that task and say in the same reply where, because a correction kept only in the conversation is given again.",
                "Never turn not found in this search into does not exist.",
                "That includes reusable scripts (even drafted in a temp directory) and non-generic investigation, design, debugging or PoC methods costly to redo that still hold a month later, each with the assumptions that could invalidate it.",
            ),
        ),
        Point(
            "Ceiling: a fact lives in one place, a rule set is a governing model rather than an incident ledger, and text that does not change what a reader does next is deleted.",
            why="A second copy makes the next reader choose, and Git keeps what was cut, so deleting is the default and adding must justify itself.",
            more=(
                "Before adding anything, try to merge it into an existing principle, and replace a cluster of prohibitions with the positive principle they follow from.",
                "Deliberate repetition stays justified only for safety-critical instructions, standalone runbooks, and fragile exact commands.",
            ),
        ),
        Point(
            "Cost: judge text by who loads it, preferring fewer steps, fewer detours, less irrelevant loading and leaner relevant text.",
            why=facts.context_cost,
            more=(
                "Stale information costs more than missing information, and stating a path beats requiring a search.",
                "Put information where the tasks that need it already pass, and put it on the path every task reads only when frequency times saving exceeds everyone's reading cost.",
            ),
        ),
        Point(
            "Shape: arrange all knowledge as a tree the reader descends only where its task leads, never as a flat list, pages or a long run of text.",
            why="All knowledge has a structure, and leaving it unfound makes the reading cost grow with the project and buries what matters.",
            more=(
                "Each node states its own conclusion and one line per child that is enough to decide whether to open it.",
                "Split a node too large to read at a glance by meaning; pagination, truncation and a raised limit only hide the missing structure.",
            ),
            see=lambda: guides.over_limit.over_limit,
        ),
        Point(
            "Scope: tracked files hold only long-term knowledge the repository owns.",
            why="What the machine or deployment owns goes to Environment; generic knowledge, secrets, tool or runtime behaviour, session coordination and other people's uncommitted work stay out.",
            see=lambda: guides.environment.what_is_machines,
        ),
        Point(
            "Derivability: keep a statement only if a fresh agent without it would behave differently on a representative task and could not derive it from what is already stated or one cheap read of the code.",
            why="Detail the code already states, such as signatures, field lists, call sequences and values, is a copy that drifts and buries what only knowledge can say.",
        ),
    ),
)

placing = Section(
    of=recording,
    summary="Placing knowledge",
    opens="you decide where a fact, a rule or a record belongs",
    items=(
        "Decide where a fact belongs by what it is, checking first whether it will still hold a month later.",
        Case(
            when="Current truth about the system: requirements, software architecture, contracts, and runtime procedures",
            do="Update its object under `requirements/` or `architecture/`; prose that must stay Markdown is a `Document` with a `Decision` only it rests on, rewritten in place",
            see=objects.every_fact,
        ),
        Case(
            when="Repository governance: file layout and placement, engineering and verification norms, automated checks, or how the knowledge system itself is edited and rendered",
            do="Update `governance/` (`Placement`, `Standard`, `Rule`, or `Generated`), preferring an automated `Rule` over a `Standard` whenever a check can enforce it",
            see=lambda: guides.schema.package,
        ),
        Case(
            when="A durable user preference: product taste or value trade-off, project engineering habit, or cross-project personal habit",
            do="Put product taste in `requirements/` (`Quality` or scope), system constraints in `architecture/` (`Constraint`, `Concept`, `Decision`), repo habits in `governance/` (`Standard`, `Rule`), and personal habits outside the repo",
            see=objects.requirements,
        ),
        Case(
            when="A lasting structural cost carried until someone acts",
            do="Write a `Debt` object naming what it concerns and the condition that makes it worth paying",
            see=objects.lifecycles,
        ),
        Case(
            when="A choice weighed among options, a measurement, a failed attempt, or an incident analysis",
            do="Write a `Decision` or `Evidence` object, or a dated record linked from what it supports",
            see=lambda: records,
        ),
        Case(
            when="A reusable diagnostic, debugging, verification or PoC script (including one drafted outside the repo or in a temp directory)",
            do="Promote it into its module as a `Command` (`HelpCommand` if `--help` is safe, else a `check()` subclass) cited by a `Guide` or `Page` with its assumptions; make a fixed invariant a test or `Rule` instead",
            see=lambda: guides.schema.connected,
        ),
        Case(
            when="A non-generic investigation, design, debugging or PoC method costly to redo that still holds a month later",
            do="Put it in the `Guide` `Section` for the moment it is used, or in the owning module's `architecture/` object, noting the assumptions or boundary under which it stops applying",
        ),
        Case(
            when="A machine or deployment fact: host, path, address, local service or hardware",
            do="Write it as git-ignored Environment knowledge, asking when missing and never guessing",
            see=lambda: guides.environment.the_files,
        ),
        Case(
            when="Volatile or session-lived state: progress, task state, open risks, undecided findings",
            do="Put it in your report only, or replace it with the command that derives it; never commit it to the repository",
            see=lambda: skill.knowledge_born,
        ),
        Case(
            when="Long-term knowledge with no stated home yet",
            do="Record it in the closest class marked `provisional`, failing until the user confirms it, rather than dropping it (never for Environment facts)",
        ),
        Point(
            "Recording takes one write: the object, whose references the language checks and whose queries reach it by area and class.",
            why="An existing project keeps its paths and justifies any surviving prose via `Document` or `EveryFileIsDocument.whitelist` referencing a `Decision`.",
            see=objects.what_an_object_buys,
        ),
        Point(
            "Keep knowledge in the area of its module, on a parent only when every part needs it, and derive machine-owned facts such as test counts, versions and ports instead of copying them.",
            why="Owners are objects and documents, not people; who is accountable is the project's business.",
        ),
        Point(
            "External project knowledge kept outside Git is routed by a standard the briefing prints, saying it is ignored, how to obtain or recover it, and printing the route even when the file is absent.",
            why="A fresh session still finds how to obtain it, and credentials never appear.",
        ),
        Point(
            "Record established layout conventions, repository norms, and knowledge-maintenance rules in `governance/` as soon as they are introduced or changed, and never invent speculative prohibitions without a real constraint.",
            why="Waiting for repeated errors pays the mistake cost across sessions, whereas enforcing real invariants with `Rule` and `Placement` keeps the briefing lean.",
        ),
    ),
)

records = Section(
    of=recording,
    summary="Dated records and findings",
    opens="you record a dated finding, measurement or failed attempt",
    items=(
        Point(
            "A dated record keeps what was known and decided at its date and is never rewritten to current state.",
            why="Rewriting history hides why earlier choices were made; correct errors, status and links in place with the correction marked.",
        ),
        Point(
            "A record is not routed in the briefing; the source or object it supports links it, and it leaves when nothing cites it.",
            why="Git keeps retired records, and `superseded` is a step to leaving rather than a place to stay.",
            see=objects.lifecycles,
        ),
        Point(
            "A result keeps its inputs, units and method, and a negative finding names the boundary within which it fails and when to revisit it.",
            why="A finding without its inputs or boundary cannot be reused or re-tested when conditions change.",
        ),
        Point(
            "Keep source found distinct from mechanism validated, and keep immutable sources separate from disposable working files.",
        ),
        Point(
            "Use the date and the entry's own commit as provenance, never a commit hash in prose.",
            why="A history rewrite invalidates commit hashes.",
        ),
    ),
)

at_birth = Section(
    of=recording,
    summary="You just learned something no document states",
    opens="the user corrects you or gives a reason, an attempt fails, or a fact turns up that no document states",
    items=(
        "Note what was learned and where it belongs as it happens, not at the end.",
        Case(
            when="You abandon an approach: a proof of concept fails, a library cannot, a proposal is rejected",
            do="Note the attempt and the boundary within which it fails",
        ),
        Case(
            when="You write a script outside the repo (debugging, repro, check, PoC) or validate a non-generic method costly to redo that still holds a month later",
            do="Record its path, purpose and assumptions right away: save it when acting, or propose saving it after a read-only investigation",
        ),
        Case(
            when='The user corrects you beyond a one-off, as in "not like that, we always…"',
            do="Note the convention or purpose no document states, which the next session would get wrong again",
        ),
        Case(
            when="You follow a pattern inferred from nearby code",
            do="Note the convention no document states",
        ),
        Case(
            when="The user states a durable need, decision, preference, or trade-off",
            do="Note it with its reason, or mark what is inferred or unknown, to write before code changes",
        ),
        Case(
            when="A change establishes or changes where files or artifacts belong, a repository engineering or verification rule, or how the knowledge system is maintained",
            do="Record it immediately in governance objects (`Placement`, `Standard`, or `Rule`), preferring automated checks over prose",
        ),
        Case(
            when="You get a fact by searching, listing directories, guessing a path, or a failed command rather than from the briefing and its queries",
            do="Note the missing object, placement rule or summary: a defect of the project, not a detour of yours",
        ),
        Point(
            "Leave out generic knowledge, progress, plans, next steps and what this session did.",
            why=users.salience,
        ),
    ),
)
