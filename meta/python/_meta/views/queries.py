"""The listings of requirements, governance, class objects and what rests on an object, each a node of the tree.

Each listing is a spec (heading, entries, command) that `tree.node` prints for a prefix; the checks walk the same specs.
"""

from collections import deque

from ..core.runtime import NODE_LIMIT, Project, runner_command
from ..graph import Graph
from ..schema.documents import Document, Generated
from ..schema.architecture import Constraint, Topic
from ..schema.governance import GovernanceKind, Placement, Rule, Standard
from ..schema.requirements import Criterion, Feature, Goal, Quality, Situation, Story
from .needs import criteria_of, parts_of, stories_under, text, who
from .tree import node, short_names


def _count(n: int, noun: str, plural: str = "") -> str:
    return f"{n} {noun if n == 1 else plural or noun + 's'}"


def _feature_text(graph: Graph, feature: Feature) -> str:
    stories = stories_under(graph, feature)
    return (
        f"{feature.summary} ({_count(len(stories), 'story', 'stories')}, "
        f"{_count(len(criteria_of(graph, feature)), 'criterion', 'criteria')})"
    )


def _confirmed(obj) -> bool:
    """Whether an object binds a change: confirmed by the user and not carried into every project."""
    return not obj.is_carried() and not getattr(obj, "provisional", False)


def _closing() -> str:
    cmd = runner_command()
    return (
        f"`{cmd} show <a few words of a line>` opens one with its rules; "
        f"`{cmd} dependents <words>` lists what rests on it."
    )


def listed_requirements(graph: Graph) -> list:
    """The requirements and constraints the whole list prints, in name order."""
    return sorted(
        (
            o
            for o in graph.objs
            if _confirmed(o)
            and isinstance(o, (Goal, Constraint, Quality, Feature, Story))
        ),
        key=graph.name_of.__getitem__,
    )


def _direct_stories(graph: Graph, feature: Feature) -> list:
    return [
        o for o in parts_of(graph, feature) if isinstance(o, Story) and _confirmed(o)
    ]


def _sections(graph: Graph, items: list) -> list[str]:
    """The requirements grouped under short headings, each line a full sentence and no object name or count."""
    name = graph.name_of.__getitem__
    items = sorted((o for o in items if _confirmed(o)), key=name)
    goals = [o for o in items if isinstance(o, Goal)]
    constraints = [o for o in items if isinstance(o, Constraint)]
    qualities = [o for o in items if isinstance(o, Quality)]
    features = [o for o in items if isinstance(o, Feature)]
    carried = set()
    feature_lines = []
    for feature in features:
        feature_lines.append(f"- {feature.summary}")
        feature_lines += [f"  - Excludes: {e}" for e in feature.excludes]
        for story in sorted(_direct_stories(graph, feature), key=name):
            carried.add(story)
            feature_lines.append(f"  - {text(story)}")
    stories = [o for o in items if isinstance(o, Story) and o not in carried]
    criteria = [o for o in items if isinstance(o, Criterion)]
    groups = (
        ("Goals", [f"- {o.summary}" for o in goals]),
        ("Constraints", [f"- {o.summary}" for o in constraints]),
        ("Qualities", [f"- {o.summary}" for o in qualities]),
        ("Features", feature_lines),
        ("Stories", [f"- {text(o)}" for o in stories]),
        ("Criteria", [f"- {o.summary}" for o in criteria]),
    )
    out: list[str] = []
    for title, lines in groups:
        if lines:
            if out:
                out.append("")
            out += [f"### {title}", *lines]
    return out


def whole_requirements_lines(graph: Graph) -> list[str]:
    """Every requirement and constraint of the project, when it fits one node."""
    body = _sections(graph, listed_requirements(graph))
    return ["## Requirements", "", *(body or ["(none)"]), "", _closing()]


def _topics(graph: Graph) -> list:
    return sorted(
        (o for o in graph.objs if isinstance(o, Topic)),
        key=graph.name_of.__getitem__,
    )


