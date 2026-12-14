from .._meta import Debt
from . import modules

no_typescript = Debt(
    summary="The TypeScript meta-code does not exist, so a project without Python cannot have a briefing.",
    concerns=(modules.meta,),
    text=("Worth paying when the first such project needs one.",),
)

hand_written_references = Debt(
    summary="Most references and meta/README.md are still hand-written prose, registered by documents until they become guides.",
    concerns=(modules.guides,),
    text=("Paid one reference at a time; each one migrated deletes its document object.",),
)

tidy_overlaps_objectifying = Debt(
    summary="The tidy procedure in references/knowledge-system.md overlaps the conversion method in the guide objectifying.",
    concerns=(modules.guides,),
    text=("Paid when knowledge-system is converted: its tidy procedure merges into the conversion method.",),
)

hand_written_entry = Debt(
    summary="SKILL.md is an entry a framework loads by its path, yet it is written by hand and holds knowledge an entry should leave to objects.",
    concerns=(modules.router,),
    text=("Paid if the user lets it be rendered from objects, as a page whose sections hold the stance and the routing table.",),
)
