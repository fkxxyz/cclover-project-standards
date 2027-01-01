from .._meta import ROOT, Concept, HelpCommand, Module
from ..requirements import facts, product
from ..requirements.features import engineering, governance, knowledge_system
from . import constraints, decisions, strategies


class Part(Module):
    """A part of the skill, owning the tracked paths it lists."""

    paths: tuple

    def check(self):
        return [
            f"path does not exist: {p}" for p in self.paths if not (ROOT / p).exists()
        ]

    def owns(self, path: str) -> int:
        return max(
            (len(p) for p in self.paths if path == p or path.startswith(p + "/")),
            default=0,
        )


class Layer(Part):
    """A layer of the meta-code: its files import only their own layer and the layers it depends on."""


one_moment_per_guide = Concept(
    summary="A guide serves one moment of a task",
    rule="A guide holds all its moment reads, says which moment that is, runs in the order the task meets its steps, and no moment has a second guide.",
    because=(facts.context_cost, strategies.routed_guidance),
    why="A second moment is read in full for nothing, and a second guide hides that one moment has outgrown what a reader takes in.",
)

meta = Part(
    summary="The meta-code every project copies: the base classes, the elements, the runner, and the fixtures that define its behaviour.",
    paths=("meta",),
    because=(
        decisions.language_objects,
        decisions.one_sentence,
        strategies.checked_knowledge,
        decisions.layered_meta,
    ),
    satisfies=(knowledge_system.briefing, knowledge_system.objects),
)

core = Layer(
    summary="The state of one run, project file scanning, what a code file imports, the object model, and the elements that guides are written in.",
    paths=("meta/python/_meta/core", "meta/typescript/_meta/core"),
    parent=meta,
    because=(
        decisions.one_ambient_run,
        decisions.behaviour_on_the_class,
        decisions.language_objects,
        decisions.identity_is_binding,
        decisions.lazy_references,
        decisions.elements_are_values,
        decisions.code_in_its_language,
        decisions.node_limit,
        decisions.erasable_typescript_schema,
        decisions.used_from_declared_entries,
    ),
)
schema = Layer(
    summary="The built-in classes and the needs every project carries: their fields, how each checks and renders itself, and which relations join them.",
    paths=("meta/python/_meta/schema", "meta/typescript/_meta/schema"),
    parent=meta,
    depends_on=(core,),
    because=(
        decisions.behaviour_on_the_class,
        decisions.agent_as_intermediary,
        decisions.builders_are_qualities_not_roles,
        decisions.tests_on_claims_only,
        decisions.derived_status,
        decisions.requirements_ground,
        decisions.needs_carried_with_meta,
        decisions.binding_and_show,
        decisions.document_fails_until_its_reason_is_its_own,
        decisions.three_pillar_governance,
        decisions.commands_are_objects,
        decisions.module_guides_on_modules,
    ),
    satisfies=(
        knowledge_system.all_objects,
        knowledge_system.arc42,
        knowledge_system.connected,
        knowledge_system.intermediary_agents,
        knowledge_system.needs_below,
        knowledge_system.repository_governance,
    ),
)
rules = Layer(
    summary="The built-in whole-project rules: size limits and their whitelists, and coverage of documents, tests, paths and code.",
    paths=("meta/python/_meta/rules", "meta/typescript/_meta/rules"),
    parent=meta,
    depends_on=(core, schema),
    because=(
        decisions.reasoned_whitelist,
        decisions.lightweight_test_guard,
        decisions.stale_prose_is_caught_lightly,
        decisions.default_document_guard,
        decisions.module_guides_on_modules,
    ),
    satisfies=(
        engineering.bounded_structure,
        engineering.anchored_tests,
        knowledge_system.repository_governance,
    ),
)
graph = Layer(
    summary="The graph of a package's objects: their names, references and home modules, the queries over them, and which code files their entries reach.",
    paths=("meta/python/_meta/graph.py", "meta/typescript/_meta/graph.ts"),
    parent=meta,
    depends_on=(core, schema),
    because=(
        decisions.identity_is_binding,
        decisions.walked_references,
        decisions.lazy_references,
        decisions.home_area,
    ),
)
views = Layer(
    summary="What the query commands print from the graph.",
    paths=("meta/python/_meta/views", "meta/typescript/_meta/views"),
    parent=meta,
    depends_on=(core, schema, graph),
    because=(
        decisions.binding_and_show,
        decisions.warnings_listed,
        decisions.node_limit,
        decisions.module_guides_on_modules,
    ),
    satisfies=(
        knowledge_system.one_command,
        knowledge_system.module_guides,
        product.briefing_read_whole,
    ),
)
checks = Layer(
    summary="What fails or warns across the whole graph, beyond what each object checks about itself.",
    paths=("meta/python/_meta/checks", "meta/typescript/_meta/checks"),
    parent=meta,
    depends_on=(core, schema, rules, graph, views),
    because=(
        decisions.rollup,
        decisions.a_reason_is_one_dimension,
        decisions.object_warnings,
        decisions.warnings_listed,
        decisions.default_document_guard,
        decisions.three_pillar_governance,
        decisions.requirements_ground,
        decisions.why_where_it_surprises,
        decisions.module_guides_on_modules,
    ),
    satisfies=(
        knowledge_system.collected,
        knowledge_system.extensible_warnings,
        knowledge_system.led_by_guides,
        knowledge_system.traced,
        product.fast_briefing,
    ),
)
runner = Layer(
    summary="The commands, loading a project's package, and the names a project imports.",
    paths=(
        "meta/python/_meta/cli.py",
        "meta/python/_meta/__init__.py",
        "meta/typescript/_meta/cli.ts",
        "meta/typescript/_meta/index.ts",
    ),
    # the surfaces a copy of the meta-code is imported through, which no file here imports
    entries=("meta/python/_meta/__init__.py", "meta/typescript/_meta/index.ts"),
    parent=meta,
    depends_on=(core, schema, rules, graph, views, checks),
    because=(decisions.commands_beside_code, decisions.public_surface),
)
tools = Part(
    summary="The fixtures that define the meta-code's behaviour, the runner that compares each implementation with them, and the updater that copies the meta-code into projects.",
    paths=(),
    parent=meta,
    depends_on=(runner,),
    because=(decisions.fixtures_define, decisions.plain_overwrite),
)
fixtures = Part(
    summary="Small knowledge packages, each with the output every language's copy must print.",
    paths=("meta/fixtures",),
    entries=("meta/fixtures/**",),  # meta/test loads them by path
    parent=tools,
    because=(decisions.fixtures_define,),
)
test_runner = Part(
    summary="Runs every implementation on all or selected fixtures and cases and compares output byte for byte with the expected files.",
    paths=("meta/test",),
    parent=tools,
    depends_on=(runner, fixtures),
    text=(
        "Pass `[--lang python|typescript]` and `<fixture>` or `<fixture>/<case>` to run only affected checks; an unmatched selector fails rather than passing zero cases.",
        "`meta/test --write` records the current Python output, so read its diff: the expected files define the behaviour.",
    ),
)
meta_test = HelpCommand(
    summary="Compares each implementation's output on the fixtures with the expected files.",
    of=test_runner,
    line="meta/test [--write] [--lang <language>] [<fixture>[/<case>]...]",
)
updater = Part(
    summary="Copies the current meta-code in each project's language into the projects named, runs their check, and says what changed.",
    paths=("meta/update",),
    parent=tools,
    depends_on=(runner,),
    because=(decisions.plain_overwrite,),
    satisfies=(knowledge_system.own_language, knowledge_system.green_after_update),
)

