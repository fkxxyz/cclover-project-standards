import {
  Constraint,
  Criterion,
  Decision,
  Fact,
  Feature,
  Goal,
  Module,
  Quality,
  QualityKind,
  Rejected,
  Story,
  User,
  field,
} from "./_meta/index.ts";

export class Part extends Module.with({ paths: field<readonly string[]>([]) }) {
  override check(): string[] {
    return [];
  }

  override owns(path: string): number {
    return Math.max(
      0,
      ...this.paths.filter((p) => path === p || path.startsWith(p + "/")).map((p) => p.length),
    );
  }
}

export const user = new User({ summary: "A person using the app" });
export const goal = new Goal({ summary: "Keep the app fast" });
export const fast = new Quality({
  summary: "Answers stay under a second",
  kind: QualityKind.PERF,
  target: "Under one second",
  refines: goal,
});
export const feature = new Feature({ summary: "Serving pages", serves: [goal] });
export const story = new Story({
  summary: "See a page",
  of: feature,
  user,
  want: "Open a page",
  so_that: "The shopper sees the shelves",
});
export const shown = new Criterion({ summary: "The page shows", of: story, manual: "Open the page" });
export const fact = new Fact({ summary: "A local file reads faster than a call" });
export const constraint = new Constraint({
  summary: "Reads stay local",
  because: [fast],
  why: "A remote read would miss the one-second target.",
});
export const decision = new Decision({
  summary: "Reads come from one file",
  because: [constraint],
  why: "One file keeps every answer local and fast.",
  options: [
    new Rejected("Call a service", "A call adds a network round trip to every answer."),
  ],
});
export const parent = new Part({
  summary: "The whole app",
  paths: [
    "src",
    "knowledge/views.py",
    "knowledge/views.ts",
    "knowledge/model.py",
    "knowledge/model.ts",
  ],
  satisfies: [story],
});
export const child = new Part({
  summary: "The child page",
  paths: ["src/child.py", "knowledge/child_rule.py", "knowledge/child_rule.ts"],
  parent,
  satisfies: [story],
});
export const bare = new Part({
  summary: "The bare part",
  paths: ["src/bare.py", "knowledge/bare_rule.py", "knowledge/bare_rule.ts"],
  parent,
});
export const leaf = new Part({
  summary: "The leaf part",
  paths: ["src/leaf.py"],
  parent: bare,
});
