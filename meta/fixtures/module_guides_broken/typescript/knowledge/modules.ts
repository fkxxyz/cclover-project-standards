import {
  Actor,
  Concept,
  Constraint,
  Criterion,
  Debt,
  Decision,
  EveryPathHasPart,
  Fact,
  Feature,
  Goal,
  GovernanceKind,
  Module,
  Node,
  Placement,
  Problem,
  Quality,
  Rejected,
  Scenario,
  Section,
  Source,
  Standard,
  Story,
  Strategy,
  Term,
  User,
  field,
} from "./_meta/index.ts";

export class DirModule extends Module.with({
  prefix: field<string>(),
}) {
  override check(): string[] {
    return [];
  }

  override owns(path: string): number {
    return path.startsWith(this.prefix) ? this.prefix.length : 0;
  }
}

export class DevActor extends Actor {
  override check(): string[] {
    return [];
  }
}

export const blind = new Problem({ summary: "Large modules lack guides" });
export const direct = new Quality({ summary: "Direct lookup", target: "Under two queries" });
export const fact = new Fact({ summary: "Checks run on every commit" });
export const no_deps = new Constraint({ summary: "Standard library only", because: [direct] });
export const goal = new Goal({ summary: "Keep modules navigable", solves: [blind] });
export const user = new User({ summary: "Operator" });
export const feat = new Feature({ summary: "Core", serves: [goal] });
export const story = new Story({
  summary: "Run core",
  of: feat,
  user,
  want: "Run core reliably",
  so_that: "Work completes",
});
export const crit = new Criterion({ summary: "Core works", of: story, manual: "Run core" });
export const std = new Standard({
  summary: "Read guide",
  rule: "Read the guide first.",
  because: [direct],
  kind: GovernanceKind.WORKFLOW,
});
export const kn_std = new Standard({
  summary: "Keep knowledge checked",
  rule: "Keep checks green.",
  because: [direct],
  kind: GovernanceKind.KNOWLEDGE,
});
export const layout = new Placement({
  summary: "Source lives under src/",
  path: "src/",
  because: [direct],
});
export const actor = new DevActor({ summary: "Operator" });
export const strat = new Strategy({ summary: "Check guides", because: [goal, no_deps, direct] });
export const concept = new Concept({ summary: "Verify refs", rule: "Cite real paths.", because: [direct] });
export const dec = new Decision({
  summary: "Keep default threshold",
  because: [fact, crit],
  options: [new Rejected("No gate", "Guides would be skipped.")],
});
export const big = new DirModule({
  summary: "Big module with no guide",
  prefix: "src/big/",
  because: [concept, strat, dec],
  satisfies: [direct, story],
});
export const prose_only = new DirModule({
  summary: "Module with prose-only guide",
  prefix: "src/prose_only/",
  satisfies: [story],
  entries: ["src/prose_only/**"],
});
export const bad_refs = new DirModule({
  summary: "Module with broken code references",
  prefix: "src/bad_refs/",
  satisfies: [story],
  entries: ["src/bad_refs/**"],
});
export const other = new DirModule({
  summary: "Separate module",
  prefix: "src/other/",
  satisfies: [story],
  entries: ["src/other/**"],
});
export const flow = new Scenario({ summary: "Core runs", involves: [actor, big], serves: [crit] });
export const node = new Node({ summary: "Host", runs: [big] });
export const debt = new Debt({ summary: "Add guide", concerns: [big] });
export const term = new Term({ summary: "Guide: sections attached to a module" });

export const prose_section = new Section({
  summary: "Overview",
  of: prose_only,
  items: ["Only prose with no code reference."],
});
export const bad_section = new Section({
  summary: "Broken code map",
  of: bad_refs,
  items: [
    new Source("src/bad_refs/missing.py", { role: "Missing file" }),
    new Source("src/bad_refs/app.py", { role: "Wrong symbol", symbol: "ghost_fn" }),
    new Source("src/bad_refs/", { role: "Symbol on directory", symbol: "real_fn" }),
    new Source("src/other/other.py", { role: "File outside module" }),
    new Source("src/bad_refs/app.py"),
  ],
});
export const paths_guarded = new EveryPathHasPart({
  summary: "Top-level paths belong to a module",
  exclude: ["knowledge/**"],
});
