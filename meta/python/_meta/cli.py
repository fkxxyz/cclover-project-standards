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
from .checks.shape import is_sequence_problem
from .core.files import relative_path
from .core.model import KnowledgeObject, classes
from .core.runtime import COMMANDS, META, PACKAGE, ROOT, Project, activate
from .graph import Graph
from .schema import control
from .schema.documents import Generated, Guide, guide_name, unprintable
from .schema.governance import GovernanceKind
from .views.areas import area_lines, where_lines
from .views.briefing import briefing_text, first_layer
from .views.failures import check_text, failure_groups, kind_lines
from .views.inspect import describe_types, show
from .views.queries import (
    chain_spec,
    class_listing,
    dependents_spec,
    governance_spec,
    requirements_view,
)
from .views.tree import listing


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
    "Prints the first layer: goals and standards in full, the areas, the agent guides, the requirements topics, how to ask further, and the health.",
)
def _briefing(graph, project, args):
    found, warned = evaluate(graph, project, project.check_timeout)
    print(
        briefing_text(
            graph, first_layer(graph, project), found, warned, project.command
        )
    )


@_command(
    "check [n] [prefix]",
    "Lists every failure and then every warning, or opens one failure kind in full, and exits non-zero when anything fails.",
    (0, 2),
)
def _check(graph, project, args):
    found, warned = evaluate(graph, project, None)
    if args:
        groups = failure_groups(graph, found)
        try:
            number = int(args[0])
        except ValueError:
            raise SystemExit(f"not a failure kind number: {args[0]}")
        group = next((g for g in groups if g.index == number), None)
        if group is None:
            raise SystemExit(f"no failure kind {number}")
        print(
            "\n".join(
                kind_lines(
                    graph, group, project.command, args[1] if len(args) > 1 else ""
                )
            )
        )
        raise SystemExit(1 if found else 0)
    closing = _closing(found, project.command)
    print(check_text(graph, found, warned, project.command, closing))
    raise SystemExit(1 if found else 0)


def _closing(found, cmd: str) -> list[str]:
    """What to do when every failure is a node over the limit or a name segment ending in a sequence number."""
    if found and all(
        subject.endswith(" node") or is_sequence_problem(problem)
        for subject, problem in found
    ):
        return [f"What to do: `{cmd} guide over_limit`"]
    return []


@_command(
    "types [group|name]",
    "Groups every class and element by the file that defines it, with the relations; a group lists its classes with their questions, a class, element or relation opens with its fields, flags and relations.",
    (0, 1),
)
def _types(graph, project, args):
    print(describe_types(args[0] if args else None))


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
    "Prints a guide as Markdown, named by the last part of its object's name, every section of it in full.",
    (1, 1),
)
def _guide(graph, project, args):
    name = args[0]
    guides = sorted((o for o in graph.objs if isinstance(o, Guide)), key=guide_name)
    hits = [g for g in guides if guide_name(g) == name]
    if not hits:
        matches = graph.matches(name)
        if any(isinstance(obj, Guide) for obj in matches):
            obj = graph.find(name)
            if not isinstance(obj, Guide):
                raise SystemExit(f"not a guide: {name}")
            hits = [obj]
    if len(hits) == 1:
        guide = hits[0]
        print(
            _printed(project, f"guide {name}", guide, guide.markdown),
            end="",
        )
        return
    own = ", ".join(map(guide_name, guides)) or "none"
    standards = _standards_dir()
    if standards is None:
        raise SystemExit(
            f"no guide {name}; guides: {own}; the standards skill's guides were not found: install it under "
            f"~/.agents/skills or ~/.claude/skills, or set CCLOVER_STANDARDS to its directory"
        )
    found = subprocess.run(
        [sys.executable, "-m", "knowledge", "guide", args[0], *args[1:]],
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
        f"no guide {name}; guides: {own}; standards skill guides: {theirs}"
    )


@_command(
    "requirements [name] [prefix]",
    "Prints every requirement and constraint that binds a change, or the topics to read them by when they do not fit; a topic opens what it holds, a feature its sub-features and stories, a story its criteria and modules, a situation the stories in it.",
    (0, 2),
)
def _requirements_command(graph, project, args):
    print("\n".join(requirements_view(graph, args)))


@_command(
    "governance [kind] [prefix]",
    "Prints repository governance: standards, placements, automated rules and managed files; given a kind (`layout`, `workflow`, `knowledge`), only that pillar.",
    (0, 2),
)
def _governance_command(graph, project, args):
    kind = next((k for k in GovernanceKind if args and k.value == args[0]), None)
    rest = args[1:] if kind else args
    prefix = rest[0] if rest else ""
    if prefix and not any(graph.name_of[o].startswith(prefix) for o in graph.objs):
        raise SystemExit(
            f"unknown governance kind or name {prefix}; kinds: {', '.join(k.value for k in GovernanceKind)}"
        )
    print("\n".join(listing(*governance_spec(graph, project, kind), prefix)))


@_command(
    "area <module|system> [guide|Class|n] [prefix]",
    "Prints a module's node: its guide section titles, actors, numbered requirements with counts, and counted objects and parts; `guide` opens its developer guide in full, a number opens that requirement, a class lists its objects, `system` prints counts per class.",
    (1, 3),
)
def _area_command(graph, project, args):
    print(
        "\n".join(
            area_lines(
                graph,
                args[0],
                args[1] if len(args) > 1 else None,
                args[2] if len(args) > 2 else "",
            )
        )
    )


@_command(
    "where <path> [n|prefix]",
    "Names the module chain of a file with each module's counts, and prints the rules naming it in full, or opens a numbered requirement or the rules under a prefix.",
    (1, 2),
)
def _where(graph, project, args):
    path = relative_path(args[0]).removeprefix("./").rstrip("/")
    print("\n".join(where_lines(graph, path, args[1] if len(args) > 1 else None)))


@_command(
    "show <name>",
    "Prints every field, relation and dependent count of an object named by name or unique summary or rule phrase, every list field in full.",
    (1, 1),
)
def _show_command(graph, project, args):
    print("\n".join(show(graph, graph.find(args[0]))))


@_command(
    "list <class> [prefix]",
    "Prints the objects of a class by name, grouped by name segment when they would not fit one node.",
    (1, 2),
)
def _list(graph, project, args):
    cls = next((c for c in classes() if c.__name__ == args[0]), None)
    if cls is None:
        raise SystemExit(
            f"no class {args[0]}; classes: {', '.join(sorted(c.__name__ for c in classes()))}"
        )
    print("\n".join(class_listing(graph, cls, args[1] if len(args) > 1 else "")))


@_command(
    "dependents <name> [prefix]",
    "Prints everything resting on an object named by name or unique summary or rule phrase, directly or not, each with its distance, for judging a change to a premise.",
    (1, 2),
)
def _dependents(graph, project, args):
    print(
        "\n".join(
            listing(
                *dependents_spec(graph, graph.find(args[0])),
                args[1] if len(args) > 1 else "",
            )
        )
    )


@_command(
    "chain <name> [prefix]",
    "Prints what rests directly on an object, each with how many rest on it, so each is opened by its own `chain`.",
    (1, 2),
)
def _chain_command(graph, project, args):
    print(
        "\n".join(
            listing(
                *chain_spec(graph, graph.find(args[0])),
                args[1] if len(args) > 1 else "",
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
