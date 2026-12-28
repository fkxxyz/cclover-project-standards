from ._meta import (
    Command,
    Debt,
    Decision,
    EveryFileIsUsed,
    EveryTestIsReferenced,
    Guide,
    Module,
    Rejected,
    Section,
)
from .needs import busy, sell, sold


class Part(Module):
    paths: tuple

    def check(self):
        return []

    def owns(self, path):
        return max((len(p) for p in self.paths if path == p or path.startswith(p + "/")), default=0)


class Listed(Part):
    """A part whose files its own data names."""

    def entry_files(self):
        return "the list of", ["jobs/listed.py"]


class Script(Command):
    def check(self):
        return []


shop = Part(
    summary="Sells",
    paths=("shop", "bin", "src", "tests", "checks"),
    satisfies=(sell,),
    entries=("tests/conftest.py", "bin/launch", "bin/hook"),
)
web = Part(
    summary="Serves the shop",
    paths=("web",),
    satisfies=(sell,),
    entries=("web/vite.config.ts", "web/plugins/**"),
)
jobs = Listed(summary="Runs the listed jobs", paths=("jobs",), satisfies=(sell,))
tool = Script(summary="Sells from a terminal", of=shop, line="bin/tool <item>")
admin = Script(summary="Administers the shop", of=shop, line="python -m shop.cli")
serve = Script(summary="Serves pages", of=web, line="node --trace-warnings web/server.js")
job = Script(summary="Runs a job through the launcher", of=shop, line="bin/launch shop/passed.py <day>")

running = Guide(summary="How to run the shop.", title="Running", when=busy, serves=(sell,))
commands = Section(of=running, summary="Commands", items=(tool, admin, serve, job))

tests_kept = EveryTestIsReferenced(
    summary="Every test is referenced",
    because=(sold,),
    glob="tests/test_*.py",
    unmigrated=("tests/test_old.py",),
)
kept = Decision(
    summary="An operator loads it by hand",
    because=(sold,),
    why="The operator loads it by hand, so the file is used though no entry names it.",
    options=(
        Rejected(
            "Delete it",
            why="Deleting it removes a file the operator loads by hand.",
        ),
    ),
)
owed = Debt(summary="It is to be removed", concerns=(shop,))
every_used = EveryFileIsUsed(
    summary="Every code file is used",
    because=(sold,),
    whitelist={"shop/kept.py": kept, "shop/owed.py": owed, "shop/pricing.py": kept},
)
