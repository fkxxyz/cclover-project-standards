from ._meta import Code, Guide, Point, Section
from . import modules
from .needs import busy, count

stocking = Guide(summary="How to count stock.", title="Stocking", when=busy, serves=(count,))
counting = Section(
    of=stocking,
    summary="Counting",
    items=(
        modules.listed,
        lambda: modules.paged,
        Code("bash", ("git status", "bin/shop list --json top", "bin/shop count all")),
        Point("Drop a shelf with `bin/shop delete <shelf>`.", see=modules.removed),
        Point("Never add with `bin/shop list --all`."),
        Point("Check with `python -m knowledge check --strict` or `python3 -m knowledge rendr`."),
        Point("Read `python -m knowledge guide <name>`, `bin/shop add`, `bin/shop`, `bin/shop ...` or `python -m tool …` first."),
        modules.added,
        modules.absent,
    ),
)
others = Section(of=stocking, summary="Elsewhere", items=(modules.build, modules.sync, modules.job, modules.rewrite, modules.install, modules.stats, Code("bash", ("npm install", "npm run tset", "git status", "git filter-branch --all", "python -m pip freeze", "python -m tool gone", "node bin/job.js gone", "bin/shop list top | grep --color a", "bin/shop list top && echo --done", "bin/shop list top; rm --force a", "bin/shop list top  # --old", "cd bin && bin/shop gone", "python -m knowledge case apple --wide"))))
