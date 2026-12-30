"""Every agent-facing node the graph prints must fit NODE_LIMIT characters. The check walks the same specs the commands print,
and fails once per kind of node, with how many are over and the three worst with their sizes and commands.
"""

from ..core.files import project_files
from ..core.model import Relation, classes
from ..core.runtime import NODE_LIMIT, Project, runner_command
from ..graph import Graph
from ..core.element import Element
from ..schema.architecture import Topic
from ..schema.documents import (
    Guide,
    compose,
    guide_name,
    section_numbers,
    sections_of,
    unprintable,
)
from ..schema.governance import GovernanceKind
from ..schema.requirements import Feature, Situation, Story
from ..views import areas, queries
from ..views.inspect import (
    RELATIONS,
    describe_types,
    show_field,
    show_view,
    type_groups,
)
from ..views.tree import node as tree_node


def _walk(kind: str, spec, prefix: str = ""):
    """(kind, command, text) of a listing node, and of each group it folds into beneath it."""
    heading, entries, command = spec
    lines, groups = tree_node(heading, entries, command, prefix)
    yield kind, f"{command} {prefix}".rstrip(), "\n".join(lines)
    for child in groups:
        yield from _walk(kind, spec, child)


def _module_nodes(graph: Graph):
    cmd = runner_command()
    for area in graph.modules:
        name = graph.name_of[area]
        node = areas.node_of(graph, area)
        yield "module", f"{cmd} area {name}", "\n".join(node.lines())
        if sections_of(area) and not unprintable(area):
            yield "module", f"{cmd} area {name} guide", "\n".join(
                areas.module_guide_lines(graph, area)
            )
            for section, number in section_numbers(area).items():
                if section.opens:
                    yield "module", f"{cmd} area {name} guide.{number}", "\n".join(
                        areas.module_guide_lines(graph, area, number)
                    )
        for number in node.numbers():
            yield "module", f"{cmd} area {name} {number}", "\n".join(
                areas.child_lines(node, number)
            )
        for cls in sorted(
            {type(o) for o in graph.members(area)}, key=lambda c: c.__name__
        ):
            yield from _walk("listing", areas.class_spec(graph, cls, area))


def _where_nodes(graph: Graph):
    cmd = runner_command()
    for path in project_files():
        if graph.owner(path) is None:
            continue
        _, matched, _ = areas.where_parts(graph, path)
        yield "where", f"{cmd} where {path}", "\n".join(areas.where_lines(graph, path))
        for rule in matched:
            name = graph.name_of[rule]
            lines, folded = show_view(graph, rule)
            yield "show", f"{cmd} show {name}", "\n".join(lines)
            for field in folded:
                yield "show", f"{cmd} show {name} {field}", "\n".join(
                    show_field(graph, rule, field)
                )


def _listing_nodes(graph: Graph):
    for cls in sorted(classes(), key=lambda c: c.__name__):
        if any(isinstance(o, cls) for o in graph.objs):
            yield from _walk("listing", queries.class_spec(graph, cls))
    for cls in sorted(
        {type(o) for o in graph.system_members()}, key=lambda c: c.__name__
    ):
        yield from _walk("listing", areas.class_spec(graph, cls))


def _requirement_nodes(graph: Graph):
    cmd = runner_command()
    yield "requirements", f"{cmd} requirements", "\n".join(
        queries.requirements_listing(graph)
    )
    for obj in graph.objs:
        if isinstance(obj, Topic):
            yield "requirements", f"{cmd} requirements {graph.name_of[obj]}", "\n".join(
                queries.topic_lines(graph, obj)
            )
        elif isinstance(obj, Feature):
            yield from _walk("requirements", queries.feature_spec(graph, obj))
        elif isinstance(obj, Situation):
            yield from _walk("requirements", queries.situation_spec(graph, obj))
        elif isinstance(obj, Story):
            yield "requirements", f"{cmd} requirements {graph.name_of[obj]}", "\n".join(
                queries.story_lines(graph, obj)
            )


def _type_nodes():
    cmd = runner_command()
    yield "types", f"{cmd} types", describe_types()
    for group in sorted([*type_groups(), RELATIONS]):
        yield "types", f"{cmd} types {group}", describe_types(group)
    for cls in sorted(classes(), key=lambda c: c.__name__):
        yield "types", f"{cmd} types {cls.__name__}", describe_types(cls.__name__)
    for element in sorted(classes(Element), key=lambda c: c.__name__):
        yield "types", f"{cmd} types {element.__name__}", describe_types(
            element.__name__
        )
    for relation in Relation:
        yield "types", f"{cmd} types {relation.name.lower()}", describe_types(
            relation.name.lower()
        )


def _governance_nodes(graph: Graph, project: Project):
    for kind in [None, *GovernanceKind]:
        yield from _walk("governance", queries.governance_spec(graph, project, kind))


def _graph_nodes(graph: Graph):
    for obj in graph.objs:
        if graph.inn[obj]:
            yield from _walk("chain", queries.chain_spec(graph, obj))


def _guide_nodes(graph: Graph):
    cmd = runner_command()
    for guide in graph.objs:
        if not isinstance(guide, Guide) or unprintable(guide):
            continue  # an unprintable guide is failed by its own check, and has no node to measure
        name = guide_name(guide)
        yield "guide", f"{cmd} guide {name}", compose(guide)
        for section, number in section_numbers(guide).items():
            if section.opens:
                yield "guide", f"{cmd} guide {name} {number}", compose(guide, number)


def node_nodes(graph: Graph, project: Project):
    """(kind, command, text) of every measured node. The briefing is measured with its health, by `evaluate`."""
    yield from _module_nodes(graph)
    yield from _where_nodes(graph)
    yield from _listing_nodes(graph)
    yield from _requirement_nodes(graph)
    yield from _type_nodes()
    yield from _governance_nodes(graph, project)
    yield from _graph_nodes(graph)
    yield from _guide_nodes(graph)


def node_problems(graph: Graph, project: Project) -> list[tuple[str, str]]:
    """One failure per kind of node over NODE_LIMIT: how many are over, and the three largest with sizes and commands."""
    over: dict = {}
    for kind, command, text in node_nodes(graph, project):
        if len(text) > NODE_LIMIT:
            over.setdefault(kind, {})[command] = len(text)
    found = []
    cmd = runner_command()
    for kind in sorted(over):
        worst = sorted(over[kind].items(), key=lambda item: (-item[1], item[0]))[:3]
        listed = ", ".join(f"`{command}` ({size})" for command, size in worst)
        found.append(
            (
                f"{kind} node",
                f"{len(over[kind])} over {NODE_LIMIT} characters; worst: {listed}; "
                f"run `{cmd} guide over_limit`",
            )
        )
    return found
