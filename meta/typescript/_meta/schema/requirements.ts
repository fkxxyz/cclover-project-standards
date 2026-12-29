/** Requirements and facts: what the product must do or be, and for whom, never how. */

import { field } from "../core/fields.ts";
import { isFile, readText } from "../core/files.ts";
import {
  APPLIES_TO,
  COMPOSITION,
  Kind,
  KnowledgeObject,
  REFINE,
  RESTS_ON,
  VERIFY,
  many,
  objects,
  registerClass,
  resolve,
  type OneOrMany,
  type Ref,
} from "../core/model.ts";
import { pyRepr } from "../core/text.ts";

export class Premise extends KnowledgeObject.with({
  provisional: field<boolean>(false),
}) {
  override check(): string[] {
    return this.provisional ? ["provisional: inferred by an agent, not yet confirmed by the user"] : [];
  }
}
registerClass(Premise);

export class Need extends Premise {
  static override chapter = [1];
}
registerClass(Need);

export class Problem extends Need {
  static override question = "What goes wrong without the product?";
  static override collect = true;
}
registerClass(Problem);

export class Goal extends Need.with(
  {
    solves: field<readonly Ref<KnowledgeObject>[]>([]),
    metrics: field<readonly string[]>([]),
  },
  { relations: { solves: RESTS_ON } },
) {
  static override question = "What must the product achieve, and for whom?";
  static override full = true;

  override prose(): string[] {
    return [...super.prose(), ...this.metrics.map((m) => `Achieved when: ${m}`)];
  }
}
registerClass(Goal);

export class User extends Need {
  static override question = "Who uses the product from outside it, never someone who builds or maintains it?";
  static override collect = true;
}
registerClass(User);

export class Agent extends Need.with(
  {
    acts_for: field<OneOrMany<Ref<KnowledgeObject>>>(),
    excludes: field<readonly string[]>([]),
  },
  { relations: { acts_for: APPLIES_TO } },
) {
  static override question =
    "Which agent role operates the product on a user's behalf, never one that builds or maintains it?";
  static override collect = true;

  override check(): string[] {
    const acts = many(this.acts_for)
      .map(resolve)
      .filter((u) => u !== null && u !== undefined);
    return [...super.check(), ...(acts.length ? [] : ["acts_for is empty: an agent acts for at least one user"])];
  }

  override binding(): string[] {
    return this.excludes.map((e) => `excludes: ${e}`);
  }
}
registerClass(Agent);

export class Situation extends Need {
  static override question = "In which situation does a user come to the product?";
  static override collect = true;
}
registerClass(Situation);

export class Circumstance extends Need.with(
  {
    user: field<OneOrMany<Ref<KnowledgeObject>> | null>(null),
    agent: field<OneOrMany<Ref<KnowledgeObject>> | null>(null),
  },
  { relations: { user: APPLIES_TO, agent: APPLIES_TO } },
) {
  static override question = "What holds of a user's or agent's situation that the product must work within?";

  override check(): string[] {
    const users = many(this.user)
      .map(resolve)
      .filter((u): u is KnowledgeObject => u instanceof KnowledgeObject);
    const agents = many(this.agent)
      .map(resolve)
      .filter((a): a is KnowledgeObject => a instanceof KnowledgeObject);
    const found: string[] = super.check();
    if (!users.length && !agents.length) {
      found.push("user and agent are both empty: name who this circumstance applies to");
    }
    for (const u of users) {
      if (u instanceof Situation || u instanceof Agent) {
        found.push(`user holds ${u.constructor.name}, not User`);
      }
    }
    for (const a of agents) {
      if (a instanceof Situation || a instanceof User) {
        found.push(`agent holds ${a.constructor.name}, not Agent`);
      }
    }
    return found;
  }
}
registerClass(Circumstance);

export const QualityKind = Object.freeze({
  PERF: new Kind("PERF", "performance"),
  SEC: new Kind("SEC", "security"),
  REL: new Kind("REL", "reliability"),
  SCALE: new Kind("SCALE", "scalability"),
  UX: new Kind("UX", "usability"),
  MAINT: new Kind("MAINT", "maintainability"),
  PORT: new Kind("PORT", "portability"),
  OPS: new Kind("OPS", "operability"),
} as const);
export type QualityKind = (typeof QualityKind)[keyof typeof QualityKind];

