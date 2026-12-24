from ._meta import Command, HelpCommand, Module
from .needs import count


class Part(Module):
    paths: tuple

    def check(self):
        return []

    def owns(self, path):
        return max((len(p) for p in self.paths if path == p or path.startswith(p + "/")), default=0)


class Script(HelpCommand):
    def check(self):
        own = ["removes without asking"] if " remove " in self.line else []
        return super().check() + own


shop = Part(summary="Runs the shop", paths=("bin",), satisfies=(count,))
stock = Part(summary="Counts stock", paths=("bin/stock",), parent=shop)
listed = Script(summary="Lists a shelf", of=stock, line="bin/shop list [--json] <shelf>")
paged = Script(summary="Lists one page of stock", of=stock, line="bin/shop list --page <n>")
removed = Script(summary="Removes a shelf", of=shop, line="bin/shop remove <shelf>")
added = Script(summary="Adds stock", of=shop, line="bin/shop add --force <item>")
version = HelpCommand(summary="Prints the version", of=shop, line="bin/shop version")
absent = Script(summary="Runs what is not there", of=shop, line="bin/absent run")


class Tool(Command):
    def check(self):
        return []


build = Tool(summary="Builds the site", of=shop, line="npm run build")
sync = Tool(summary="Syncs the stock", of=shop, line="python -m tool sync")
job = Tool(summary="Runs the job", of=shop, line="node bin/job.js sync")
rewrite = Tool(summary="Rewrites history", of=shop, line="git filter-repo")
install = Tool(summary="Installs a package", of=shop, line="python -m pip install <package>")
stats = Script(summary="Shows the numbers", of=shop, line="python -m tool stats --wide")
