from ._meta import ROOT, Actor, Module


class Customer(Actor):
    def check(self):
        return []


class Directory(Module):
    directory: str

    def check(self):
        return [] if (ROOT / self.directory).is_dir() else [f"no directory {self.directory}"]
