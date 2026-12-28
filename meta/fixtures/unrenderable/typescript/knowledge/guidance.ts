import { Guide, Module, Quality, Rule, Section, Situation } from "./_meta/index.ts";

export const working = new Situation({ summary: "An agent works here." });
export const measured = new Quality({ summary: "What a guide prints is measured", target: "Every guide" });

class Part extends Module {
  override check() {
    return [];
  }
}

export const part = new Part({ summary: "Prints the guides", satisfies: [measured] });
export const nested = new Guide({
  summary: "Holds a tuple inside its items.",
  title: "Nested",
  when: working,
  serves: [measured],
});
export const steps = new Section({ summary: "Steps", of: nested, items: ["Look.", ["Then act.", "Then stop."] as any] });

/** The guide is printed by a project's own check. */
class Printed extends Rule {
  override check(): string[] {
    return nested.markdown() ? [] : ["prints nothing"];
  }
}

export const printed = new Printed({
  summary: "The guide prints.",
  because: [measured],
  why: "A guide whose own rendering fails is caught by the project's check before any reader opens it.",
});
