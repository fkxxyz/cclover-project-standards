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

hand_written_references = Debt(
    summary="Most references are still hand-written prose, registered by documents until they become guides.",
    concerns=(modules.guides,),
    text=("Paid one reference at a time; each one migrated deletes its document object.",),
)

tidy_overlaps_objectifying = Debt(
    summary="The tidy procedure in references/knowledge-system.md overlaps the conversion method in the guide objectifying.",
    concerns=(modules.guides,),
    text=("Paid when knowledge-system is converted: its tidy procedure merges into the conversion method.",),
)

checks_outlive_timeout = Debt(
    summary="A check that exceeds the briefing's time limit keeps running on a worker thread until the process ends, since Python cannot stop a thread.",
    concerns=(modules.python,),
    text=("Worth paying when a check that hangs holds a resource or delays the briefing's exit.",),
)

objects_beside_briefing = Debt(
    summary="The guide objects and references/briefing.md serve one moment, writing knowledge objects, so the routing table has two rows for it.",
    concerns=(modules.guides,),
    text=("Paid when references/briefing.md is converted: the two merge into one guide.",),
)
