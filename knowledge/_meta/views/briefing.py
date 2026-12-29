"""The first layer of the briefing and its health block."""

from ..core.runtime import Overrun, Project
from ..graph import Graph
from ..schema.architecture import Topic
from ..schema.documents import Guide, guide_name
from ..schema.governance import Standard
from ..schema.requirements import Goal, Story
from .areas import NAMELESS
from .tree import accepted_name, short_names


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
        sentences = (
            obj.prose() if isinstance(obj, Standard) else [obj.summary, *obj.prose()]
        )
        out += ["", *[p for p in sentences if p.strip()]]
    members: dict = {}
    for obj in graph.objs:
        for area in graph.areas(obj):
            members.setdefault(area, []).append(obj)
    system = graph.system_members()
    out += ["", "## Areas"]
    out += [
        f"- {accepted_name(graph, a)}: {a.summary}"
        for a, _ in sorted(members.items(), key=lambda kv: graph.name_of[kv[0]])
    ]
    if system:
        out.append(f"- {NAMELESS}: architectural objects that touch no module")
    cmd = project.command
    out += _agent_guides(graph, cmd)
    out += _requirements_topics(graph, cmd)
    out += [
        "",
        "## Ask further",
        f"- `{cmd} where <path>`: the module owning a file and its rules; `{cmd} area <module>`: a module's requirements and objects",
        f"- `{cmd} show <name>`: one object in full; `{cmd} dependents <name>`: what rests on it",
        f"- `{cmd} help`: every command",
    ]
    return "\n".join(out)


def _agent_guides(graph: Graph, cmd: str) -> list[str]:
    """For each agent with stories, the names of the guides and pages a fresh session of it reads."""
    led: dict = {}
    for story in graph.objs:
        if isinstance(story, Story):
            for field, _, agent in graph.edges[story]:
                if field == "agent":
                    led.setdefault(agent, set()).update(graph.guides_of(story))
    out = []
    agents = sorted(led, key=graph.name_of.__getitem__)
    labels = short_names(graph, agents)
    for agent in agents:
        names = [
            guide_name(g) if isinstance(g, Guide) else g.path
            for g in sorted(led[agent], key=graph.name_of.__getitem__)
        ]
        if names:
            out.append(f"- {labels[agent]}: {', '.join(f'`{n}`' for n in names)}")
    how = f"Open a name after a colon with `{cmd} guide <name>`; a path is a file to read."
    return ["", "## Agent guides", how, *out] if out else []


def _requirements_topics(graph: Graph, cmd: str) -> list[str]:
    """The short section naming the requirements to read before designing a change."""
    topics = sorted(
        (o for o in graph.objs if isinstance(o, Topic)),
        key=graph.name_of.__getitem__,
    )
    if not topics:
        return [
            "",
            "## Requirements",
            f"Before designing a change, read `{cmd} requirements` for what binds it.",
        ]
    labels = short_names(graph, topics)
    return [
        "",
        "## Requirements",
        f"Before designing a change, read `{cmd} requirements <topic>` for every topic it touches:",
        *[f"- {labels[t]}: {t.summary}" for t in topics],
    ]


def health(graph: Graph, found, warned, cmd: str) -> str:
    """One line with the failing and warning counts and the command that lists them. A check cut off at its time limit is
    counted apart, because it may have found nothing or a hundred failures.
    """
    cut = sum(isinstance(problem, Overrun) for _, problem in found)
    parts = []
    if len(found) > cut:
        parts.append(f"{len(found) - cut} failing")
    if warned:
        noun = "warning" if len(warned) == 1 else "warnings"
        parts.append(f"{len(warned)} {noun}")
    if cut:
        noun = "check" if cut == 1 else "checks"
        parts.append(
            f"{cut} {noun} did not finish in time, so the counts are incomplete"
        )
        return f"{', '.join(parts)}: `{cmd} check` runs every check to the end"
    if not parts:
        return "clean"
    return f"{', '.join(parts)}: `{cmd} check` lists them"


def briefing_text(graph: Graph, layer: str, found, warned, cmd: str) -> str:
    """What `python -m knowledge` prints: the first layer and its health block."""
    return f"{layer}\n\n## Health\n{health(graph, found, warned, cmd)}"