meta_update = HelpCommand(
    summary="Copies the meta-code into projects and runs their check.",
    of=updater,
    line="meta/update <project-root>...",
)

guides = Part(
    summary="The guidance for each moment of a task, kept as guide objects printed by command.",
    paths=("knowledge/guides",),
    depends_on=(meta,),
    because=(
        decisions.files_for_readers_without_commands,
        decisions.record_before_acting_only,
        one_moment_per_guide,
        strategies.routed_guidance,
    ),
    satisfies=(
        engineering.design_first,
        engineering.what_apart_from_how,
        engineering.fast_checks,
        engineering.anchored_tests,
        engineering.fixed_at_cause,
        engineering.incremental,
        engineering.reversible_before_run,
        engineering.others_work,
        engineering.usable,
        governance.affected,
        governance.capture,
        governance.debts_reported,
        governance.environment,
        knowledge_system.build,
        product.fast_gate,
    ),
)

router = Part(
    summary="The skill's entry: when it loads, the agent's stance toward a project, the briefing as the first act, and the routes to the guides.",
    paths=("SKILL.md", "knowledge/skill.py"),
    depends_on=(guides,),
    because=(constraints.installed_by_name, decisions.record_before_acting_only),
    satisfies=(
        governance.always_loaded,
        governance.judgment,
        governance.stop_for_control,
        governance.skipped_shows,
        governance.capture,
        knowledge_system.no_briefing,
        product.briefing_read_whole,
    ),
)

front_page = Part(
    summary="The public repository's front page, for a reader with no agent session, rendered from its page object.",
    paths=("README.md", "knowledge/readme.py"),
    depends_on=(guides,),
    because=(decisions.files_for_readers_without_commands,),
    satisfies=(governance.public,),
)

knowledge = Part(
    summary="This project's own knowledge objects, the AGENTS.md rendered from them, the repository's ignore list, and its pre-commit hook.",
    paths=("knowledge", "AGENTS.md", ".gitignore", ".githooks", "pyrightconfig.json"),
    depends_on=(meta,),
    satisfies=(governance.self_applied,),
)
