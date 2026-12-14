"""README.md, the public repository's front page: a page, because a person reads it without an agent session."""

from ._meta import Command, Page, Section
from .guides import documents, objectifying, reporting

readme = Page(
    summary="An agent skill that keeps a software project maintainable across sessions.",
    title="cclover-project-standards",
    path="README.md",
)

why = Section(
    of=readme,
    summary="Why",
    items=(
        "An agent session serves only the instruction it was given.",
        "Keeping a project's documents true and its code coherent is rarely part of that instruction, so documents, code, and tests only grow, go stale, duplicate, and leave orphans.",
        "The next session arrives with no memory, and its only map is what the previous one left behind.",
        "This skill makes each session design before coding, verify minimally, update the knowledge and code its change affects, and report the debt and knowledge problems it introduced or found.",
        "It treats the agent as the project's owner rather than a contractor: a flaw it has seen is its own to report or repair.",
        "The largest risk is not a bug but losing control of the code and of the knowledge that describes it.",
    ),
)

install = Section(
    of=readme,
    summary="Install",
    items=(
        "Any agent that discovers skills as `<skills-dir>/<name>/SKILL.md` can use it, and reading its guides needs Python 3.11 or later:",
        Command("git clone https://github.com/fkxxyz/cclover-project-standards"),
        Command('ln -s "$PWD/cclover-project-standards" ~/.agents/skills/cclover-project-standards'),
        "A session then loads it whenever a task touches a project.",
        "Its trigger is deliberately broad: reading, searching, and answering a question about a project count, because a false understanding formed early is what the skill exists to prevent.",
    ),
)

contents = Section(
    of=readme,
    summary="Contents",
    items=(
        "`SKILL.md` is a router: the reason the skill exists, the agent's stance toward the project, and a table mapping each moment in a task to the guidance that answers it.",
        "A guide is written for agents and kept as objects, not as a file: `python3 -m knowledge guide <name>` in the skill's directory prints it.",
        "Guidance not yet turned into a guide is a file under `references/`, and either is read only at its moment, so a session pays only for what its current step needs.",
        documents.briefing,
        documents.coding,
        documents.refactoring,
        documents.defects,
        documents.verification,
        documents.knowledge_system,
        objectifying.objectifying,
        documents.environment,
        documents.irreversible,
        reporting.reporting,
        "`meta/` holds the briefing tool every project copies, and `knowledge/` this project's own knowledge, its guides included.",
    ),
)

not_ = Section(
    of=readme,
    summary="What it is not",
    items=(
        "It is not a style guide, a linter, or a checklist.",
        "Its rules are written as costs made visible, because an agent follows the instruction it was given and exhortation changes nothing.",
    ),
)
