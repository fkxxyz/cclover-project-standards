"""Requirements and facts: what the product must do or be, and for whom, never how."""

from ..core.model import (
    APPLIES_TO,
    COMPOSITION,
    RESTS_ON,
    VERIFY,
    Kind,
    KnowledgeObject,
    REFINE,
    many,
    resolve,
)
from ..core.runtime import ROOT, objects

# Only what still holds a month later: no status, priority, task, or test result. Whether a criterion is met is derived
# from the tests it names, never stored. A requirement may reference only requirements, facts, and terms; the
# architecture references requirements, never the reverse.


class Premise(KnowledgeObject):
    """What the architecture and the guides rest on: a requirement or a fact."""

    provisional: bool = (
        False  # inferred by an agent and not yet confirmed by the user: fails the check
    )

    def check(self):
        return (
            ["provisional: inferred by an agent, not yet confirmed by the user"]
            if self.provisional
            else []
        )


class Need(Premise):
    """Base of the requirement layer."""

    chapter = (1,)


class Problem(Need):
    question = "What goes wrong without the product?"
    collect = True  # a problem no goal solves leaves


class Goal(Need):
    question = "What must the product achieve, and for whom?"
    full = True
    relations = {"solves": RESTS_ON}
    solves: tuple = ()  # the problems it answers
    metrics: tuple = ()  # sentences: how one tells it is achieved

    def prose(self):
        return super().prose() + [f"Achieved when: {m}" for m in self.metrics]


class User(Need):
    question = "Who uses the product from outside it, never someone who builds or maintains it?"
    collect = True  # a user no story serves leaves


class Agent(Need):
    question = "Which agent role operates the product on a user's behalf, never one that builds or maintains it?"
    collect = True  # an agent no story or circumstance uses leaves
    relations = {"acts_for": APPLIES_TO}
    acts_for: "User | tuple"
    excludes: tuple = ()  # sentences: what this agent role deliberately does not do

    def check(self):
        acts = [u for u in many(self.acts_for) if u is not None]
        return super().check() + (
            [] if acts else ["acts_for is empty: an agent acts for at least one user"]
        )

    def binding(self):
        return [f"excludes: {e}" for e in self.excludes]


class Circumstance(Need):
    question = (
        "What holds of a user's or agent's situation that the product must work within?"
    )
    relations = {"user": APPLIES_TO, "agent": APPLIES_TO}
    user: "User | tuple | None" = None
    agent: "Agent | tuple | None" = None

    def check(self):
        users = [u for u in many(self.user) if u is not None]
        agents = [a for a in many(self.agent) if a is not None]
        found = super().check()
        if not users and not agents:
            found.append(
                "user and agent are both empty: name who this circumstance applies to"
            )
        found += [
            f"user holds {type(u).__name__}, not User"
            for u in users
            if isinstance(u, (Situation, Agent))
        ]
        found += [
            f"agent holds {type(a).__name__}, not Agent"
            for a in agents
            if isinstance(a, (Situation, User))
        ]
        return found


class Situation(Need):
    question = "In which situation does a user come to the product?"
    collect = True  # a situation no story happens in leaves


class QualityKind(Kind):
    PERF = "performance"
    SEC = "security"
    REL = "reliability"
    SCALE = "scalability"
    UX = "usability"
    MAINT = "maintainability"
    PORT = "portability"
    OPS = "operability"


class Quality(Need):
    question = "Which quality is required, and by what measurable target?"
    chapter = (1, 10)
    acyclic = True
    relations = {"refines": REFINE}
    kind: "QualityKind | None" = None
    target: str = (
        ""  # measurable; without one it fails unless another quality refines it
    )
    tests: tuple = ()
    refines: "Goal | Quality | None" = (
        None  # the broader need this one is one dimension of, so each dimension carries its own target
    )

    def tag(self) -> str:
        return self.kind.name if self.kind else ""

    def check(self):
        found = super().check()
        refined = any(
            isinstance(o, Quality) and any(resolve(r) is self for r in many(o.refines))
            for o in objects()
        )
        if not self.target and not refined:
            found.append(
                "has no measurable target: state one, or refine it into qualities that each carry one"
            )
        return found


class Feature(Need):
    question = "Which capability does the product offer, and where does it stop?"
    acyclic = True
    relations = {"parent": COMPOSITION, "serves": RESTS_ON, "qualities": RESTS_ON}
    parent: "Feature | None" = (
        None  # a feature without one is top-level and serves a goal
    )
    serves: tuple = ()  # goals
    qualities: (
        tuple
    ) = ()  # the qualities that cut across it, referenced rather than restated
    excludes: tuple = ()  # sentences: what it deliberately does not do

    def binding(self):
        return [f"excludes: {e}" for e in self.excludes]


class Story(Need):
    question = "Which user or agent, in which situation, wants to do what, and why?"
    relations = {
        "of": COMPOSITION,
        "user": APPLIES_TO,
        "agent": APPLIES_TO,
        "situation": APPLIES_TO,
    }
    of: Feature
    want: str
    so_that: str  # the reason: where the wording of what rests on it comes from
    user: "User | tuple | None" = None
    agent: "Agent | tuple | None" = None
    situation: "Situation | None" = None

    def check(self):
        users = [u for u in many(self.user) if u is not None]
        agents = [a for a in many(self.agent) if a is not None]
        found = super().check()
        if not users and not agents:
            found.append("user and agent are both empty: name who operates this story")
        found += [
            f"user holds {type(u).__name__}, not User"
            for u in users
            if isinstance(u, (Situation, Agent))
        ]
        found += [
            f"agent holds {type(a).__name__}, not Agent"
            for a in agents
            if isinstance(a, (Situation, User))
        ]
        if users and agents:
            user_set = {u for u in users if isinstance(u, User)}
            if user_set:
                for a in agents:
                    if isinstance(a, Agent) and not (set(many(a.acts_for)) & user_set):
                        found.append(
                            f"agent {a.summary!r} acts for none of the story's users"
                        )
        return found

    def binding(self):
        return [f"wants: {self.want}", f"so that: {self.so_that}"]


def check_tests(tests: tuple, *, require_name: bool = False) -> list[str]:
    found = []
    for test in tests:
        path, sep, name = test.partition("::")
        file = ROOT / path
        if sep:
            if not name:
                found.append(f"test {test} is not written path::name")
            elif not file.is_file():
                found.append(f"test {test}: no file {path}")
            elif name not in file.read_text(encoding="utf-8"):
                found.append(f"test {test}: {path} does not contain {name}")
        elif require_name:
            found.append(f"test {test} is not written path::name")
        elif not file.is_file():
            found.append(f"test {test}: no file {path}")
    return found


class Criterion(Need):
    """An observable condition that a story is met. Whether it is met is never stored: a test it names exists, or a
    person checks it as `manual` says, or it is a gap. A test is named `path::name`; by default the file must exist and
    contain the name, and a project overrides `check` for a stricter test."""

    question = "How does one observe that a story is met?"
    relations = {"of": COMPOSITION}
    of: "Story | None" = None  # the story it observes; a criterion with none fails
    tests: tuple = ()
    manual: str = ""  # one sentence: how a person checks it, when no test can

    def check(self):
        return super().check() + check_tests(self.tests, require_name=True)

    def tag(self):
        n = len(self.tests)
        return f"{n} test{'s' * (n != 1)}" if n else "manual" if self.manual else "gap"


class Fact(Premise):
    """An observation about the world that the method rests on: neither what the user wants nor how the product works."""

    question = "What holds of the world that the method rests on?"
    collect = True
    relations = {"evidence": VERIFY}
    evidence: tuple = ()
