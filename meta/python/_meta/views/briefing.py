"""The first layer of the briefing and its health line."""

from ..core.model import classes
from ..core.runtime import Project
from ..graph import Graph
from ..schema.documents import GOVERNANCE_CLASSES, Guide, guide_name
from ..schema.requirements import Criterion, Feature, Goal, Story
from .areas import NAMELESS


def first_layer(graph: Graph, project: Project) -> str:
    out = [f"# {project.name}: briefing"]
    full = sorted(
        (o for o in graph.objs if o.full),
        key=lambda o: (not isinstance(o, Goal), type(o).__name__, graph.name_of[o]),
    )
    shown = None
    for obj in full:
        if type(obj) is not shown:
            shown = type(obj)
            out += ["", f"## {shown.__name__}"]
        out += ["", f"### {graph.name_of[obj]}", obj.summary] + [
            p for p in obj.prose() if p.strip()
        ]
    kinds = sum("question" in vars(c) for c in classes())
    members: dict = {}
    for obj in graph.objs:
        for area in graph.areas(obj):
            members.setdefault(area, []).append(obj)
    system = graph.system_members()
    out += ["", "## Areas"]
    out += [
        f"- {graph.name_of[a]} ({len(m)}): {a.summary}"
        for a, m in sorted(members.items(), key=lambda kv: graph.name_of[kv[0]])
    ]
    if system:
        out.append(
            f"- {NAMELESS} ({len(system)}): architectural objects that touch no module"
        )
    cmd = project.command
    out += _agent_guides(graph, cmd)
    out += [
        "",
        "## Ask further",
        f"- a file or a symptom in hand: `{cmd} where <path>` names the module that owns the file and what binds a change to it, each rule and rejected option in full",
        f"- a module name: `{cmd} area <module>`",
        f"- an object name: `{cmd} show <name>` prints every field and relation of one object in full",
        f"- every object of a class: `{cmd} list <Class>`",
        f"- what rests on a premise: `{cmd} chain <name> [depth]` (a tree), or `dependents <name>` (flat, with distance)",
        f"- `help` describes every command; `check` runs every check; `types` lists the {kinds} classes of object, each with its question, its object count and its fields",
    ]
    if any(isinstance(o, (Feature, Story, Criterion)) for o in graph.objs):
        out.insert(
            -1,
            f"- what the product must do: `{cmd} requirements [situation]` prints features, stories and criteria, each with how it is verified",
        )
    if any(isinstance(o, GOVERNANCE_CLASSES) for o in graph.objs):
        out.insert(
            -1,
            f"- how this repository and its knowledge are governed: `{cmd} governance [kind]` prints standards, placements, rules and managed files",
        )
    out.insert(
        -1,
        f"- what to do at one moment of a task: `{cmd} guide <name>` reads the standards skill's guides (`coding` before you design or change code or recommend a change to an interface, `defects` when behaviour differs from what is expected, `reporting` before you report) and this project's own, which `list Guide` names",
    )
    return "\n".join(out)


def _agent_guides(graph: Graph, cmd: str) -> list[str]:
    """For each agent with stories, what a fresh session of it reads, so it can pick the right one."""
    led: dict = {}
    for story in graph.objs:
        if isinstance(story, Story):
            for field, _, agent in graph.edges[story]:
                if field == "agent":
                    led.setdefault(agent, set()).update(graph.guides_of(story))
    out = []
    for agent in sorted(led, key=graph.name_of.__getitem__):
        if led[agent]:
            out.append(f"### {graph.name_of[agent]}")
        for g in sorted(led[agent], key=graph.name_of.__getitem__):
            read = f"{cmd} guide {guide_name(g)}" if isinstance(g, Guide) else g.path
            out.append(f"- `{read}`: {g.summary}")
    return ["", "## Agent guides", *out] if out else []


def tally(found, label: str) -> str:
    counts: dict = {}
    for subject, _ in found:
        counts[subject] = counts.get(subject, 0) + 1
    shown = [f"{s} ({n})" for s, n in sorted(counts.items())]
    more = f", +{len(shown) - 10} more" if len(shown) > 10 else ""
    return f"{len(found)} {label}: {', '.join(shown[:10])}{more}"


def health(found, warned=()) -> str:
    """Failures are counted; every warning is listed, so what waits for the user is in front of them each session."""
    if not found and not warned:
        return "clean"
    head = (
        f"{tally(found, 'failing')}. Run `check` for the details."
        if found
        else "no failures"
    )
    return "\n".join(
        [head] + [f"warning: {subject}: {note}" for subject, note in warned]
    )
