/** What each relation joins. */

import {
  APPLIES_TO,
  COMPOSITION,
  KnowledgeObject,
  REFINE,
  RESTS_ON,
  Relation,
  SATISFY,
  TRACE,
  USE,
  VERIFY,
} from "../core/model.ts";
import {
  Actor,
  Command,
  Concept,
  Constraint,
  Debt,
  Decision,
  Evidence,
  Module,
  Node,
  Scenario,
  Strategy,
} from "./architecture.ts";
import { Document, Generated, Guide, Page, Section } from "./documents.ts";
import { Placement, Rule, Standard } from "./governance.ts";
import {
  Agent,
  Circumstance,
  Criterion,
  Fact,
  Feature,
  Goal,
  Need,
  Premise,
  Quality,
  Situation,
  Story,
  User,
} from "./requirements.ts";

// Strict by design: a pairing no project has needed fails, and the skill adds it, with a fixture, when one does.

type ClassCtor = abstract new (init: any) => KnowledgeObject;

type JoinSide = ClassCtor | readonly ClassCtor[];

const GROUNDS: readonly ClassCtor[] = [
  Premise,
  Decision,
  Concept,
  Constraint,
  Strategy,
  Evidence,
  Module,
  Actor,
  Debt,
];

export const JOINS: ReadonlyMap<Relation, ReadonlyArray<readonly [JoinSide, JoinSide]>> = new Map<
  Relation,
  ReadonlyArray<readonly [JoinSide, JoinSide]>
>([
  [
    COMPOSITION,
    [
      [Module, Module],
      [Feature, Feature],
      [Story, Feature],
      [Criterion, Story],
      [Section, [Guide, Page, Module, Section]],
      [Command, Module],
    ],
  ],
  [USE, [[Module, Module]]],
  [SATISFY, [[Module, [Feature, Story, Quality]]]],
  [VERIFY, [[Fact, Evidence]]],
  [
    APPLIES_TO,
    [
      [
        [Story, Circumstance, Actor, Guide, Generated, Document],
        [Situation, User, Agent],
      ],
      [Agent, User],
    ],
  ],
  [REFINE, [[Quality, [Goal, Quality]]]],
  [
    RESTS_ON,
    [
      [Need, Premise],
      [Fact, Fact],
      [
        [
          Constraint,
          Strategy,
          Concept,
          Decision,
          Module,
          Actor,
          Scenario,
          Node,
          Debt,
          Rule,
          Standard,
          Placement,
          Guide,
          Page,
          Section,
          Document,
        ],
        GROUNDS,
      ],
    ],
  ],
  [TRACE, [[KnowledgeObject, KnowledgeObject]]],
]);

export function classNames(side: JoinSide): string {
  return (Array.isArray(side) ? side : [side]).map((c) => c.name).join(", ");
}

export function matchesSide(obj: KnowledgeObject, side: JoinSide): boolean {
  const list = Array.isArray(side) ? side : [side];
  return list.some((cls) => obj instanceof cls);
}
