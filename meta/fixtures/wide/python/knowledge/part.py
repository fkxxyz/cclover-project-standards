from ._meta import Module


class Part(Module):
    """A part owning the paths it lists."""

    paths: tuple = ()

    def check(self):
        return []

    def owns(self, path):
        return max(
            (len(p) for p in self.paths if path == p or path.startswith(p + "/")),
            default=0,
        )
