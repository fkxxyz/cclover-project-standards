from .._meta import Decision
from . import constraints, goals

language_objects = Decision(
    summary="Knowledge is objects in the project's own language, so the language checks references and required fields.",
    because=(goals.maintainable, constraints.standard_library_only),
    options=("Declarations in front matter and comments, parsed by the tool", "One mechanism linking objects to code for every project"),
)

one_sentence = Decision(
    summary="Every string an object holds is one sentence, and a longer one fails the check rather than warning.",
    because=(goals.maintainable,),
    options=("A warning while a project migrates", "Prose attributes for what structure cannot say"),
    text=("An agent writing prose lets it grow, and a warning is postponed forever.",),
)

rendered_guides = Decision(
    summary="Guides are objects rendered to tracked Markdown, because agents in other projects read the skill's files.",
    because=(goals.maintainable, constraints.hand_written_files),
    options=("Agents run a command that prints a guide",),
)
