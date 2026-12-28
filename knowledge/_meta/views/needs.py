"""The requirement tree as the views read it: what a feature or story is made of, what it is met by, and what a rule rests on."""

from ..core.model import REFINE, many, resolve
from ..graph import Graph
from ..schema.architecture import Module
from ..schema.requirements import Criterion, Feature, Goal, Need, Story


def text(req) -> str:
    """A requirement's line: a story's want, any other need's summary."""
    return req.want if isinstance(req, Story) else req.summary


def parts_of(graph: Graph, req) -> list:
    """What names `req` as its parent or its feature: sub-features and stories, or a story's criteria."""
    return [
        c
        for c in graph.inn[req]
        if any(f in ("parent", "of") and t is req for f, _, t in graph.edges[c])
    ]


def criteria_of(graph: Graph, req) -> list:
    """The criteria a requirement is met by: a story's own, and a feature's through its stories and sub-features."""
    if isinstance(req, Criterion):
        return [req]
    out: list = []
    for child in parts_of(graph, req):
        if isinstance(child, (Criterion, Feature, Story)):
            out += criteria_of(graph, child)
    return out


def satisfied(graph: Graph, modules: list) -> set:
    """The requirements the modules name in `satisfies`, a criterion standing for its story."""
    out: set = set()
    for m in modules:
        for field, _, target in graph.edges[m]:
            if field != "satisfies" or not isinstance(target, Need):
                continue
            story = resolve(target.of) if isinstance(target, Criterion) else None
            out.add(story if isinstance(story, Story) else target)
    return out


def _refines(graph: Graph, req) -> list:
    return [t for _, relation, t in graph.edges[req] if relation is REFINE]


def _reaches_goal(graph: Graph, need, seen: set | None = None) -> bool:
    """Whether following `refines` from `need` reaches a goal."""
    if isinstance(need, Goal):
        return True
    seen = set() if seen is None else seen
    if need in seen:
        return False
    seen.add(need)
    return any(_reaches_goal(graph, target, seen) for target in _refines(graph, need))


def parent_of(graph: Graph, req):
    """What `req` hangs under in the requirement tree: a story's feature, a feature's parent feature, or a need whose
    `refines` reaches a goal under that refined need."""
    if isinstance(req, Story):
        return resolve(req.of)
    if isinstance(req, Feature):
        return resolve(req.parent)
    for target in _refines(graph, req):
        if isinstance(target, Need) and _reaches_goal(graph, target):
            return target
    return None


def root_of(graph: Graph, req):
    """The top-level requirement `req` hangs under."""
    while (parent := parent_of(graph, req)) is not None:
        req = parent
    return req


def children_of(graph: Graph, req) -> list:
    """The requirements hanging under `req`, in the one fixed order every view numbers them by."""
    kids = [
        c for c in graph.inn[req] if isinstance(c, Need) and parent_of(graph, c) is req
    ]
    return sorted(kids, key=graph.name_of.__getitem__)


def stories_under(graph: Graph, feature: Feature) -> list:
    """Every story beneath the feature, at any depth."""
    out: list = []
    for child in children_of(graph, feature):
        if isinstance(child, Story):
            out.append(child)
        else:
            out += stories_under(graph, child)
    return out


def needs_under(graph: Graph, need: Need) -> list:
    """Every need beneath `need` through `refines`, at any depth."""
    out: list = []
    for child in children_of(graph, need):
        out.append(child)
        out += needs_under(graph, child)
    return out


def reached(graph: Graph, rule) -> list:
    """The nearest requirements a rule rests on, following `because` and `serves` through other objects; a criterion
    stands for its story."""
    found: list = []
    seen = {rule}
    queue = [rule]
    while queue:
        obj = queue.pop(0)
        for field, _, target in graph.edges[obj]:
            if field not in ("because", "serves") or target in seen:
                continue
            seen.add(target)
            if isinstance(target, Criterion):
                story = resolve(target.of)
                if story is not None and story not in found:
                    found.append(story)
            elif isinstance(target, Need):
                if target not in found:
                    found.append(target)
            else:
                queue.append(target)
    return found


def served(graph: Graph, obj) -> list:
    """The requirements the object serves: those its `because` or `serves` chain reaches, and a module's `satisfies`."""
    found = reached(graph, obj)
    if isinstance(obj, Module):
        for req in satisfied(graph, [obj]):
            if req not in found:
                found.append(req)
    return sorted(found, key=graph.name_of.__getitem__)


def who(graph: Graph, story: Story, situation: bool = True) -> str:
    """`as <who>`, with `; in <situation>` when the story names one and `situation` asks for it."""
    users = [u for u in many(story.user) if u is not None]
    agents = [a for a in many(story.agent) if a is not None]
    name = graph.name_of
    if users and agents:
        names = f"{', '.join(map(name.__getitem__, users))} or {', '.join(map(name.__getitem__, agents))}"
    elif agents:
        acts = dict.fromkeys(
            u for a in agents for u in many(a.acts_for) if u is not None
        )
        names = f"{', '.join(map(name.__getitem__, agents))} for {', '.join(map(name.__getitem__, acts))}"
    else:
        names = ", ".join(map(name.__getitem__, users))
    where = f"; in {name[story.situation]}" if situation and story.situation else ""
    return f"as {names}{where}"
