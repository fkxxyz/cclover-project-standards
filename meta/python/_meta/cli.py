"""The commands, the loading of a project's package, and `main`."""

import importlib
import io
import os
import pkgutil
import subprocess
import sys
import traceback
from pathlib import Path
from typing import cast

from .checks.evaluate import evaluate
from .core.files import relative_path
from .core.model import KnowledgeObject, classes, estimate_tokens
from .core.runtime import COMMANDS, META, PACKAGE, ROOT, Project, activate
from .graph import Graph
from .schema import control
from .schema.documents import (
    Generated,
    Guide,
    guide_name,
    unprintable,
)
from .schema.governance import GovernanceKind
from .views.areas import area_listing, where_report
from .views.briefing import first_layer, health
from .views.inspect import describe_types, show
from .views.queries import (
    chain_tree,
    class_listing,
    dependents_list,
    governance_view,
    requirement_tree,
)


def import_error(exc: BaseException) -> str:
    where = ""
    if isinstance(exc, SyntaxError) and exc.filename:
        where = f"{relative_path(exc.filename)}:{exc.lineno}: "
    else:
        meta = Path(__file__).resolve().parent
        for frame in reversed(traceback.extract_tb(exc.__traceback__)):
            if (
                not Path(frame.filename).resolve().is_relative_to(meta)
                and relative_path(frame.filename) != frame.filename
            ):
                where = f"{relative_path(frame.filename)}:{frame.lineno}: "
                break
    said = str(exc).replace(str(ROOT) + os.sep, "")
    return f"IMPORT ERROR, fix this first\n{where}{type(exc).__name__}: {said}"


def _while_importing(exc: BaseException) -> bool:
    """Whether an exception rose while a module of the knowledge package was being imported."""
    package = Path(__file__).resolve().parents[1]
    frames = [
        f
        for f in traceback.extract_tb(exc.__traceback__)
        if Path(f.filename).is_relative_to(package)
    ]
    if isinstance(exc, (ImportError, SyntaxError)):
        return bool(frames)
    # `__main__` runs the command from its top level, so a frame of it says nothing
    return any(
        f.name == "<module>" and Path(f.filename).name != "__main__.py" for f in frames
    )


def report_import_errors() -> None:
    """Makes an import that fails before `main` runs, in a package with its own entry code, read as one `main` meets."""
    previous = sys.excepthook

    def hook(kind, exc, trace):
        if _while_importing(exc):
            cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="utf-8")
            print(import_error(exc))
        else:
            previous(kind, exc, trace)

    sys.excepthook = hook


def _is_meta(name: str) -> bool:
    return name == META or name.startswith(META + ".")


def _bound_names(package: str) -> dict:
    """The names each object is bound to in the module that created it, relative to the package, and the names of what the
    meta-code carries into every package."""
    bound: dict = {
        val: [f"control.{key}"]
        for key, val in vars(control).items()
        if isinstance(val, KnowledgeObject)
    }
    for modname, mod in list(sys.modules.items()):
        if mod is None or not modname.startswith(package + ".") or _is_meta(modname):
            continue
        for key, val in list(vars(mod).items()):
            if isinstance(val, KnowledgeObject) and val.defined_in() == mod.__file__:
                bound.setdefault(val, []).append(f"{modname[len(package) + 1 :]}.{key}")
    return bound


def load(package: str):
    pkg = importlib.import_module(package)
    for info in pkgutil.walk_packages(pkg.__path__, package + "."):
        if not _is_meta(info.name) and info.name.rsplit(".", 1)[-1] != "__main__":
            importlib.import_module(info.name)
    project = getattr(pkg, "project", None)
    if not isinstance(project, Project):
        raise RuntimeError(f"{package}/__init__.py defines no `project = Project(...)`")
    graph = Graph(_bound_names(package), pkg.__file__ or "")
    activate(graph, project)
    return graph, project


