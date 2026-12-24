"""The software architecture: constraints, actors, strategies, modules and what else arc42 asks for."""

from pathlib import Path

from ..core.elements import Rejected
from ..core.files import missing_path
from ..core.model import (
    COMPOSITION,
    RESTS_ON,
    SATISFY,
    TRACE,
    USE,
    CodeObject,
    KnowledgeObject,
    many,
    resolve,
)
from ..core.runtime import current_graph
from .requirements import Criterion, Feature, Quality, Story


class Constraint(KnowledgeObject):
    question = "What may the design not choose freely, and why?"
    chapter = (2,)
    collect = True  # a constraint nothing rests on constrains nothing
    reasoned = "because"
    anywhere = True
    relations = {"because": RESTS_ON}
    because: tuple
    tests: tuple = ()


class Actor(CodeObject):
    question = "Who or what outside the system exchanges information with it, never those who build or maintain it?"
    chapter = (3,)
    relations = {"uses": RESTS_ON}
    uses: tuple = ()


class Strategy(KnowledgeObject):
    question = "Which fundamental approach shapes the system, and what does it rest on?"
    chapter = (4,)
    collect = True  # a strategy nothing rests on shapes nothing
    reasoned = "because"
    grounded = True
    anywhere = True
    relations = {"because": RESTS_ON}
    because: tuple


class Module(CodeObject):
    question = "What is this part of the system responsible for? (the summary)"
    chapter = (5,)
    acyclic = True  # `depends_on` cannot loop
    relations = {
        "parent": COMPOSITION,
        "depends_on": USE,
        "because": RESTS_ON,
        "satisfies": SATISFY,
    }
    parent: "Module | None" = (
        None  # the part of which this one is a part; a module without one is an area
    )
    depends_on: (
        tuple
    ) = ()  # the modules this one needs, never its own whole or its own parts
    because: tuple = ()  # the decisions that shape it and the concepts it follows
    satisfies: (
        tuple
    ) = ()  # the features, stories or qualities it is responsible for meeting; their criteria say if they are met

    def owns(self, path: str) -> int:
        """How specifically this module claims a project-relative path: 0 when it does not, otherwise a longer claim is more
        specific. A class that names paths overrides this; `where` answers with the module that claims a path most.
        """
        return 0


class Scenario(KnowledgeObject):
    question = "How do the parts interact at runtime in an important case?"
    chapter = (6,)
    reasoned = "serves"
    grounded = True
    relations = {"involves": RESTS_ON, "serves": RESTS_ON}
    involves: tuple
    serves: (
        tuple
    ) = ()  # the features, stories, criteria or qualities this runtime interaction exists for
    tests: tuple = ()

    def check(self):
        names = current_graph().name_of
        return [
            f"serves {names[t]}: a Scenario's `serves` names only a Feature, Story, Criterion or Quality"
            for t in map(resolve, many(self.serves))
            if isinstance(t, KnowledgeObject)
            and not isinstance(t, (Feature, Story, Criterion, Quality))
        ]


class Node(KnowledgeObject):
    question = "What role does a machine play when the system is deployed? (bound values stay in Environment)"
    chapter = (7,)
    relations = {"runs": RESTS_ON}
    runs: tuple = ()


class Concept(KnowledgeObject):
    question = "Which practice do many modules follow, and what does it require?"
    chapter = (8,)
    collect = True  # a rule no module follows leaves; a module follows one by naming it in `because`
    reasoned = "because"
    grounded = True
    relations = {"because": RESTS_ON}
    rule: str
    because: tuple
    tests: tuple = ()

    def prose(self):
        return [self.rule] + super().prose()

    def binding(self):
        return [self.rule]


class Decision(KnowledgeObject):
    question = "What was chosen, among which options, and because of which premises?"
    chapter = (9,)
    collect = True
    acyclic = True
    reasoned = "because"
    grounded = True
    relations = {"because": RESTS_ON, "options": TRACE}
    because: tuple
    options: tuple
    tests: tuple = ()

    def binding(self):
        rejected = [
            (
                o
                if isinstance(o, str)
                else f"{o.option} ({o.why})" if isinstance(o, Rejected) else o.summary
            )
            for o in self.options
        ]
        return [f"rejected: {'; '.join(rejected)}"] if rejected else []


class Debt(KnowledgeObject):
    question = "What known cost is carried, and when is it worth paying?"
    chapter = (11,)
    cascades = False
    relations = {"concerns": RESTS_ON}
    concerns: tuple


class Term(KnowledgeObject):
    question = "What does a word mean in this project?"
    chapter = (12,)
    anywhere = True


class Evidence(KnowledgeObject):
    question = "What measurement or finding supports a decision?"
    collect = True
    acyclic = True
    cascades = False
    material: str  # a path under the project root; the entry's own directory, named like the file, is covered with it

    def check(self):
        return missing_path(self.material)

    def covered_paths(self):
        material = Path(self.material)
        # the entry's own directory: beside `topic.md` the directory `topic/`, around `topic/README.md` that directory
        home = (
            material.parent
            if material.name == "README.md"
            else material.with_suffix("")
        )
        return (material.as_posix(), home.as_posix() + "/")


def root_of(module: Module) -> Module:
    while module.parent is not None:
        module = module.parent
    return module


def above(module: Module) -> list[Module]:
    """The modules that contain this one, nearest first."""
    out = []
    while module.parent is not None:
        module = module.parent
        out.append(module)
    return out
