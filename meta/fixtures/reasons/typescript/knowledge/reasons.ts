import {
  Concept,
  Criterion,
  DirectoryFileLimit,
  EveryFileIsDocument,
  EveryFileIsUsed,
  EveryPathHasPart,
  EveryTestIsReferenced,
  FileLineLimit,
  Fact,
  Feature,
  Goal,
  Guide,
  Module,
  Page,
  Problem,
  Quality,
  QualityKind,
  Situation,
  Standard,
  Story,
  User,
  control,
} from "./_meta/index.ts";

export class OwnLines extends FileLineLimit {}

export class Area extends Module {
  override check() {
    return [];
  }
}

export const slow = new Problem({ summary: "Changing the shop takes too long" });
export const used = new Situation({ summary: "An agent reads the repository" });
export const change = new Goal({ summary: "Changing the shop stays cheap", solves: [slow] });
export const fast = new Quality({
  summary: "A change reaches a shopper quickly",
  kind: QualityKind.MAINT,
  target: "Within a day",
  refines: change,
});
export const safe = new Quality({
  summary: "A mistake fails where it is cheapest to see",
  kind: QualityKind.MAINT,
  target: "A misspelt name fails to compile",
  refines: fast,
});
export const rerun = new Quality({
  summary: "Running again computes only what changed",
  kind: QualityKind.PERF,
  target: "A rerun costs under a tenth of the first run",
  refines: fast,
});
export const cheap = new Quality({
  summary: "Checks are cheap to run",
  kind: QualityKind.PERF,
  target: "Under a second",
});
export const broad = new Quality({
  summary: "The shop is pleasant to work on",
  kind: QualityKind.MAINT,
  target: "Unmeasured",
});
export const mechanism = new Fact({ summary: "A typed name cannot be misspelt" });

export const developer = new User({ summary: "A person who changes the shop" });
export const changing = new Feature({ summary: "Changing the shop", serves: [change] });
export const edit = new Story({
  summary: "Change the shop",
  of: changing,
  user: developer,
  want: "Change it",
  so_that: "Shoppers get it",
});
export const edited = new Criterion({
  summary: "A change reaches the shop",
  of: edit,
  manual: "Make a change and load the shop",
});

export const typed = new Concept({
  summary: "Names are typed",
  rule: "Type every name.",
  because: [safe, mechanism],
  why: "An untyped name takes any value, so a misspelt one reaches the shop instead of failing to compile.",
});
export const named = new Concept({
  summary: "Outputs are named",
  rule: "Name every output.",
  because: [safe],
  why: "An unnamed output is found only by its shape, so a change to one breaks another unnoticed.",
});
export const shared = new Concept({
  summary: "A second run borrows the first",
  rule: "Borrow results.",
  because: [rerun],
  why: "Running the same input twice would pay for the work again, so a rerun would cost as much as the first run.",
});
export const vague = new Concept({
  summary: "Cite the whole need",
  rule: "Cite what is split.",
  because: [fast],
  why: "A rule that cites the whole need cannot be judged when one of its parts changes.",
});
export const doubled = new Concept({
  summary: "Cite a need and its part",
  rule: "Cite both.",
  because: [rerun, fast],
  why: "A rule that cites a need and its part names one dimension twice, so the reader cannot tell which it rests on.",
});
export const loose = new Concept({
  summary: "Cite a need and a part of a part",
  rule: "Cite both.",
  because: [fast, safe],
  why: "A rule that cites a need and a part of a part names one dimension twice, so the reader cannot tell which it rests on.",
});
export const cache = new Concept({
  summary: "Results are keyed by content",
  rule: "Key by content.",
  because: [cheap],
  why: "A result keyed by anything else is returned for the wrong input, so the rerun differs from the first.",
});
export const builds_on_cache = new Concept({
  summary: "Only what changed is run",
  rule: "Run what changed.",
  because: [cheap, cache],
  why: "Running what did not change costs the full run again, so checks stop being cheap.",
});
export const pleasant_one = new Concept({
  summary: "One pleasant thing",
  rule: "Be pleasant.",
  because: [broad],
  why: "A shop that is unpleasant to work on is changed less often, so its quality drifts.",
});
export const pleasant_two = new Concept({
  summary: "Another pleasant thing",
  rule: "Be pleasant.",
  because: [broad],
  why: "A shop that is unpleasant to work on is changed less often, so its quality drifts.",
});
export const pleasant_three = new Concept({
  summary: "A third pleasant thing",
  rule: "Be pleasant.",
  because: [broad],
  why: "A shop that is unpleasant to work on is changed less often, so its quality drifts.",
});
export const pleasant_four = new Concept({
  summary: "A fourth pleasant thing",
  rule: "Be pleasant.",
  because: [broad],
  why: "A shop that is unpleasant to work on is changed less often, so its quality drifts.",
});
export const shared_fact = new Concept({
  summary: "One mechanism, second user",
  rule: "Use it.",
  because: [mechanism, edited],
  why: "A second mechanism for the same thing would have to be kept beside the first.",
});
export const third_user = new Concept({
  summary: "One mechanism, third user",
  rule: "Use it.",
  because: [mechanism, edited],
  why: "A second mechanism for the same thing would have to be kept beside the first.",
});
export const fourth_user = new Concept({
  summary: "One mechanism, fourth user",
  rule: "Use it.",
  because: [mechanism, edited],
  why: "A second mechanism for the same thing would have to be kept beside the first.",
});
export const bad_when = new Guide({
  title: "Bad when",
  summary: "A number is no situation",
  when: [5] as any,
  serves: [rerun],
});
export const area = new Area({
  summary: "Application code",
  because: [
    typed,
    named,
    shared,
    vague,
    doubled,
    loose,
    pleasant_one,
    pleasant_two,
    pleasant_three,
    pleasant_four,
    cache,
    builds_on_cache,
    shared_fact,
    third_user,
    fourth_user,
  ],
  satisfies: [safe, rerun, cheap, broad, edit],
});
export const readme = new Page({
  path: "README.md",
  when: used,
  title: "Reasons",
  summary: "Fixture readme",
});
export const lines = new FileLineLimit({ summary: "Code stays short", globs: ["**/*.py"] });
export const entries = new DirectoryFileLimit({ summary: "Directories stay small" });
export const documents = new EveryFileIsDocument({ summary: "Documents stay registered" });
export const used_files = new EveryFileIsUsed({ summary: "Code stays used" });
export const tests_named = new EveryTestIsReferenced({ summary: "Tests stay claimed", glob: "tests/**" });
export const paths = new EveryPathHasPart({ summary: "Paths stay owned", exclude: ["README.md", "knowledge/**"] });
export const own_lines = new OwnLines({ summary: "A project's own rule", globs: ["**/*.py"] });
export const host_free = new Standard({
  summary: "No host in the repository",
  rule: "Bind every host outside Git.",
  because: [control.machine_apart],
  why: "A host committed to the repository binds every other machine to it, and a session then asks for what it could have found.",
});
export const catch_all = new Standard({
  summary: "Cite staying under control as a whole",
  rule: "Stay under control.",
  because: [control.under_control],
  why: "A rule that names the whole of control cannot say which dimension it keeps, so no change can tell whether it still holds.",
});