def _topics_listing(graph: Graph) -> list[str]:
    topics = _topics(graph)
    labels = short_names(graph, topics)
    heading = (
        f"## Requirements, open each with `{runner_command()} requirements <topic>`"
    )
    entries = [f"- {labels[t]}: {t.summary}" for t in topics] or ["(none)"]
    return [heading, *entries, "", _closing()]


def requirements_listing(graph: Graph) -> list[str]:
    """What `requirements` prints with no argument: the whole list, or the topics when it does not fit."""
    whole = whole_requirements_lines(graph)
    if not _topics(graph) and len("\n".join(whole)) <= NODE_LIMIT:
        return whole
    return _topics_listing(graph)


def topic_lines(graph: Graph, topic: Topic) -> list[str]:
    """What `requirements <topic>` prints: everything the topic holds, in full."""
    held = [t for field, _, t in graph.edges[topic] if field == "holds"]
    body = _sections(graph, held)
    label = short_names(graph, _topics(graph))[topic]
    return [
        f"## {label}: {topic.summary}",
        "",
        *(body or ["(none)"]),
        "",
        _closing(),
    ]


def top_spec(graph: Graph):
    """Top-level features with their counts of stories and criteria."""
    tops = [
        (graph.name_of[f], _feature_text(graph, f))
        for f in graph.objs
        if isinstance(f, Feature) and f.parent is None
    ]
    return ["## Requirements"], tops, f"{runner_command()} requirements"


def feature_spec(graph: Graph, feature: Feature):
    """A feature's sub-features and stories, one line each, under its heading and excludes."""
    name = graph.name_of[feature]
    entries = []
    for child in parts_of(graph, feature):
        if isinstance(child, Feature):
            entries.append((graph.name_of[child], _feature_text(graph, child)))
        elif isinstance(child, Story):
            entries.append(
                (graph.name_of[child], f"{child.summary} ({who(graph, child)})")
            )
    heading = [
        f"## {name}: {feature.summary}",
        *(f"Excludes: {e}" for e in feature.excludes),
    ]
    return heading, entries, f"{runner_command()} requirements {name}"


def situation_spec(graph: Graph, situation: Situation):
    """Every story that happens in a situation."""
    name = graph.name_of[situation]
    entries = [
        (graph.name_of[s], f"{s.summary} ({who(graph, s, situation=False)})")
        for s in graph.objs
        if isinstance(s, Story) and s.situation is situation
    ]
    return (
        [f"## Requirements in {name}"],
        entries,
        f"{runner_command()} requirements {name}",
    )


def story_lines(graph: Graph, story: Story) -> list[str]:
    """A story's want and reason, its criteria with how each is verified, and the modules that satisfy it."""
    out = [
        f"## {graph.name_of[story]}: {story.summary}",
        f"Want: {story.want}",
        f"So that: {story.so_that}",
        who(graph, story),
        "",
        "### Criteria",
    ]
    out += [
        f"- {graph.name_of[c]}: {c.summary} ({c.tag()})"
        for c in criteria_of(graph, story)
    ]
    modules = [
        m
        for m in graph.inn[story]
        if any(f == "satisfies" and t is story for f, _, t in graph.edges[m])
    ]
    out += ["", "### Satisfied by"]
    out += [f"- {graph.name_of[m]}: {m.summary}" for m in modules] or ["(none)"]
    return out


