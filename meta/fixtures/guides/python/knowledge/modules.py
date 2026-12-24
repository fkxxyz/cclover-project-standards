from ._meta import ROOT, Module, Standard
from .guides import facts
from .needs import helped, ordered, told


class Part(Module):
    paths: tuple

    def check(self):
        return [f"path does not exist: {p}" for p in self.paths if not (ROOT / p).exists()]

    def owns(self, path):
        return max((len(p) for p in self.paths if path == p or path.startswith(p + "/")), default=0)


package = Part(summary="Holds the knowledge package", paths=("knowledge",), satisfies=(ordered, helped, told))
guidance = Part(summary="Writes the guides", paths=("knowledge/guides", "docs"), satisfies=(ordered,))
first = Standard(summary="Briefing first", rule="Read the briefing before anything else.", because=(facts.memory, ordered))
