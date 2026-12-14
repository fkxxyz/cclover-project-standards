from .._meta import Decision
from ..requirements import facts, features, users
from . import constraints

language_objects = Decision(
    summary="Knowledge is objects in the project's own language, so the language checks references and required fields.",
    because=(features.all_objects, features.connected, users.code_not_prose, facts.modules_differ, constraints.standard_library_only),
    options=("Declarations in front matter and comments, parsed by the tool", "One mechanism linking objects to code for every project"),
)

one_sentence = Decision(
    summary="Each string an object holds is one sentence of at most 240 characters, and a list of points is a tuple of such strings.",
    because=(features.one_sentence, users.code_not_prose, facts.postponed),
    options=("A warning while a project migrates", "Prose attributes for what structure cannot say"),
)

files_for_readers_without_commands = Decision(
    summary="Only a file that a framework loads by its path or a person reads is rendered, and agents read every guide through `guide <name>`.",
    because=(features.by_command, features.public),
    options=("Render every guide to tracked Markdown, so agents in other projects read it as a file",),
    text=("A rendered file beside the objects is a second copy that someone edits, and an agent anywhere can run a command in the skill's directory.",),
)
