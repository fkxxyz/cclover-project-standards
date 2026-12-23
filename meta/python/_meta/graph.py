"""Loads a package's objects into a graph of names, references and home modules."""

import dataclasses
import sys
from pathlib import Path

from .core.model import TRACE, KnowledgeObject, relations_of
from .core.runtime import META, ROOT, created
from .schema.architecture import Module, above, root_of


def _links(value, relation):
    """Every (relation, object) a field's value holds. Inside an element, each of its fields carries its own relation."""
    if isinstance(value, KnowledgeObject):
        yield relation, value
    elif callable(value) and not isinstance(value, type):
        yield from _links(value(), relation)
    elif dataclasses.is_dataclass(value) and not isinstance(value, type):
        own = relations_of(type(value))
        for f in dataclasses.fields(value):
            yield from _links(getattr(value, f.name), own.get(f.name))
    elif isinstance(value, (list, tuple, set, frozenset)):
        for item in value:
            yield from _links(item, relation)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _links(item, relation)


class Graph:
    def __init__(self, package: str):
        bound: dict = {}
        for modname, mod in list(sys.modules.items()):
            if (
                mod is None
                or not modname.startswith(package + ".")
                or modname == META
                or modname.startswith(META + ".")
            ):
                continue
            for key, val in list(vars(mod).items()):
                if (
                    isinstance(val, KnowledgeObject)
                    and getattr(val, "_home", None) == modname
                ):
                    bound.setdefault(val, []).append(
                        f"{modname[len(package) + 1 :]}.{key}"
                    )
        self.naming: list[tuple[str, str]] = []
        self.name_of: dict = {}
        for obj in created():
            names = sorted(bound.get(obj, []))
            if len(names) == 1:
                self.name_of[obj] = names[0]
                continue
            self.name_of[obj] = (
                f"<unnamed {type(obj).__name__}: {obj.summary[:30]}>"
                if not names
                else names[0]
            )
            self.naming.append(
                (
                    self.name_of[obj],
                    (
                        "bound to no name in the package"
                        if not names
                        else f"bound to several names: {', '.join(names)}"
                    ),
                )
            )
        self.naming.sort()
        self.objs = sorted(
            self.name_of, key=lambda o: (o not in bound, self.name_of[o])
        )
        self.edges: dict = {}  # object -> [(field, relation, target)]
        for o in self.objs:
            declared, links = relations_of(type(o)), []
            for k, v in vars(o).items():
                if k.startswith("_"):
                    continue
                try:
                    found = [
                        (k, r, t)
                        for r, t in _links(v, declared.get(k))
                        if t in self.name_of
                    ]
                except Exception as exc:
                    self.naming.append(
                        (
                            self.name_of[o],
                            f"{k}: a reference does not resolve: {type(exc).__name__}: {exc}",
                        )
                    )
                    continue
                if any(r is None for _, r, _ in found):
                    self.naming.append(
                        (
                            self.name_of[o],
                            f"{k}: holds objects, but {type(o).__name__} declares no relation for it in `relations`",
                        )
                    )
                links += found
            self.edges[o] = links
        self.out = {
            o: list(dict.fromkeys(t for _, _, t in self.edges[o])) for o in self.objs
        }
        self.inn = {o: [] for o in self.objs}
        self.near = {
            o: set() for o in self.objs
        }  # linked by any relation but a trace, either way
        for o in self.objs:
            for r in self.out[o]:
                self.inn[r].append(o)
            for _, relation, r in self.edges[o]:
                if relation is not TRACE:
                    self.near[o].add(r)
                    self.near[r].add(o)
        self.home = self._homes(package)

    def _homes(self, package: str) -> dict:
        """The module owning the file each object is defined in. The module owning the package itself is no object's
        home: knowledge about the system is not part of the module that holds the knowledge.
        """
        modules = [o for o in self.objs if isinstance(o, Module)]

        def owner(file):
            try:
                path = Path(file).resolve().relative_to(ROOT).as_posix()
                score, module = max(
                    ((m.owns(path), m) for m in modules),
                    key=lambda c: c[0],
                    default=(0, None),
                )
            except Exception:
                return None
            return module if score else None

        root = owner(getattr(sys.modules.get(package), "__file__", None) or "")
        homes = {}
        for o in self.objs:
            if not isinstance(o, Module):
                module = owner(
                    getattr(sys.modules.get(o._home), "__file__", None) or ""
                )
                if module is not None and module is not root:
                    homes[o] = module
        return homes

    def touching(self, obj) -> list:
        """The modules an object belongs with: those linked to it by any relation but a trace, and the one owning its file."""
        near = sorted(
            (m for m in self.near[obj] if isinstance(m, Module)),
            key=self.name_of.__getitem__,
        )
        return near + ([self.home[obj]] if obj in self.home else [])

    def areas(self, obj) -> list[Module]:
        if isinstance(obj, Module):
            return [root_of(obj)]
        return sorted(
            {root_of(m) for m in self.touching(obj)}, key=self.name_of.__getitem__
        )

    def within(self, area: Module) -> set:
        """The module and every part below it, at any depth."""
        return {
            o
            for o in self.objs
            if isinstance(o, Module) and (o is area or area in above(o))
        }

    def members(self, area: Module) -> list:
        """What belongs to the module: its parts, and the objects that reference or are referenced by any of them."""
        inside = self.within(area)

        def belongs(o) -> bool:
            if isinstance(o, Module):
                return o in inside
            return any(m in inside for m in self.touching(o))

        return [o for o in self.objs if belongs(o)]

    def find(self, name: str):
        hits = [o for o in self.objs if self.name_of[o] == name] or [
            o for o in self.objs if self.name_of[o].endswith("." + name)
        ]
        if len(hits) != 1:
            raise SystemExit(
                f"{'no object' if not hits else 'ambiguous name'}: {name}"
                + (f" ({', '.join(self.name_of[o] for o in hits)})" if hits else "")
            )
        return hits[0]
