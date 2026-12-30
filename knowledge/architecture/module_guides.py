"""Developer guide sections attached to the large modules of this repository."""

from .._meta import Point, Section, Source, Step
from . import modules

meta_flow = Section(
    summary="How the meta-code runs",
    of=modules.meta,
    items=(
        Step(
            "Load the project's knowledge package into a Graph.",
            how="The CLI imports every submodule under `knowledge/`, binds module-level objects to names, and activates the graph.",
            see=Source("meta/python/_meta/cli.py", symbol="load"),
        ),
        Step(
            "Build object edges, file ownership and entry reachability.",
            how="`Graph` walks object fields and elements, maps files via `Module.owns`, and traces imports from declared entries.",
            see=Source("meta/python/_meta/graph.py", symbol="Graph"),
        ),
        Step(
            "Evaluate checks and render views within the node limit.",
            how="`evaluate` runs shape, reason, object, completeness and node-size checks, and views format the briefing and queries.",
            see=(
                Source("meta/python/_meta/checks/evaluate.py", symbol="evaluate"),
                Source("meta/python/_meta/views/areas.py", symbol="area_lines"),
            ),
        ),
    ),
)

meta_map = Section(
    summary="Code map",
    of=modules.meta,
    items=(
        Source(
            "meta/python/_meta/core/",
            "Ambient run state, file scanning, import tracing, object model and guide elements",
        ),
        Source(
            "meta/python/_meta/schema/",
            "Built-in knowledge classes, relations, document composition and control qualities",
        ),
        Source(
            "meta/python/_meta/rules/",
            "Built-in coverage rules, size limits and Decision-backed whitelist checks",
        ),
        Source(
            "meta/python/_meta/views/",
            "Formatters for the briefing, module areas, queries, inspection and failures",
        ),
        Source(
            "meta/python/_meta/checks/",
            "Whole-graph checks for shape, claims, commands, completeness and node limits",
        ),
        Source(
            "meta/typescript/_meta/",
            "TypeScript mirror kept byte-for-byte identical in behaviour to Python",
        ),
        Source(
            "meta/tsconfig.json",
            "TypeScript check configuration covering the meta-code and project-like fixtures",
        ),
    ),
)

meta_pitfalls = Section(
    summary="Parity and layering pitfalls",
    of=modules.meta,
    opens="you add a class, element, rule, or command in meta-code",
    items=(
        Point(
            "Keep Python and TypeScript mirrors in lockstep and export new symbols from both surfaces.",
            why="Fixtures compare both languages byte for byte, and missing exports fail project-like TypeScript checks.",
            see=(
                Source("meta/python/_meta/__init__.py"),
                Source("meta/typescript/_meta/index.ts"),
            ),
        ),
        Point(
            "Respect downward relative imports across layers and extend `LoadedGraph` when lower layers need a Graph method.",
            why="Layering rules reject upward imports from `schema` or `rules` into `graph`.",
            see=(
                Source("meta/python/_meta/core/runtime.py", symbol="LoadedGraph"),
                Source("meta/typescript/_meta/core/runtime.ts", symbol="LoadedGraph"),
            ),
        ),
        Point(
            "Copy `meta/python/_meta/` into `knowledge/_meta/` after changing Python meta-code.",
            why="`CopyIsCurrent` fails when this repository's own copy lags behind `meta/python/_meta/`.",
        ),
    ),
)

tools_guide = Section(
    summary="How verification and project updates run",
    of=modules.tools,
    items=(
        Source(
            "meta/test",
            "Runs Python and TypeScript implementations on selected fixtures and compares stdout byte for byte",
        ),
        Source(
            "meta/update",
            "Copies the matching language meta-code into target projects and runs their check",
        ),
        Source(
            "meta/fixtures/",
            "Dual-language fixture packages whose expected files define meta-code behaviour",
        ),
    ),
)

fixtures_guide = Section(
    summary="Fixture structure and rules",
    of=modules.fixtures,
    items=(
        Point(
            "Every fixture case must be referenced by a verifiable claim object in `knowledge/`.",
            why="Unreferenced cases or orphaned expected files fail `EveryFixtureCaseIsReferenced`.",
        ),
        Source(
            "meta/fixtures/clean/",
            "Baseline valid project covering queries, types, briefing, requirements and governance",
        ),
        Source(
            "meta/fixtures/limits/",
            "File line limits, directory entry limits, soft warnings and Decision whitelists",
        ),
        Source(
            "meta/fixtures/module_guides/",
            "Module guide sections, Source verification, scenarios and EveryLargeModuleHasGuide",
        ),
    ),
)

knowledge_guide = Section(
    summary="Repository knowledge layout",
    of=modules.knowledge,
    items=(
        Source(
            "knowledge/__init__.py",
            "Project configuration (`Project` name and settings)",
            symbol="project",
        ),
        Source(
            "knowledge/requirements/",
            "Product goals, qualities, users, situations, features, stories, criteria and topics",
        ),
        Source(
            "knowledge/architecture/",
            "Modules, module guides, decisions, strategies, constraints, context, debts and terms",
        ),
        Source(
            "knowledge/governance/",
            "Standards, placements, automated rules, layering check and rendered AGENTS.md",
        ),
        Source(
            ".githooks/pre-commit",
            "Commit gate running knowledge check, black, ruff, basedpyright and tsc",
        ),
    ),
)
