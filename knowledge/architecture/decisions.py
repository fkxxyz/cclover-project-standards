from .._meta import Decision
from ..requirements import facts, features, product, users
from . import constraints

F = "meta/fixtures/"

language_objects = Decision(
    summary="Knowledge is objects in the project's own language, so the language checks references and required fields.",
    because=(features.all_objects, features.connected, users.code_not_prose, facts.modules_differ, constraints.standard_library_only),
    options=("Declarations in front matter and comments, parsed by the tool", "One mechanism linking objects to code for every project"),
    tests=(F + "import-error/expected/briefing.txt", F + "import-error/expected/check.txt"),
)

one_sentence = Decision(
    summary="Each string an object holds is one sentence of at most 240 characters, and a list of points is a tuple of such strings.",
    because=(features.one_sentence, users.code_not_prose, facts.postponed),
    options=("A warning while a project migrates", "Prose attributes for what structure cannot say"),
)

files_for_readers_without_commands = Decision(
    summary="Only a file that a framework loads by its path or a person reads is rendered, and agents read every guide through `guide <name>`.",
    because=(features.by_command, features.public),
    options=("Render every guide to tracked Markdown, so agents in other projects read it as a file",),
    text=("A rendered file beside the objects is a second copy that someone edits, and an agent anywhere can run a command in the skill's directory.",),
    tests=(F + "guides/expected/briefing.txt", F + "guides/expected/render.txt"),
)

# --- The meta-code's design -----------------------------------------------------------------------------------------

fixtures_define = Decision(
    summary="The fixtures' expected output defines the meta-code's behaviour, so a change starts with a fixture and every language's copy must print it byte for byte.",
    because=(features.own_language,),
    options=("A specification in prose that each copy follows",),
    text=("Output is deterministic for it: objects in name order, with no timestamps and no absolute paths.",),
)
identity_is_binding = Decision(
    summary="An object's name is the module-level name it is bound to in the package, and one bound to no name or to two fails the check.",
    because=(features.all_objects,),
    options=("An id field written in each object",),
    text=("An id beside the variable is a second identity that drifts from it, and the editor's rename does not reach it.",),
    tests=(F + "clean/expected/no-object.txt",),
)
walked_references = Decision(
    summary="References are found by walking every attribute, through tuples, lists, dicts and elements, so nothing declares them a second time.",
    because=(features.all_objects,),
    options=("A field listing each object's references",),
    tests=(F + "clean/expected/dependents.txt", F + "clean/expected/chain.txt"),
)
lazy_references = Decision(
    summary="A reference to an object defined later is a lambda resolved after every module loads, and one that does not resolve fails the check.",
    because=(features.all_objects,),
    options=("Moving every object two guides share into one module, to break the import cycle",),
    tests=(F + "guides/expected/check.txt",),
)
elements_are_values = Decision(
    summary="Elements are values inside an object's field, with no name, reached through the object that holds them.",
    because=(features.all_objects, facts.context_cost),
    options=("Every point of a guide as a named object",),
    text=("Naming every point would multiply names nobody references and every query would list them.",),
    tests=(F + "guides/expected/list-section.txt",),
)
token_estimate = Decision(
    summary="Tokens are estimated as UTF-8 bytes divided by 4, rounded up, so every language's copy reports the same size.",
    because=(features.measured, fixtures_define),
    options=("A real tokenizer",),
    text=("A tokenizer is not in either standard library and differs from model to model.",),
)
rollup = Decision(
    summary="A dependency between parts of different wholes must be repeated by the parts just below their nearest common whole, so each level's picture is the roll-up of the level below.",
    because=(features.one_command,),
    options=("Dependencies declared only at the level a writer happens to know",),
    tests=(F + "clean/expected/area-web.txt", F + "clean/expected/area-cart.txt", F + "clean/expected/area-store.txt"),
)
home_area = Decision(
    summary="An object belongs to the area of the module owning the file it is defined in, unless that module owns the knowledge package itself.",
    because=(features.mapped,),
    options=("Areas by references alone, which left a guide's sections in the whole system",),
    tests=(F + "clean/expected/area-system.txt", F + "guides/expected/area-system.txt"),
)
derived_status = Decision(
    summary="Whether a criterion is met is derived from the tests it names and never stored.",
    because=(features.needs_below,),
    options=("A passed status recorded on each criterion or test case",),
    text=("A stored status is runtime state that is false a month later, while a derived one is recomputed on every run.",),
    tests=(F + "clean/expected/requirements.txt", F + "clean/expected/requirements-leaving.txt", F + "clean/expected/requirements-not.txt"),
)
warnings_listed = Decision(
    summary="Every warning is listed on its own line in every briefing, while failures are only counted.",
    because=(features.inferred_warned, facts.postponed),
    options=("Warnings counted like failures, with the details left to `check`",),
    tests=(F + "migrating/expected/check.txt",),
)
commands_beside_code = Decision(
    summary="Each command's usage and one-sentence description are registered beside its code, and `help` prints them.",
    because=(features.all_objects,),
    options=("A table of commands in the guide",),
    text=("A table beside the code is a copy that a change to a command forgets.",),
    tests=(F + "clean/expected/help.txt", F + "clean/expected/unknown.txt"),
)
plain_overwrite = Decision(
    summary="Updating a project's meta-code is a plain overwrite, because the project's own classes and settings live in its own files.",
    because=(features.updated,),
    options=("A copy each project patches",),
    text=("A patched copy drifts from every other project and from the fixtures.",),
)
tests_on_claims_only = Decision(
    summary="Only verifiable claim classes (criterion, quality, constraint, scenario, concept, decision and rule) carry `tests`, never modules.",
    because=(features.admitted, features.anchored_tests),
    options=(
        "Allowing `Module` to hold `tests`",
        "Creating a separate architecture object for each internal helper function's unit tests",
    ),
    text=(
        "A module is a structural noun rather than a claim, so `Module.tests` becomes a catch-all drawer that defeats anti-bloat.",
        "Tests for internal helpers belong on the boundary or on the claim the helper serves, so retiring the claim retires them too.",
    ),
    tests=(F + "clean/expected/types.txt", F + "broken/expected/check.txt"),
)
lightweight_test_guard = Decision(
    summary="Orphan and fake test paths are checked by a lightweight rule over declared globs with optional `unmigrated` prefixes, rather than parsing runner configs or scanning the whole tree.",
    because=(features.orphan_tests_fail, features.legacy_tests_warned, product.fast_gate),
    options=(
        "Scanning the whole repository or parsing test-runner configuration to catch hidden tests outside the test directory",
    ),
    text=(
        "Agents follow the declared test layout and fail by forgetting to anchor or retire tests, not by hiding them, so heavy defensive scanning would slow the gate without matching the real risk.",
    ),
    tests=(F + "broken/expected/check.txt", F + "migrating/expected/check.txt"),
)
