import { Case, Code, Guide, Measure, Point, Question, Rejected, Section, Step } from "../_meta/index.ts";
import { helped, ordered } from "../needs.ts";
import * as facts from "./facts.ts";
import * as hand from "./hand.ts";
import * as reporting from "./reporting.ts";

export const working = new Guide({
  summary: "The order of a change, and the restraint it keeps.",
  when: facts.changing,
  title: "Working",
  why: ["A change made in the wrong order is redone.", facts.memory],
  serves: [ordered, helped],
});

export const order = new Section({
  of: working,
  summary: "Order",
  items: [
    "Keep it proportionate.",
    new Step("Name the delta.", { how: "Say what became true or false." }),
    new Step("Rewrite the smallest section.", {
      more: ["Delete what is false.", "Write the state, not the change."],
      see: () => reporting.form,
    }),
    new Case("A document is too rotten to rewrite", "Report it as a finding", { see: hand.the_rule }),
    new Case("The change is cheap", "Make it"),
  ],
});

export const restraint = new Section({
  of: working,
  summary: "Restraint",
  items: [new Point("Later is nobody.", { why: facts.memory })],
});

export const doubts = new Section({
  of: restraint,
  summary: "Doubts",
  items: [new Question("Where did I take the cheap path?", { more: ["A copy.", "A flag."] })],
});

export const weighed = new Section({
  of: working,
  summary: "Weighed",
  items: [
    new Rejected("Move the bars", "It tests the alpha's boundaries as well as its timing."),
    new Rejected("A random draw", "It needs a seed to reproduce."),
    new Measure("Recomputing history after a deploy", 23, {
      unit: "s",
      method: "Six years of minute bars",
    }),
    new Measure("Agreement with the plain run", "floating precision"),
    new Code("yaml", ["run: fast", "steps: 3"]),
    new Code("python", ["for i in range(3):", "    print(i)"]),
  ],
});

export const optional = new Section({
  of: working,
  summary: "Optional",
  opens: "the optional case holds",
  items: ["Optional content."],
});
