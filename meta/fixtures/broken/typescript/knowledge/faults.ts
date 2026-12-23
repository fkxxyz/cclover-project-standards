import {
  Concept,
  Debt,
  Decision,
  EveryTestIsReferenced,
  Module,
  Placement,
  Rule,
  Scenario,
  Term,
  field,
} from "./_meta/index.ts";

class ValueError extends Error {}

export class Probe extends Module.with({
  how: field<string>(),
}) {
  override async check() {
    if (this.how === "raise") {
      throw new ValueError("boom");
    }
    if (this.how === "sleep") {
      await new Promise((resolve) => setTimeout(resolve, 2000));
    }
    return this.how === "fail" ? ["the code disagrees"] : [];
  }
}

export class Bare extends Rule {
  override check() {
    return [];
  }

  detail() {
    return ["old"];
  }
}

export class Noted extends Term.with({
  about: field<unknown>(),
}) {}

export const one = new Term({ summary: "Bound to two names" });
export const two = one;
export const debt = new Debt({
  summary: "Names an object nothing binds",
  concerns: [new Term({ summary: "Reachable only through the debt" })],
});
export const bare = new Bare({ summary: "A rule whose class gives no reason and which names none" });
export const idle = new Concept({
  summary: "No module follows it and it gives no reason",
  rule: "Nothing obeys this.",
  because: [],
});
export const lonely = new Decision({
  summary: "Nothing rests on it",
  because: [],
  options: [],
  tests: ["tests/missing.py", "HAND.md"],
});
export const first: Decision = new Decision({
  summary: "Rests on the second",
  because: [() => second],
  options: [],
});
export const second: Decision = new Decision({
  summary: "Rests on the first",
  because: [first],
  options: [],
});
export const failing = new Probe({ summary: "Disagrees with the code", how: "fail" });
export const raising = new Probe({ summary: "Raises", how: "raise" });
export const slow = new Probe({ summary: "Takes too long", how: "sleep" });
export const fine = new Probe({ summary: "Agrees", how: "ok", parent: failing });
export const whole = new Probe({ summary: "A whole", how: "ok" });
export const inside = new Probe({
  summary: "Its part, wrongly the whole's dependency's user",
  how: "ok",
  parent: whole,
  depends_on: [whole],
});
export const home = new Probe({ summary: "Holds a part that reaches outside it", how: "ok" });
export const away = new Probe({ summary: "Another whole", how: "ok" });
export const deep = new Probe({
  summary: "Reaches into away without home saying so",
  how: "ok",
  parent: home,
  depends_on: [away],
});
export const left: Probe = new Probe({ summary: "Depends on right", how: "ok", depends_on: [() => right] });
export const right: Probe = new Probe({ summary: "Depends on left", how: "ok", depends_on: [left] });
export const noted = new Noted({
  summary: "Holds an object in a field its class gives no relation",
  about: whole,
});
export const stray = new Scenario({ summary: "Involves no module", involves: [] });
export const misplaced_scenario = new Scenario({
  summary: "Serves a module instead of a requirement",
  involves: [whole],
  serves: [whole],
});
export const all_tests = new EveryTestIsReferenced({
  summary: "Every test file is referenced",
  because: [whole],
  glob: "tests/**/test_*.py",
});
export const missing_place = new Placement({
  summary: "Points to a missing folder",
  path: "missing_dir",
  because: [whole],
});
