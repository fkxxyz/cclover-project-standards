import {
  Actor,
  Concept,
  Constraint,
  Criterion,
  Debt,
  Decision,
  DirectoryFileLimit,
  EveryFileIsDocument,
  EveryPathHasPart,
  Evidence,
  Fact,
  Feature,
  FileLineLimit,
  Goal,
  GovernanceKind,
  Module,
  Node,
  Oversize,
  Page,
  Problem,
  Quality,
  Rejected,
  Scenario,
  Situation,
  Standard,
  Story,
  Strategy,
  Term,
  User,
} from "./_meta/index.ts";

class ValueError extends Error {}

export class CodeDir extends Module {
  override check() {
    return [];
  }

  override owns(path: string): number {
    return path.startsWith("src/") ? 3 : 0;
  }
}

export class BrokenWarn extends Module {
  override check() {
    return [];
  }

  override warn(): never {
    throw new ValueError("boom");
  }
}

export class UserActor extends Actor {
  override check() {
    return [];
  }
}

export const bloat = new Problem({ summary: "Files and folders grow without bound" });
export const fast = new Quality({ summary: "Checks stay fast", target: "Under 1 second" });
export const used = new Situation({ summary: "An agent checks the repository" });
export const measured = new Evidence({
  summary: "A measurement and the notes beside it",
  material: "docs/measured.md",
});
export const one_file = new Fact({ summary: "One file keeps distribution simple" });
export const no_deps = new Constraint({
  summary: "Standard library only",
  because: [fast],
  why: "A dependency outside the standard library would slow every check and ship with the product.",
});
export const goal = new Goal({ summary: "Keep structure bounded", solves: [bloat] });
export const developer = new User({ summary: "A person who grows the code" });
export const bounding = new Feature({ summary: "Bounding the structure", serves: [goal] });
export const bounded = new Story({
  summary: "Grow without bloat",
  of: bounding,
  user: developer,
  want: "Be told of bloat",
  so_that: "Changes stay small",
});
export const told = new Criterion({
  summary: "Bloat fails the check",
  of: bounded,
  manual: "Grow a file past the limit",
});
export const rule = new Standard({
  summary: "Bounded",
  rule: "Run checks before commit.",
  because: [fast],
  why: "A check before commit finds growth before a later session has to hold it all.",
  kind: GovernanceKind.KNOWLEDGE,
});
export const user = new UserActor({ summary: "Developer" });
export const strategy = new Strategy({
  summary: "Enforce limits in the gate",
  because: [goal, no_deps, fast],
  why: "The gate enforces the limits so no change waits for a reviewer to notice growth.",
});
export const practice = new Concept({
  summary: "Keep modules small",
  rule: "Split large modules.",
  because: [fast],
  why: "A module over the limit is split before a reader has to hold it all.",
});
export const catch_all = new Concept({
  summary: "Everything is kept in one place",
  rule: "Keep one place.",
  because: [told],
  why: "Two places holding the same rule drift apart, so the rule is kept in one.",
});
export const first_rule = new Standard({
  summary: "First",
  rule: "Keep one place.",
  because: [catch_all],
  why: "A rule kept in one place is read once instead of in each file that repeats it.",
});
export const second_rule = new Standard({
  summary: "Second",
  rule: "Keep one place.",
  because: [catch_all],
  why: "A rule kept in one place is read once instead of in each file that repeats it.",
});
export const third_rule = new Standard({
  summary: "Third",
  rule: "Keep one place.",
  because: [catch_all],
  why: "A rule kept in one place is read once instead of in each file that repeats it.",
});
export const area = new CodeDir({
  entries: ["src/**"],
  summary: "Application code",
  because: [practice, strategy, measured],
  satisfies: [fast, bounded],
});
export const raising_warn = new BrokenWarn({ summary: "Broken warn hook", satisfies: [bounded] });
export const flow = new Scenario({ summary: "Check runs", involves: [user, area], serves: [told] });
export const node = new Node({ summary: "Workstation", runs: [area] });
export const decided_long = new Decision({
  summary: "Single file kept for packaging",
  because: [one_file, told],
  why: "One file keeps distribution simple, so a second file would cost a packaging step.",
  options: [new Rejected("Split", "A split loses the single-file package the tool installs.")],
});
export const stale_decision = new Decision({
  summary: "Old exemption",
  because: [one_file, told],
  why: "The file is already within the limit, so the exemption it holds would hide nothing.",
  options: [new Rejected("None", "Without the exemption the file would fail the limit it is already within.")],
});
export const decided_flat = new Decision({
  summary: "Flat plugin folder by convention",
  because: [one_file, told],
  why: "The loader reads every plugin by its path in one flat folder.",
  options: [new Rejected("Nested", "A nested folder hides the plugins the loader reads by name.")],
});
export const split_indebted = new Debt({ summary: "Split src/indebted.py", concerns: [area] });
export const split_flat = new Debt({ summary: "Group flat_indebted by domain", concerns: [area] });
export const term = new Term({ summary: "Entry: a direct child file or directory" });
export const readme = new Page({
  path: "README.md",
  when: used,
  title: "Limits",
  summary: "Fixture readme",
});

export const file_lines = new FileLineLimit({
  summary: "Python files stay bounded",
  globs: ["src/**/*.py"],
  whitelist: {
    "src/decided.py": decided_long,
    "src/indebted.py": new Oversize(split_indebted, 850),
    "src/bad_exempt.py": "convenient" as any,
    "src/small.py": new Oversize(split_indebted, 10),
    "src/gone.py": stale_decision,
    "src/g*.py": new Oversize(split_indebted, 900),
    "src/grown.py": new Oversize(split_indebted, 820),
    "src/hard.py": new Oversize(decided_long, 810),
    "src/shrunk.py": new Oversize(split_indebted, 850),
    "src/uncounted.py": split_indebted as any,
  },
});
export const dir_entries = new DirectoryFileLimit({
  summary: "Directories stay bounded",
  exclude: ["knowledge/**"],
  whitelist: {
    flat_decided: decided_flat,
    flat_indebted: split_flat,
  },
});
export const docs_guarded = new EveryFileIsDocument({
  summary: "Markdown files stay registered unless whitelisted with a reason",
  whitelist: {
    "excluded/**": decided_flat,
    "docs/decided.md": decided_long,
    "docs/indebted.md": split_indebted,
    "docs/bad.md": "convenient" as any,
    "docs/missing.md": stale_decision,
  },
});
export const paths_guarded = new EveryPathHasPart({
  summary: "Tracked top-level paths belong to a module",
  exclude: ["knowledge/**", "README.md", "docs/**", "excluded/**", "flat_soft/**"],
  whitelist: {
    flat_decided: decided_flat,
    flat_indebted: split_flat,
  },
});
