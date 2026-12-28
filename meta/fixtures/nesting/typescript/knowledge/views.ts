import { Criterion, Feature, Goal, Module, Quality, QualityKind, Situation, Story, User, field } from "./_meta/index.ts";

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

export const user = new User({ summary: "A person who buys" });
export const moment = new Situation({ summary: "The buyer pays" });
export const sell = new Goal({ summary: "Sell goods" });
export const fast = new Quality({
  summary: "Checkout stays quick",
  kind: QualityKind.PERF,
  target: "Under 300 ms",
  refines: sell,
});
export const quick = new Quality({
  summary: "The first page loads quickly",
  kind: QualityKind.PERF,
  target: "Under 100 ms",
  refines: fast,
});
export const cheap = new Quality({
  summary: "Keeping it cheap to run",
  kind: QualityKind.PERF,
  target: "Under a cent",
});
export const safe = new Quality({
  summary: "Checkout stays safe",
  kind: QualityKind.SEC,
  target: "Under one breach",
  refines: sell,
});
export const buying = new Feature({ summary: "Buying goods", serves: [sell] });
export const pay = new Story({
  summary: "Pay for goods",
  of: buying,
  user,
  situation: moment,
  want: "Pay in one page",
  so_that: "Leaving costs nothing",
});
export const seen = new Criterion({
  summary: "The payment shows",
  of: pay,
  manual: "Look at the receipt",
});
export const root = new Part({
  summary: "The shop root",
  paths: [
    "src",
    "knowledge/views.py",
    "knowledge/views.ts",
    "knowledge/root_rule.py",
    "knowledge/root_rule.ts",
  ],
  satisfies: [pay],
});
export const part = new Part({
  summary: "The quick part",
  paths: ["src/part.py", "knowledge/part_rule.py", "knowledge/part_rule.ts"],
  entries: ["src/part.py"],
  parent: root,
  satisfies: [quick, safe],
});
