from .._meta import Decision
from ..requirements import product
from . import constraints

language_objects = Decision(
    summary="Knowledge is objects in the project's own language, so the language checks references and required fields.",
    because=(product.maintainable, constraints.standard_library_only),
    options=("Declarations in front matter and comments, parsed by the tool", "One mechanism linking objects to code for every project"),
)

one_sentence = Decision(
    summary="Every string an object holds is one sentence, and a longer one fails the check rather than warning.",
    because=(product.maintainable,),
    options=("A warning while a project migrates", "Prose attributes for what structure cannot say"),
    text=("An agent writing prose lets it grow, and a warning is postponed forever.",),
)

files_for_readers_without_commands = Decision(
    summary="Only a file that a framework loads by its path or a person reads is rendered, and agents read every guide through `guide <name>`.",
    because=(product.maintainable,),
    options=("Render every guide to tracked Markdown, so agents in other projects read it as a file",),
    text=("A rendered file beside the objects is a second copy that someone edits, and an agent anywhere can run a command in the skill's directory.",),
)
