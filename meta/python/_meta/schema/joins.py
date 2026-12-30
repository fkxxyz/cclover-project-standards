"""What each relation joins."""

from ..core.model import (
    APPLIES_TO,
    COMPOSITION,
    REFINE,
    RESTS_ON,
    SATISFY,
    TRACE,
    USE,
    VERIFY,
    KnowledgeObject,
    many,
)
from .architecture import (
    Actor,
    Command,
    Concept,
    Constraint,
    Debt,
    Decision,
    Evidence,
    Module,
    Node,
    Scenario,
    Strategy,
)
from .documents import Document, Generated, Guide, Page, Section
from .governance import Placement, Rule, Standard
from .requirements import (
    Agent,
    Circumstance,
    Criterion,
    Fact,
    Feature,
    Goal,
    Need,
    Premise,
    Quality,
    Situation,
    Story,
    User,
)

# Strict by design: a pairing no project has needed fails, and the skill adds it, with a fixture, when one does.
_GROUNDS = (
    Premise,
    Decision,
    Concept,
    Constraint,
    Strategy,
    Evidence,
    Module,
    Actor,
    Debt,
)  # what can be rested on


JOINS: dict = {
    COMPOSITION: (
        (Module, Module),
        (Feature, Feature),
        (Story, Feature),
        (Criterion, Story),
        (Section, (Guide, Page, Module, Section)),
        (Command, Module),
    ),
    USE: ((Module, Module),),
    SATISFY: ((Module, (Feature, Story, Quality)),),
    VERIFY: ((Fact, Evidence),),
    APPLIES_TO: (
        (
            (Story, Circumstance, Actor, Guide, Generated, Document),
            (Situation, User, Agent),
        ),
        (Agent, User),
    ),
    REFINE: ((Quality, (Goal, Quality)),),
    RESTS_ON: (
        (
            Need,
            Premise,
        ),  # requirements rest only on requirements and facts, never on the architecture above them
        (Fact, Fact),
        (
            (
                Constraint,
                Strategy,
                Concept,
                Decision,
                Module,
                Actor,
                Scenario,
                Node,
                Debt,
                Rule,
                Standard,
                Placement,
                Guide,
                Page,
                Section,
                Document,
            ),
            _GROUNDS,
        ),
    ),
    TRACE: ((KnowledgeObject, KnowledgeObject),),
}


def class_names(classes) -> str:
    return ", ".join(c.__name__ for c in many(classes))