def _standards_dir() -> Path | None:
    """The installed standards skill, whose guides every project reads at the moments of a task, or None.

    `CCLOVER_STANDARDS`, when set, names it and nothing else is tried, so a test can pin the answer.
    """
    named = os.environ.get("CCLOVER_STANDARDS")
    homes = (
        [Path(named)]
        if named is not None
        else [
            Path.home() / agent / "skills" / "cclover-project-standards"
            for agent in (".agents", ".claude")
        ]
    )
    return next(
        (
            home
            for home in homes
            if (home / "knowledge" / "__main__.py").is_file()
            and home.resolve() != ROOT.resolve()
        ),
        None,
    )


def _command(usage: str, does: str, arity: tuple = (0, 0)):
    """Registers a command: its usage, what it does in one sentence, and how many arguments it takes, beside its code."""

    def register(fn):
        COMMANDS[usage.split()[0] if usage else ""] = (usage, does, arity, fn)
        return fn

    return register


def _help() -> str:
    return "\n".join(
        f"{usage or '(none)'}: {does}" for usage, does, _, _ in COMMANDS.values()
    )


@_command(
    "",
    "Prints the first layer: goals and standards in full, the areas, how to ask further, the size against the budget, and the health line.",
)
def _briefing(graph, project, args):
    layer = first_layer(graph, project)
    size = estimate_tokens(layer)
    found, warned = evaluate(graph, project, project.check_timeout, size)
    print(
        f"{layer}\n\n## Size\nfirst layer: {size} of {project.budget} tokens\n\n## Health\n{health(found, warned)}"
    )


@_command(
    "check",
    "Lists every failure and then every warning, and exits non-zero when anything fails.",
)
def _check(graph, project, args):
    found, warned = evaluate(
        graph, project, None, estimate_tokens(first_layer(graph, project))
    )
    lines = [f"{subject}: {problem}" for subject, problem in found]
    lines += [f"warning: {subject}: {note}" for subject, note in warned]
    print("\n".join(lines) if lines else "clean")
    raise SystemExit(1 if found else 0)


@_command(
    "types",
    "Lists every class in effect with its question, arc42 chapter, flags and parameters.",
)
def _types(graph, project, args):
    print(describe_types())


@_command(
    "render",
    "Writes every rendered file whose content differs from its objects, and names them.",
)
def _render(graph, project, args):
    generated = [o for o in graph.objs if isinstance(o, Generated)]
    texts = [_printed(project, obj.path, obj, obj.render) for obj in generated]
    written = []
    for obj, text in zip(generated, texts):
        file = ROOT / obj.path
        if not file.exists() or file.read_text(encoding="utf-8") != text:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(text, encoding="utf-8")
            written.append(obj.path)
    print(
        "\n".join(f"wrote {p}" for p in written)
        if written
        else "every rendered file is current"
    )


def _printed(project, what: str, whole, compose) -> str:
    """`compose()`, refused with a clean error when `whole` cannot be printed."""
    hint = f"{what} cannot be printed, run `{project.command} check`"
    try:
        broken = unprintable(whole)
        if not broken:
            return compose()
    except Exception as exc:
        raise SystemExit(f"{hint}: {type(exc).__name__}: {exc}")
    raise SystemExit(f"{hint}: {broken[0]}")