def requirements_view(graph: Graph, args: list[str]) -> list[str]:
    """What `requirements [name|prefix] [prefix]` prints: the whole list or topics, one topic, feature, story or situation."""
    arg = args[0] if args else ""
    prefix = args[1] if len(args) > 1 else ""
    if not args:
        return requirements_listing(graph)
    topics = _topics(graph)
    labels = short_names(graph, topics)
    matched_topics = [t for t in topics if labels[t] == arg]
    if not matched_topics:
        matched_topics = [
            t
            for t in topics
            if graph.name_of[t] == arg or graph.name_of[t].endswith("." + arg)
        ]
    if len(matched_topics) == 1:
        return topic_lines(graph, matched_topics[0])
    if len(matched_topics) > 1:
        raise SystemExit(
            f"ambiguous topic: {arg} ({', '.join(labels[t] for t in matched_topics)})"
        )
    named = [
        o
        for o in graph.objs
        if graph.name_of[o] == arg or graph.name_of[o].endswith("." + arg)
    ]
    if not named and any(
        isinstance(f, Feature)
        and f.parent is None
        and graph.name_of[f].startswith(arg + ".")
        for f in graph.objs
    ):
        return _top_requirements(graph, arg)
    obj = graph.find(arg)
    if isinstance(obj, Topic):
        return topic_lines(graph, obj)
    if isinstance(obj, Situation):
        return node(*situation_spec(graph, obj), prefix)[0]
    if isinstance(obj, Feature):
        return node(*feature_spec(graph, obj), prefix)[0]
    if isinstance(obj, Story):
        return story_lines(graph, obj)
    raise SystemExit(f"not a requirement, topic or situation: {arg}")


def _top_requirements(graph: Graph, prefix: str) -> list[str]:
    out = node(*top_spec(graph), prefix)[0]
    loose = [c for c in graph.objs if isinstance(c, Criterion) and c.of is None]
    if loose and not prefix:
        out += ["", f"## Criteria in no story ({len(loose)})"]
        out += [f"- {graph.name_of[c]}: {c.summary} ({c.tag()})" for c in loose]
    return out


def governance_spec(
    graph: Graph, project: Project, kind: "GovernanceKind | None" = None
):
    entries = []
    for o in graph.objs:
        name = graph.name_of[o]
        if isinstance(o, Standard) and (kind is None or o.kind is kind):
            entries.append((name, o.summary))
        elif isinstance(o, Placement) and (
            kind is None or kind is GovernanceKind.LAYOUT
        ):
            entries.append((name, o.summary))
        elif isinstance(o, Rule) and (kind is None or o.governance_kind() is kind):
            entries.append((name, o.summary))
        elif isinstance(o, (Generated, Document)) and kind is None:
            entries.append((name, f"[{o.path}] {o.summary}"))
    title = f"# {project.name}: governance" + (f" ({kind.value})" if kind else "")
    command = f"{runner_command()} governance" + (f" {kind.value}" if kind else "")
    return [title], entries, command


def class_spec(graph: Graph, cls: type):
    entries = [(graph.name_of[o], o.summary) for o in graph.objs if isinstance(o, cls)]
    return [f"## {cls.__name__}"], entries, f"{runner_command()} list {cls.__name__}"


def class_listing(graph: Graph, cls: type, prefix: str = "") -> list[str]:
    return node(*class_spec(graph, cls), prefix)[0]


def chain_spec(graph: Graph, start):
    """What rests directly on `start`, each with the fields that hold the reference and how many rest on it."""
    entries = []
    for dep in graph.inn[start]:
        fields = ",".join(
            dict.fromkeys(k for k, _, t in graph.edges[dep] if t is start)
        )
        entries.append(
            (
                graph.name_of[dep],
                f"{dep.summary} (via {fields}; {len(graph.inn[dep])} rest on it)",
            )
        )
    name = graph.name_of[start]
    return [f"## {name}: {start.summary}"], entries, f"{runner_command()} chain {name}"


def dependents_spec(graph: Graph, start):
    """Everything resting on `start`, directly or not, each with its distance."""
    seen, queue = {start}, deque([(start, 0)])
    entries = []
    while queue:
        obj, distance = queue.popleft()
        for dep in sorted(graph.inn[obj], key=graph.name_of.__getitem__):
            if dep not in seen:
                seen.add(dep)
                queue.append((dep, distance + 1))
                entries.append(
                    (graph.name_of[dep], f"{dep.summary} (distance {distance + 1})")
                )
    name = graph.name_of[start]
    return (
        [f"## Dependents of {name}"],
        entries,
        f"{runner_command()} dependents {name}",
    )
