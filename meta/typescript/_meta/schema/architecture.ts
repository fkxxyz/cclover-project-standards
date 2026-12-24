/** The software architecture: constraints, actors, strategies, modules and what else arc42 asks for. */

import { field } from "../core/fields.ts";
import { missingPath, normRel } from "../core/files.ts";
import {
  COMPOSITION,
  CodeObject,
  KnowledgeObject,
  RESTS_ON,
  SATISFY,
  TRACE,
  USE,
  many,
  registerClass,
  resolve,
  type Ref,
} from "../core/model.ts";
import { Rejected } from "../core/elements.ts";
import { pathMod } from "../core/node.ts";
import { currentGraph } from "../core/runtime.ts";
import { Criterion, Feature, Quality, Story } from "./requirements.ts";

export type ReasonItem = Ref<KnowledgeObject>;

export class Constraint extends KnowledgeObject.with(
  {
    because: field<readonly ReasonItem[]>(),
    tests: field<readonly string[]>([]),
  },
  { relations: { because: RESTS_ON } },
) {
  static override question = "What may the design not choose freely, and why?";
  static override chapter = [2];
  static override collect = true;
  static override reasoned = "because";
  static override anywhere = true;
}
registerClass(Constraint);

export abstract class Actor extends CodeObject.with(
  {
    uses: field<readonly Ref<KnowledgeObject>[]>([]),
  },
  { relations: { uses: RESTS_ON } },
) {
  static override question =
    "Who or what outside the system exchanges information with it, never those who build or maintain it?";
  static override chapter = [3];
}
registerClass(Actor);

export class Strategy extends KnowledgeObject.with(
  {
    because: field<readonly ReasonItem[]>(),
  },
  { relations: { because: RESTS_ON } },
) {
  static override question = "Which fundamental approach shapes the system, and what does it rest on?";
  static override chapter = [4];
  static override collect = true;
  static override reasoned = "because";
  static override grounded = true;
  static override anywhere = true;
}
registerClass(Strategy);

export abstract class Module extends CodeObject.with(
  {
    parent: field<Ref<Module> | null>(null),
    depends_on: field<readonly Ref<KnowledgeObject>[]>([]),
    because: field<readonly ReasonItem[]>([]),
    satisfies: field<readonly Ref<KnowledgeObject>[]>([]),
  },
  {
    relations: {
      parent: COMPOSITION,
      depends_on: USE,
      because: RESTS_ON,
      satisfies: SATISFY,
    },
  },
) {
  static override question = "What is this part of the system responsible for? (the summary)";
  static override chapter = [5];
  static override acyclic = true;

  owns(_path: string): number {
    return 0;
  }
}
registerClass(Module);

export class Scenario extends KnowledgeObject.with(
  {
    involves: field<readonly Ref<KnowledgeObject>[]>(),
    serves: field<readonly Ref<KnowledgeObject>[]>([]),
    tests: field<readonly string[]>([]),
  },
  { relations: { involves: RESTS_ON, serves: RESTS_ON } },
) {
  static override question = "How do the parts interact at runtime in an important case?";
  static override chapter = [6];
  static override reasoned = "serves";
  static override grounded = true;

  override check(): string[] {
    const names = currentGraph().nameOf;
    return many(this.serves)
      .map(resolve)
      .filter((t): t is KnowledgeObject => t instanceof KnowledgeObject)
      .filter((t) => !(t instanceof Feature || t instanceof Story || t instanceof Criterion || t instanceof Quality))
      .map((t) => `serves ${names.get(t)}: a Scenario's \`serves\` names only a Feature, Story, Criterion or Quality`);
  }
}
registerClass(Scenario);

export class Node extends KnowledgeObject.with(
  {
    runs: field<readonly Ref<KnowledgeObject>[]>([]),
  },
  { relations: { runs: RESTS_ON } },
) {
  static override question = "What role does a machine play when the system is deployed? (bound values stay in Environment)";
  static override chapter = [7];
}
registerClass(Node);

export class Concept extends KnowledgeObject.with(
  {
    rule: field<string>(),
    because: field<readonly ReasonItem[]>(),
    tests: field<readonly string[]>([]),
  },
  { relations: { because: RESTS_ON } },
) {
  static override question = "Which practice do many modules follow, and what does it require?";
  static override chapter = [8];
  static override collect = true;
  static override reasoned = "because";
  static override grounded = true;

  override prose(): string[] {
    return [this.rule, ...super.prose()];
  }

  override binding(): string[] {
    return [this.rule];
  }
}
registerClass(Concept);

export class Decision extends KnowledgeObject.with(
  {
    because: field<readonly ReasonItem[]>(),
    options: field<readonly (string | Rejected | Ref<KnowledgeObject>)[]>(),
    tests: field<readonly string[]>([]),
  },
  { relations: { because: RESTS_ON, options: TRACE } },
) {
  static override question = "What was chosen, among which options, and because of which premises?";
  static override chapter = [9];
  static override collect = true;
  static override acyclic = true;
  static override reasoned = "because";
  static override grounded = true;

  override binding(): string[] {
    const rejected = this.options.map((raw) => {
      const o = resolve(raw);
      if (typeof o === "string") return o;
      if (o instanceof Rejected) return `${o.option} (${o.why})`;
      return (o as KnowledgeObject).summary;
    });
    return rejected.length ? [`rejected: ${rejected.join("; ")}`] : [];
  }
}
registerClass(Decision);

export class Debt extends KnowledgeObject.with(
  {
    concerns: field<readonly Ref<KnowledgeObject>[]>(),
  },
  { relations: { concerns: RESTS_ON } },
) {
  static override question = "What known cost is carried, and when is it worth paying?";
  static override chapter = [11];
  static override cascades = false;
}
registerClass(Debt);

export class Term extends KnowledgeObject {
  static override question = "What does a word mean in this project?";
  static override chapter = [12];
  static override anywhere = true;
}
registerClass(Term);

export class Evidence extends KnowledgeObject.with({
  material: field<string>(),
}) {
  static override question = "What measurement or finding supports a decision?";
  static override collect = true;
  static override acyclic = true;
  static override cascades = false;

  override check(): string[] {
    return missingPath(this.material);
  }

  override coveredPaths(): string[] {
    const material = normRel(this.material);
    // the entry's own directory: beside `topic.md` the directory `topic/`, around `topic/README.md` that directory
    const home =
      pathMod.basename(material) === "README.md"
        ? pathMod.dirname(material)
        : material.slice(0, material.length - pathMod.extname(material).length);
    return [material, (home || ".") + "/"];
  }
}
registerClass(Evidence);

export function rootOf(mod: Module): Module {
  let cur = mod;
  while (resolve(cur.parent) instanceof Module) {
    cur = resolve(cur.parent) as Module;
  }
  return cur;
}

export function above(mod: Module): Module[] {
  const out: Module[] = [];
  let cur = mod;
  while (resolve(cur.parent) instanceof Module) {
    cur = resolve(cur.parent) as Module;
    out.push(cur);
  }
  return out;
}
