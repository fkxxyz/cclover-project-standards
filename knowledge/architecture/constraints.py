from .._meta import Constraint
from ..requirements.features import governance, knowledge_system

installed_by_name = Constraint(
    summary="The directory's name and path are used outside it; renaming or moving it means changing every user.",
    text=(
        "The skill is installed as the symlink `~/.agents/skills/cclover-project-standards`.",
        "Pi's methodology extension `~/pi/extensions/code/methodology/project-standards.ts` names it, tested by `~/pi/tests/thinking-methodology.test.ts`.",
    ),
    because=(governance.loaded_first,),
    why="A session loads the skill from its installed path, so renaming or moving it would leave every session loading nothing.",
)

standard_library_only = Constraint(
    summary="The meta-code uses the standard library only and runs with no build step, because every project copies it.",
    text=(
        "A TypeScript project must not need Python, so each language gets its own copy.",
    ),
    because=(knowledge_system.updated,),
    why="A build step or a third-party package would have to be installed in every project that copies the meta-code.",
)
