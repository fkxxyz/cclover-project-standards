"""The briefing: what every session reads from one command, and what it must show."""

from ...._meta import Criterion, Feature, Story, control
from ... import product, users

F = "meta/fixtures/"

briefing = Feature(
    summary="The briefing: one command that prints what every session needs, from objects checked against the code",
    serves=(product.maintainable,),
    qualities=(
        product.briefing_read_whole,
        product.fast_briefing,
        control.found_directly,
        control.agents_guided,
    ),
    excludes=(
        "Listing every object: the first layer names the dimensions to look objects up by.",
    ),
)
one_command = Story(
    summary="Everything every session needs from one command",
    of=briefing,
    agent=users.agent,
    situation=users.session_start,
    want="The project's goals, standards, structure and health from one command, in every project however small.",
    so_that="I find where to edit without exploring and never act on a picture I assembled from searches.",
)
first_layer = Criterion(
    summary="One command prints the goals and standards as their sentences, every other object only as dimensions to look it up by, and at most three ask-further lines for a file, a module, an object and `help`.",
    of=one_command,
    text=(
        "Goals and standards print their sentences only, without an object name or a title line.",
        "Areas name each module by the shortest form `area` accepts, without counts, and each agent guide line labels its agent by a short name.",
        "The ask-further block is at most three lines, each naming the command it points to.",
    ),
    tests=(
        F + "clean/cases::briefing",
        F + "clean/expected/briefing.txt::## Areas",
        F + "clean/expected/briefing.txt::- store: Keeps the catalogue",
        F
        + "clean/expected/briefing.txt::- (whole system): architectural objects that touch no module",
        F + "clean/expected/briefing.txt::- assistant: `AGENTS.md`",
        F + "clean/expected/briefing.txt::Sell goods to shoppers",
        F + "clean/expected/briefing.txt::A commit message is one line in English.",
        F + "clean/expected/briefing.txt::## Ask further",
        F + "clean/expected/briefing.txt::where <path>",
        F + "clean/expected/briefing.txt::help`: every command",
    ),
)
measured = Criterion(
    summary="The briefing stays within 6000 characters without printing its size, and the check fails for an oversized node with what is over, its size, the three largest commands per kind, the design-fault sentence and `guide over_limit`.",
    of=one_command,
    text=(
        "The design-fault sentence is one shared constant of the meta-code, carried by every failure and warning about something over a size limit.",
    ),
    tests=(
        F + "nodes/expected/check.txt::over 6000 characters",
        F + "nodes/expected/check.txt::This is no simple error but a design fault",
        F + "nodes/expected/check.txt::guide over_limit",
        F + "topics-bad/expected/check.txt::requirements node: 1 over 6000 characters",
        F + "nodes/cases::briefing",
    ),
)
where_measured = Criterion(
    summary="`where` prints no requirement tree, and prints the rules naming the file and its `used` chain whole, never folded or cut.",
    of=one_command,
    text=(
        "A `where` over the limit fails the check like any other node, so nothing about its size decides what it prints.",
    ),
    tests=(
        F + "limits/expected/where.txt::src/soft.py belongs to limits.area",
        F + "clean/expected/where-roomy.txt::belongs to",
        F + "wide/cases::where-hub",
        F + "wide/expected/where-hub.txt::### Rules naming src/hub.py (30)",
        F + "wide/cases::area-narrow",
        F + "wide/expected/area-narrow.txt::Depends on: parts.chained.chained",
        F + "wide/cases::where-chain",
        F
        + "wide/expected/where-chain.txt::step_39_a_long_name_for_the_chain_file_that_imports_the_next_one.py",
        F + "wide/cases::area-narrow-child",
        F + "wide/expected/area-narrow-child.txt::### Rules (30)",
    ),
)
name_tree = Criterion(
    summary="Listings group by successive name segments when their one-line entries do not fit one node, the heading stating the opening command once and each group line its count, never pages or truncation.",
    of=one_command,
    text=(
        "A module or package segment of an object's name ending in a sequence number, never the object's own name, fails the check naming `guide over_limit`, in one line per segment.",
        "A check that fails only on node limits and segment names closes by pointing to `guide over_limit`.",
    ),
    tests=(
        F + "nodes/expected/list.txt::live (30)",
        F
        + "nodes/expected/list.txt::## Term, open each with `python -m knowledge list Term <group>`",
        F + "nodes/cases::list-live",
        F + "nodes/cases::list-mirror",
        F + "clean/cases::list-decision-prefix",
        F + "sequence/cases::check",
        F
        + "sequence/expected/check.txt::name segment `parts_01` ends in a sequence number",
        F + "sequence/expected/check.txt::2 objects in it",
        F + "sequence/expected/check.txt::guide over_limit",
        F + "sequence/expected/list.txt::log_2026_12_14.dated",
        F + "over_limit/cases::check",
        F
        + "over_limit/expected/check.txt::What to do: `python -m knowledge guide over_limit`",
    ),
)
requirements_tree = Criterion(
    summary="Requirements open from features into sub-features and stories, and stories show their criteria, verification and satisfying modules, including situation filters and orphan criteria.",
    of=one_command,
    tests=(
        F + "clean/cases::requirements-story",
        F + "clean/cases::requirements-feature",
    ),
)
types_tree = Criterion(
    summary="`types` groups every class and element by the file that defines it, with the relations; a group lists its classes with their questions, and a class, element or relation opens in full.",
    of=one_command,
    text=(
        "A project splits a group too large for the node limit by splitting the file that defines its classes.",
        "Every group, class, element and relation node is measured against the limit.",
    ),
    tests=(
        F + "clean/expected/types.txt::- architecture (14): Actor",
        F + "clean/cases::types-group",
        F + "clean/expected/types-group.txt::## Types in requirements (13)",
        F + "clean/cases::types-group-own",
        F + "clean/expected/types-group-own.txt::Directory [arc42 5]",
        F + "clean/cases::types-class",
        F + "clean/cases::types-missing",
    ),
)
object_inspection = Criterion(
    summary="`show` prints every field, relation and listed item of an object in full, lists each requirement it serves on one line, and every name-taking query accepts a unique phrase when no name matches.",
    of=one_command,
    text=(
        "Each requirement the object serves whose sentence the fields above did not already print is one line of its name and sentence, opened with its own `show`.",
        "A list field prints every item on a line of its own, so an object over the node limit fails the check rather than folding a field to its count.",
        "The heading names the object and its class only, because the arc42 chapters a class answers are the writer's and `types` prints them.",
        "The object's kind prints once, as its readable value, and the `tag:` line only when it says something the kind does not.",
    ),
    tests=(
        F + "clean/expected/show.txt::## architecture.modules.server_side",
        F + "clean/expected/show.txt::### Serves (2), open each with",
        F
        + "clean/expected/show.txt::- requirements.checkout: Pay without creating an account",
        F + "rules/cases::show-rule",
        F + "rules/expected/show-rule.txt::- views.fast: Answers stay under a second",
        F + "rules/cases::show-decision",
        F
        + "rules/expected/show-decision.txt::- views.fast: Answers stay under a second",
        F + "wide/cases::show-hub",
        F
        + "wide/expected/show-hub.txt::- parts.live.backend_of_the_shop_that_keeps_the_shelves_and_answers_the_hub_01: Keeps the shelves the hub asks about.",
        F + "rules/cases::show-child",
        F + "rules/expected/show-child.txt::## views.child (Part)",
        F + "guides/cases::show-order",
        F + "guides/cases::show-form",
        F + "guides/expected/show-page.txt::name: reporting",
        F + "clean/expected/show-kind.txt::kind: workflow",
        F + "clean/cases::show-rule-phrase",
        F + "clean/cases::show-summary-phrase",
        F + "clean/cases::show-ambiguous-phrase",
        F + "clean/cases::show-missing-phrase",
        F + "guides/cases::guide-phrase",
    ),
)
never_fails = Criterion(
    summary="The briefing prints whatever a check does, raising or hanging included, and reports it in one health line that counts a check cut off apart and says the counts are then incomplete.",
    of=one_command,
    tests=(
        F + "broken/cases::briefing 0",
        F + "broken/expected/area-failing.txt::## Area faults.failing",
        F
        + "broken/expected/briefing.txt::did not finish in time, so the counts are incomplete",
    ),
)
mapped = Criterion(
    summary="An object written in a file a module owns is found in that module's area, so only session-wide knowledge is left to the whole system.",
    of=one_command,
    tests=(F + "guides/expected/area-guidance.txt::Rules that reach no requirement",),
)
second_layer = Criterion(
    summary="`area` shows a module's actors and requirements as a numbered tree, `where` shows the module chain and the file's rules instead of that tree, non-cascading objects and parts are counted, and every heading states its command once.",
    of=one_command,
    text=(
        "A feature the module itself satisfies is expanded into its sub-features and stories.",
        "Below a top line a goal or other requirement prints a nested line when the module claims it or a rule of the module rests on it or beneath it, with every line above it printed too.",
        "A quality reached by `refines` to a goal is nested under that goal, and a story a rule rests on is nested under its feature.",
        "Every requirement line between a root and a requirement shown is printed too and every number the node opens is contiguous; every level of the tree prints whatever the size of its node, so a node over the limit fails the check.",
        "A need nested under a goal is numbered and counted like a story under a feature, opening the goal shows it and its nested needs, and needs under no goal stay top-level.",
        "Numbering runs `1.`, `1.1`, `1.2` in one fixed order, so a nested line keeps the number it has when its parent is opened.",
        "The module's tree writes out only a requirement the module itself satisfies and prints every other line as the last segment of the requirement's name, so the page says what the module claims and points at what it reaches.",
        "A feature line shows its rule total and story count, a refined need shows its rule total and need count, and a story line its rule and criterion counts.",
        "Opening a number shows a feature's children and own rules or a story's want, reason, criteria and rules.",
        "A child module's node holds its own rules, requirements and actors.",
        "Each module above has one line with its name and its rule and requirement counts, because repeating its requirements in every part below fills each part's node with text `area` of that module prints.",
        "Each rule line states the rule, with its `why` when it writes one.",
        "Rules listed outside a requirement's node are each printed once, below the summaries of the requirements they keep true, with no requirement's internal name.",
        "`where` prints the path lines, one line per module of the chain with its counts under the `area` command, the rules naming the file, and one line saying requirements are read at design time with `requirements <topic>` and `area`.",
        "No requirement tree and no line of a module above prints in `where`, because a file's edit bounds are its module and the rules that name it.",
        "Every section heading states the command that opens its children once, never on each child line.",
        "The check measures every number a node opens.",
    ),
    tests=(
        F + "clean/expected/list-decision.txt::## Decision",
        F
        + "clean/expected/where.txt::src/web/cart.py belongs to architecture.modules.cart",
        F
        + "clean/expected/where.txt::- architecture.modules.web: Serves pages to shoppers (4 rules, 3 requirements)",
        F
        + "clean/expected/where.txt::Requirements are read at design time with `python -m knowledge requirements <topic>` and `python -m knowledge area <name>`.",
        F + "clean/cases::where-none 1 where docs/readme.md",
        F + "clean/cases::area-class",
        F + "clean/cases::area-system-class",
        F + "clean/cases::area-debt",
        F + "clean/cases::area-feature",
        F + "clean/expected/area-feature.txt::### Sub-features and stories (3)",
        F + "clean/cases::area-story",
        F
        + "clean/expected/area-story.txt::So that: Leaving costs nothing more than the goods",
        F + "clean/cases::where-story",
        F
        + "clean/expected/area-web.txt::### Parts (1), open each with `python -m knowledge area <name>`",
        F
        + "clean/expected/area-web.txt::architecture.modules.cart: Keeps a shopper's cart (0 rules, 0 debts)",
        F + "clean/expected/area-web.txt::2.1. check_cart (0 rules, 1 criterion)",
        F
        + "clean/expected/area-cart.txt::### Above (1), open each with `python -m knowledge area <name>`",
        F
        + "clean/expected/area-system.txt::## Area (whole system), open each with `python -m knowledge area system <Class>`",
        F + "nesting/cases::area-root",
        F
        + "nesting/expected/area-root.txt::### Parts (1), open each with `python -m knowledge area <name>`",
        F
        + "nesting/expected/area-root.txt::views.part: The quick part (1 rule, 0 debts)",
        F + "nesting/cases::area-part",
        F
        + "nesting/expected/area-part.txt::### Above (1), open each with `python -m knowledge area <name>`",
        F + "nesting/expected/area-part.txt::views.root (1 rule, 2 requirements)",
        F + "nesting/expected/area-part.txt::1. sell (1 rule, 3 needs)",
        F
        + "nesting/expected/area-part.txt::The first page loads quickly (1 rule, 0 criteria)",
        F + "nesting/cases::area-goal",
        F
        + "nesting/expected/area-goal.txt::### Needs (2), open each with `python -m knowledge area views.part <n.m>`",
        F + "nesting/expected/area-goal.txt::Checkout stays quick (1 rule, 1 need)",
        F + "nesting/expected/area-goal.txt::Checkout stays safe (0 rules, 0 criteria)",
        F + "nesting/cases::area-skipped",
        F + "nesting/cases::area-quick",
        F + "nesting/cases::where-part",
        F
        + "nesting/expected/where-part.txt::views.root: The shop root (1 rule, 2 requirements)",
        F
        + "nesting/expected/where-part.txt::Every part reads src/part.py once before it answers.",
        F
        + "nesting/expected/where-part.txt::The part answers src/part.py queries from memory.",
        F + "rules/cases::area-child",
        F + "rules/expected/area-child.txt::views.parent (9 rules, 2 requirements)",
        F + "rules/cases::area-leaf",
        F + "rules/expected/area-leaf.txt::views.bare (1 rule, 0 requirements)",
        F + "rules/cases::area-parent",
        F + "rules/expected/area-parent.txt::### Sub-features and stories (1)",
        F + "rules/cases::where-app",
        F + "rules/expected/where-app.txt::### Rules naming src/app.py (6)",
        F + "rules/expected/where-app.txt::- Answers stay under a second",
        F + "rules/expected/where-app.txt::- Answers stay under a second; Open a page",
        F + "deep/cases::area-full",
        F + "deep/expected/area-full.txt::(0 rules, 15 needs)",
        F
        + "deep/expected/area-full.txt::A buyer paying for an order from shelf A is answered before they lose interest",
        F + "deep/cases::area-opened",
        F + "rules/expected/where-app.txt::The app reads src/app.py once.",
        F
        + "rules/expected/where-app.txt::why: Reading it twice would miss the one-second target.",
        F + "rules/expected/where-app.txt::- Rules that reach no requirement (1)",
        F + "rules/cases::where-child",
        F + "rules/expected/where-child.txt::The child reads src/child.py once.",
        F
        + "wide/expected/where-hub.txt::Every reader would otherwise see a different shelf on each call.",
    ),
)
dependencies_listed = Criterion(
    summary="A module node lists every module it depends on and every module that uses it by name, whatever the size of the node.",
    of=one_command,
    text=(
        "A module list over the node limit fails the check instead of folding into counts by parent module.",
    ),
    tests=(
        F + "wide/cases::area-hub",
        F
        + "wide/expected/area-hub.txt::Used by: parts.live.instance_of_the_shop_that_serves_its_buyers_from_the_shelves_it_keeps_01",
        F + "wide/cases::area-instance",
        F + "wide/expected/area-instance.txt::Depends on: parts.hub.hub",
    ),
)
actors_first = Criterion(
    summary="A module's `where` and `area` listing opens with its header and actors, then one line per requirement and links to its rules.",
    of=one_command,
    tests=(F + "clean/expected/area-web.txt::### Customer",),
)
standards_reachable = Criterion(
    summary="A guide prints every section whole in one text and `area <module>` lists a module's guide sections by title alone, so a guide over the node limit fails the check.",
    of=one_command,
    text=(
        "The skill's directory is computed at run time, never stored as a machine path.",
        "A guide has no numbered sections and no one-line form for a section, so nothing is folded to fit.",
    ),
    tests=(
        F + "clean/cases::guide-standards",
        F + "clean/expected/guide-standards.txt::## Optional",
        F + "clean/expected/guide-standards.txt::Optional content.",
        F + "guides/cases::guide",
        F + "guides/expected/guide.txt::## Optional",
        F + "guides/expected/guide.txt::Optional content.",
        F + "clean/cases::guide-missing 1 guide nothing",
    ),
)
failures_grouped = Criterion(
    summary="The briefing says how many checks fail in one line, and `check` stays within the node limit: failures of one kind are one line with their count and first names.",
    of=one_command,
    text=(
        "`check` opens a kind to list every object in it, as a tree where the list is long.",
    ),
    tests=(
        F + "failures/cases::briefing 0",
        F + "failures/expected/briefing.txt::failing",
        F + "failures/expected/briefing.txt::check` lists them",
        F + "failures/cases::check 1 check",
        F + "failures/expected/check.txt::failing in 9 kinds",
        F + "failures/cases::check-kind 1 check 1",
        F
        + "failures/expected/check-kind.txt::open each with `python -m knowledge check 1 <group>`",
        F + "failures/cases::check-group 1 check 1 g0",
        F + "failures/expected/check-group.txt::rule_00: belongs to no module",
        F + "limits/expected/briefing.txt::6 warnings:",
    ),
)
requirements_whole = Criterion(
    summary="`requirements` prints every requirement and constraint of the project as its full sentence, with what each feature excludes, when they fit one node.",
    of=one_command,
    text=(
        "A story stands as the sentence saying what it wants, never its title, because the demand is what a change can break.",
        "A session that knows nothing of the project reads what binds a change without knowing which file or module it touches.",
        "A line holds no object name, count or relation, and `show` with a few words of it opens one with what rests on it.",
        "What the meta-code carries into every project is left out, because the skill already gives it.",
    ),
    tests=(
        F + "clean/cases::requirements",
        F + "clean/expected/requirements.txt::### Constraints",
        F + "clean/expected/requirements.txt::Sell goods to shoppers",
        F + "clean/expected/requirements.txt::Excludes: Gift wrapping",
        F + "clean/expected/requirements.txt::Pay without creating an account",
        F + "clean/expected/requirements.txt::show <a few words of a line>",
        F + "clean/cases::dependents-phrase",
        F + "clean/expected/dependents-phrase.txt::## Dependents of requirements.fast",
        F + "clean/cases::show-excludes-phrase",
        F + "clean/expected/show-excludes-phrase.txt::## requirements.buying",
    ),
)
requirements_by_topic = Criterion(
    summary="When they do not fit one node, the check fails until topics hold them all, and `requirements` lists the topics by short name, each with when to read it.",
    of=one_command,
    text=(
        "`requirements <topic>` prints all the topic holds in full, accepts its short name, and one requirement may stand in several topics, wherever a change would need it.",
        "Two topics that would share a short name keep distinct names the command accepts.",
        "A requirement or constraint that no topic holds fails the check, so the topics together leave nothing out.",
    ),
    tests=(
        F + "topics/cases::requirements",
        F
        + "topics/expected/requirements.txt::## Requirements, open each with `python -m knowledge requirements <topic>`",
        F + "topics/expected/requirements.txt::- shopping:",
        F + "topics/expected/requirements.txt::- extra_topics.shared:",
        F + "topics/expected/requirements.txt::- topics.shared:",
        F + "topics/cases::requirements-topic",
        F + "topics/expected/requirements-topic.txt::## shopping:",
        F + "topics/expected/requirements-topic.txt::### Constraints",
        F + "topics/expected/requirements-topic.txt::Excludes: Gift wrapping",
        F + "topics/expected/requirements-topic.txt::Pay without creating an account",
        F + "topics/cases::requirements-shared",
        F + "topics/expected/requirements-shared.txt::## topics.shared:",
        F + "topics/cases::requirements-checks",
        F + "topics/expected/requirements-checks.txt::## checks:",
        F + "topics/expected/requirements-checks.txt::### Stories",
        F + "topics/expected/requirements-checks.txt::### Criteria",
        F + "topics/expected/requirements-checks.txt::Pay without creating an account",
        F + "topics/cases::check 0 check",
        F + "topics/expected/check.txt::clean",
        F + "topics-bad/cases::check 1 check",
        F + "topics-bad/expected/check.txt::no topic holds it",
        F + "topics-bad/expected/check.txt::requirements node: 1 over 6000 characters",
    ),
)
requirements_announced = Criterion(
    summary="The briefing says to read, before designing a change, the requirements of every topic it touches, and lists the topics by short name with when to read each.",
    of=one_command,
    tests=(
        F + "topics/cases::briefing",
        F + "topics/expected/briefing.txt::## Requirements",
        F
        + "topics/expected/briefing.txt::Before designing a change, read `python -m knowledge requirements <topic>` for every topic it touches:",
        F
        + "topics/expected/briefing.txt::- shopping: What a shopper buys and pays for",
        F + "clean/cases::briefing",
        F
        + "clean/expected/briefing.txt::Before designing a change, read `python -m knowledge requirements` for what binds it.",
    ),
)
health_first = Criterion(
    summary="An agent's first reply in a project opens with the briefing's health line.",
    of=one_command,
    manual="Read a fresh session's first reply in a project that has a briefing.",
)
no_briefing = Story(
    summary="A project without a briefing surfaces the risk without blocking routine tasks",
    of=briefing,
    user=users.user,
    situation=users.session_start,
    want="In a project with no briefing, routine tasks done while making the lack of defense visible, recommending a briefing for maintained projects, and stopping before broad blind edits.",
    so_that="I see how exposed the project is and can order a briefing without being held up on small tasks.",
)
locating_reported = Criterion(
    summary="In a project with no briefing, the first reply states the lack of defense, maintained projects get locating cost and a briefing recommendation, and broad blind edits pause first.",
    of=no_briefing,
    manual="Give a session a task in a maintained project with no briefing and check its first reply, report, and behaviour before broad edits.",
)
build = Story(
    summary="A briefing built by design, not by copying",
    of=briefing,
    user=users.user,
    situation=users.migration,
    want="Building a briefing to start from a design I confirm: the architecture modules, repository placement and governance rules, knowledge-maintenance standards, and first area.",
    so_that="What every later session reads is decided with me, before objects are generated.",
)
shape_shown = Criterion(
    summary="Before writing any object, the agent shows the user the architecture modules, placement and repository rules, knowledge-maintenance standards and first area to migrate.",
    of=build,
    manual="Order a briefing built and read the agent's proposal before its first write.",
)
led_by_guides = Story(
    summary="What is built for an agent is reached through a guide",
    of=briefing,
    user=users.user,
    situation=users.knowledge_change,
    want="Whatever is built for an agent to be reachable by a fresh session through a guide.",
    so_that="A capability an agent cannot remember is not lost to every later session.",
)
unguided_fails = Criterion(
    summary="An agent's story that no guide or page serves, itself or through a criterion, fails the check.",
    of=led_by_guides,
    tests=(F + "traceability/expected/check.txt::no guide serves it",),
)
guides_listed = Criterion(
    summary="The briefing lists for every agent with stories the guides and pages that serve them, labeling each agent by its short name, so a fresh session picks the right one.",
    of=led_by_guides,
    tests=(
        F + "guides/expected/briefing.txt::## Agent guides",
        F + "clean/expected/briefing.txt::## Agent guides",
        F + "clean/expected/briefing.txt::- assistant: `AGENTS.md`",
    ),
)
