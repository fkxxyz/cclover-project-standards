from pathlib import Path

from .._meta import ROOT, Concept, Module
from ..requirements import facts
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
    rule="A guide says which moment of a task it serves and runs in the order the task meets its steps.",
    because=(facts.context_cost,),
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

_META_DECISIONS = (
    decisions.identity_is_binding,
    decisions.walked_references,
    decisions.lazy_references,
    decisions.elements_are_values,
    decisions.token_estimate,
    decisions.rollup,
    decisions.home_area,
    decisions.derived_status,
    decisions.warnings_listed,
    decisions.commands_beside_code,
    decisions.tests_on_claims_only,
    decisions.lightweight_test_guard,
    decisions.object_warnings,
    decisions.reasoned_whitelist,
    decisions.default_document_guard,
    decisions.document_warns_until_its_reason_is_its_own,
    decisions.a_reason_is_one_dimension,
    decisions.a_class_may_give_its_instances_reason,
    decisions.code_in_its_language,
    decisions.builders_are_qualities_not_roles,
    decisions.agent_as_intermediary,
    decisions.unknown_reason_element,
    decisions.binding_and_show,
    decisions.three_pillar_governance,
)

core = Layer(
    summary="The state of one run, project file scanning, the object model, and the elements that guides are written in.",
    paths=("meta/python/_meta/core",),
    parent=meta,
    because=(
        decisions.one_ambient_run,
        decisions.behaviour_on_the_class,
        decisions.language_objects,
        decisions.identity_is_binding,
        decisions.lazy_references,
        decisions.elements_are_values,
        decisions.code_in_its_language,
        decisions.token_estimate,
    ),
)
schema = Layer(
    summary="The built-in classes: their fields, how each checks and renders itself, and which relations join them.",
    paths=("meta/python/_meta/schema",),
    parent=meta,
    depends_on=(core,),
    because=(
        decisions.behaviour_on_the_class,
        decisions.agent_as_intermediary,
        decisions.builders_are_qualities_not_roles,
        decisions.tests_on_claims_only,
        decisions.derived_status,
        decisions.unknown_reason_element,
        decisions.binding_and_show,
        decisions.a_class_may_give_its_instances_reason,
        decisions.document_warns_until_its_reason_is_its_own,
        decisions.three_pillar_governance,
    ),
)
rules = Layer(
    summary="The built-in whole-project rules: size limits and their whitelists, and coverage of documents, tests and paths.",
    paths=("meta/python/_meta/rules",),
    parent=meta,
    depends_on=(core, schema),
    because=(
        decisions.reasoned_whitelist,
        decisions.size_ratchet,
        decisions.lightweight_test_guard,
        decisions.default_document_guard,
    ),
)
graph = Layer(
    summary="Loads a package's objects into a graph of names, references and home modules.",
    paths=("meta/python/_meta/graph.py",),
    parent=meta,
    depends_on=(core, schema),
    because=(decisions.identity_is_binding, decisions.walked_references, decisions.lazy_references, decisions.home_area),
)
views = Layer(
    summary="What the query commands print from the graph.",
    paths=("meta/python/_meta/views",),
    parent=meta,
    depends_on=(core, schema, graph),
    because=(decisions.binding_and_show, decisions.warnings_listed, decisions.token_estimate),
)
checks = Layer(
    summary="What fails or warns across the whole graph, beyond what each object checks about itself.",
    paths=("meta/python/_meta/checks",),
    parent=meta,
    depends_on=(core, schema, rules, graph, views),
    because=(
        decisions.rollup,
        decisions.a_reason_is_one_dimension,
        decisions.object_warnings,
        decisions.warnings_listed,
        decisions.default_document_guard,
        decisions.three_pillar_governance,
    ),
)
runner = Layer(
    summary="The commands, loading a project's package, and the names a project imports.",
    paths=("meta/python/_meta/cli.py", "meta/python/_meta/__init__.py"),
    parent=meta,
    depends_on=(core, schema, rules, graph, views, checks),
    because=(decisions.commands_beside_code, decisions.public_surface),
)
typescript = Part(
    summary="The TypeScript meta-code: the base classes, the elements, the checks, and the runner and its commands, run by Node with type stripping.",
    paths=("meta/typescript",),
    parent=meta,
    because=(*_META_DECISIONS, decisions.erasable_typescript_schema),
)
fixtures = Part(
    summary="Small knowledge packages, each with the output every language's copy must print.",
    paths=("meta/fixtures",),
    parent=meta,
    because=(decisions.fixtures_define,),
)
test_runner = Part(
    summary="Runs every implementation on all or selected fixtures and cases and compares output byte for byte with the expected files.",
    paths=("meta/test",),
    parent=meta,
    depends_on=(runner, typescript, fixtures),
    text=(
        "Pass `[--lang python|typescript]` and `<fixture>` or `<fixture>/<case>` to run only affected checks; an unmatched selector fails rather than passing zero cases.",
        "`meta/test --write` records the current Python output, so read its diff: the expected files define the behaviour.",
    ),
)
updater = Part(
    summary="Copies the current meta-code in each project's language into the projects named, runs their check, and says what changed.",
    paths=("meta/update",),
    parent=meta,
    depends_on=(runner, typescript),
    because=(decisions.plain_overwrite,),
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
        engineering.coding,
        engineering.verification,
        governance.upkeep,
        engineering.repair,
        engineering.defects,
        governance.reports,
        engineering.operations,
    ),
)

router = Part(
    summary="The skill's entry: when it loads, the agent's stance toward a project, the briefing as the first act, and the routes to the guides.",
    paths=("SKILL.md", "knowledge/skill.py"),
    depends_on=(guides,),
    because=(constraints.installed_by_name, decisions.record_before_acting_only),
    satisfies=(governance.always_loaded, governance.ownership),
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
