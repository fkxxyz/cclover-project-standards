import { Guide, Rule, Section, Situation } from "./_meta/index.ts";

export const working = new Situation({ summary: "An agent works here." });
export const nested = new Guide({ summary: "Holds a tuple inside its items.", title: "Nested", when: working });
export const steps = new Section({ summary: "Steps", of: nested, items: ["Look.", ["Then act.", "Then stop."] as any] });

/** The guide is printed by a project's own check. */
class Printed extends Rule {
  static override class_reason = "A project may measure what a guide prints.";

  override check(): string[] {
    return nested.markdown() ? [] : ["prints nothing"];
  }
}

export const printed = new Printed({ summary: "The guide prints." });