@_command(
    "guide <name>",
    "Prints a guide as Markdown, named by the last part of its object's name.",
    (1, 1),
)
def _guide(graph, project, args):
    guides = sorted((o for o in graph.objs if isinstance(o, Guide)), key=guide_name)
    hits = [g for g in guides if guide_name(g) == args[0]]
    if len(hits) == 1:
        print(_printed(project, f"guide {args[0]}", hits[0], hits[0].markdown), end="")
        return
    own = ", ".join(map(guide_name, guides)) or "none"
    standards = _standards_dir()
    if standards is None:
        raise SystemExit(
            f"no guide {args[0]}; guides: {own}; the standards skill's guides were not found: install it under "
            f"~/.agents/skills or ~/.claude/skills, or set CCLOVER_STANDARDS to its directory"
        )
    found = subprocess.run(
        [sys.executable, "-m", "knowledge", "guide", args[0]],
        cwd=standards,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if found.returncode == 0:
        print(found.stdout, end="")
        return
    theirs = found.stderr.strip().rpartition("guides: ")[2] or "none"
    raise SystemExit(
        f"no guide {args[0]}; guides: {own}; standards skill guides: {theirs}"
    )


@_command(
    "requirements [situation]",
    "Prints the features, their stories and the stories' criteria, each tagged with how it is verified; given a situation, only the stories in it.",
    (0, 1),
)
def _requirements_command(graph, project, args):
    print("\n".join(requirement_tree(graph, graph.find(args[0]) if args else None)))


@_command(
    "governance [kind]",
    "Prints repository governance: standards, placements, automated rules and managed files; given a kind (`layout`, `workflow`, `knowledge`), only that pillar.",
    (0, 1),
)
def _governance_command(graph, project, args):
    kind = None
    if args:
        by_val = {k.value: k for k in GovernanceKind}
        if args[0] not in by_val:
            raise SystemExit(
                f"unknown governance kind {args[0]}; kinds: {', '.join(by_val)}"
            )
        kind = by_val[args[0]]
    print("\n".join(governance_view(graph, project, kind)))


@_command(
    "area <module|system>",
    "Prints what a module depends on and what uses it, its parts, and every object belonging to it; `system` prints architectural objects that touch no module.",
    (1, 1),
)
def _area_command(graph, project, args):
    print("\n".join(area_listing(graph, args[0])))


@_command(
    "where <path>",
    "Names the module that owns a file and prints its area with each object's binding lines, which is what binds a change to the file.",
    (1, 1),
)
def _where(graph, project, args):
    path = relative_path(args[0]).removeprefix("./").rstrip("/")
    print("\n".join(where_report(graph, path, project.where_budget)))


@_command(
    "show <name>",
    "Prints every field, relation and dependent count of one object in full.",
    (1, 1),
)
def _show_command(graph, project, args):
    print("\n".join(show(graph, graph.find(args[0]))))


@_command("list <class>", "Prints every object of a class, one line each.", (1, 1))
def _list(graph, project, args):
    cls = next((c for c in classes() if c.__name__ == args[0]), None)
    if cls is None:
        raise SystemExit(
            f"no class {args[0]}; classes: {', '.join(sorted(c.__name__ for c in classes()))}"
        )
    print("\n".join(class_listing(graph, cls)))


@_command(
    "dependents <name>",
    "Prints everything resting on an object, directly or not, each with its distance, for judging a change to a premise.",
    (1, 1),
)
def _dependents(graph, project, args):
    print("\n".join(dependents_list(graph, graph.find(args[0]))))


@_command(
    "chain <name> [depth]",
    "Prints what rests on an object as a tree, through the fields that link them, three levels deep by default.",
    (1, 2),
)
def _chain_command(graph, project, args):
    if len(args) == 2 and not args[1].isdecimal():
        raise SystemExit(f"invalid depth: {args[1]}")
    print(
        "\n".join(
            chain_tree(
                graph, graph.find(args[0]), int(args[1]) if len(args) == 2 else 3
            )
        )
    )


@_command("help", "Describes every command.")
def _help_command(graph, project, args):
    print(_help())


def main(argv=None):
    cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    command, args = (argv[0] if argv else ""), argv[1:]
    usage, _, (least, most), run = COMMANDS.get(command, ("", "", (-1, -1), None))
    if run is None or not least <= len(args) <= most:
        raise SystemExit(f"unknown command or arguments; the commands are:\n{_help()}")
    try:
        graph, project = load(PACKAGE)
    except Exception as exc:
        print(import_error(exc))
        raise SystemExit(1)
    run(graph, project, args)