export class Quality extends Need.with(
  {
    kind: field<QualityKind | null>(null),
    target: field<string>(""),
    tests: field<readonly string[]>([]),
    refines: field<Ref<KnowledgeObject> | null>(null),
  },
  { relations: { refines: REFINE } },
) {
  static override question = "Which quality is required, and by what measurable target?";
  static override chapter = [1, 10];
  static override acyclic = true;

  override tag(): string {
    return this.kind ? this.kind.name : "";
  }

  override check(): string[] {
    const found = super.check();
    const refined = objects().some((o) => o instanceof Quality && resolve(o.refines) === this);
    if (!this.target && !refined) {
      found.push("has no measurable target: state one, or refine it into qualities that each carry one");
    }
    return found;
  }
}
registerClass(Quality);

export class Feature extends Need.with(
  {
    parent: field<Ref<Feature> | null>(null),
    serves: field<readonly Ref<KnowledgeObject>[]>([]),
    qualities: field<readonly Ref<KnowledgeObject>[]>([]),
    excludes: field<readonly string[]>([]),
  },
  { relations: { parent: COMPOSITION, serves: RESTS_ON, qualities: RESTS_ON } },
) {
  static override question = "Which capability does the product offer, and where does it stop?";
  static override acyclic = true;

  override binding(): string[] {
    return this.excludes.map((e) => `excludes: ${e}`);
  }
}
registerClass(Feature);

export class Story extends Need.with(
  {
    of: field<Ref<Feature>>(),
    want: field<string>(),
    so_that: field<string>(),
    user: field<OneOrMany<Ref<KnowledgeObject>> | null>(null),
    agent: field<OneOrMany<Ref<KnowledgeObject>> | null>(null),
    situation: field<Ref<KnowledgeObject> | null>(null),
  },
  {
    relations: {
      of: COMPOSITION,
      user: APPLIES_TO,
      agent: APPLIES_TO,
      situation: APPLIES_TO,
    },
  },
) {
  static override question = "Which user or agent, in which situation, wants to do what, and why?";

  override check(): string[] {
    const users = many(this.user)
      .map(resolve)
      .filter((u): u is KnowledgeObject => u instanceof KnowledgeObject);
    const agents = many(this.agent)
      .map(resolve)
      .filter((a): a is KnowledgeObject => a instanceof KnowledgeObject);
    const found: string[] = super.check();
    if (!users.length && !agents.length) {
      found.push("user and agent are both empty: name who operates this story");
    }
    for (const u of users) {
      if (u instanceof Situation || u instanceof Agent) {
        found.push(`user holds ${u.constructor.name}, not User`);
      }
    }
    for (const a of agents) {
      if (a instanceof Situation || a instanceof User) {
        found.push(`agent holds ${a.constructor.name}, not Agent`);
      }
    }
    if (users.length && agents.length) {
      const userSet = new Set(users.filter((u): u is User => u instanceof User));
      if (userSet.size > 0) {
        for (const a of agents) {
          if (a instanceof Agent) {
            const acts = many(a.acts_for).map(resolve);
            if (!acts.some((u) => u instanceof User && userSet.has(u))) {
              found.push(`agent ${pyRepr(a.summary)} acts for none of the story's users`);
            }
          }
        }
      }
    }
    return found;
  }

  override binding(): string[] {
    return [`wants: ${this.want}`, `so that: ${this.so_that}`];
  }
}
registerClass(Story);

export function checkTests(tests: readonly string[], requireName = false): string[] {
  const found: string[] = [];
  for (const test of tests) {
    const idx = test.indexOf("::");
    if (idx !== -1) {
      const rel = test.slice(0, idx);
      const name = test.slice(idx + 2);
      if (!name) {
        found.push(`test ${test} is not written path::name`);
      } else if (!isFile(rel)) {
        found.push(`test ${test}: no file ${rel}`);
      } else if (!readText(rel).includes(name)) {
        found.push(`test ${test}: ${rel} does not contain ${name}`);
      }
    } else if (requireName) {
      found.push(`test ${test} is not written path::name`);
    } else if (!isFile(test)) {
      found.push(`test ${test}: no file ${test}`);
    }
  }
  return found;
}

export class Criterion extends Need.with(
  {
    of: field<Ref<Story> | null>(null),
    tests: field<readonly string[]>([]),
    manual: field<string>(""),
  },
  { relations: { of: COMPOSITION } },
) {
  static override question = "How does one observe that a story is met?";

  override check(): string[] {
    return [...super.check(), ...checkTests(this.tests, true)];
  }

  override tag(): string {
    const n = this.tests.length;
    return n ? `${n} test${n !== 1 ? "s" : ""}` : this.manual ? "manual" : "gap";
  }
}
registerClass(Criterion);

export class Fact extends Premise.with(
  {
    evidence: field<readonly Ref<KnowledgeObject>[]>([]),
  },
  { relations: { evidence: VERIFY } },
) {
  static override question = "What holds of the world that the method rests on?";
  static override collect = true;
}
registerClass(Fact);
