from .._meta import Debt
from . import modules

no_typescript = Debt(
    summary="The TypeScript meta-code does not exist, so a project without Python cannot have a briefing.",
    concerns=(modules.meta,),
    text=(
        "Worth paying when the first such project needs one.",
        "It is `meta/typescript/_meta.ts`, run by `node` with type stripping, so it uses erasable syntax only, and a project runs it as `node knowledge/main.ts`.",
    ),
)

checks_outlive_timeout = Debt(
    summary="A check that exceeds the briefing's time limit keeps running on a worker thread until the process ends, since Python cannot stop a thread.",
    concerns=(modules.python,),
    text=("Worth paying when a check that hangs holds a resource or delays the briefing's exit.",),
)
