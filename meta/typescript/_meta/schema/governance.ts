/** Repository governance: rules, standards and placements. */

import { field } from "../core/fields.ts";
import { CodeObject, Kind, KnowledgeObject, RESTS_ON, registerClass } from "../core/model.ts";
import { fs, pathMod } from "../core/node.ts";
import { ROOT } from "../core/runtime.ts";
import { type ReasonItem } from "./architecture.ts";

export const GovernanceKind = Object.freeze({
  LAYOUT: new Kind("LAYOUT", "layout"),
  WORKFLOW: new Kind("WORKFLOW", "workflow"),
  KNOWLEDGE: new Kind("KNOWLEDGE", "knowledge"),
} as const);
export type GovernanceKind = (typeof GovernanceKind)[keyof typeof GovernanceKind];

export const GOVERNANCE_KIND_LIST: readonly GovernanceKind[] = Object.values(GovernanceKind);

export abstract class Rule extends CodeObject.with(
  {
    kind: field<GovernanceKind | null>(null),
    because: field<readonly ReasonItem[]>([]),
    why: field<string>(""),
    tests: field<readonly string[]>([]),
  },
  { relations: { because: RESTS_ON } },
) {
  static override question = "Which property of the whole project holds, and how is it checked?";
  static override reasoned = "because";
  static override grounded = true;
  static override anywhere = true;
  static class_kind: GovernanceKind | null = null;

  override governanceKind(): GovernanceKind | null {
    return this.kind ?? (this.constructor as typeof Rule).class_kind;
  }

  override tag(): string {
    const k = this.governanceKind();
    return k ? k.name : "";
  }
}
registerClass(Rule);

export class Standard extends KnowledgeObject.with(
  {
    rule: field<string>(),
    because: field<readonly ReasonItem[]>(),
    why: field<string>(""),
    kind: field<GovernanceKind | null>(null),
  },
  { relations: { because: RESTS_ON } },
) {
  static override question = "What must every session know or do, whatever its task?";
  static override full = true;
  static override reasoned = "because";
  static override grounded = true;
  static override anywhere = true;

  override governanceKind(): GovernanceKind | null {
    return this.kind;
  }

  override tag(): string {
    return this.kind ? this.kind.name : "";
  }

  override prose(): string[] {
    return [this.rule, ...super.prose()];
  }
}
registerClass(Standard);

export class Placement extends CodeObject.with(
  {
    path: field<string>(),
    because: field<readonly ReasonItem[]>(),
    rule: field<string>(""),
    why: field<string>(""),
    optional: field<boolean>(false),
  },
  { relations: { because: RESTS_ON } },
) {
  static override question = "Where does a kind of file or artifact belong in this repository, and why?";
  static override reasoned = "because";
  static override grounded = true;
  static override anywhere = true;

  override governanceKind(): GovernanceKind {
    return GovernanceKind.LAYOUT;
  }

  override tag(): string {
    return this.path;
  }

  override prose(): string[] {
    return [...(this.rule ? [this.rule] : []), ...super.prose()];
  }

  override check(): string[] {
    const p = this.path.trim();
    const parts = p.split("/").filter((s) => s.length > 0);
    if (!p || p.startsWith("/") || parts.includes("..")) {
      return [`invalid placement path: ${this.path}`];
    }
    if (this.optional) return [];
    const baseParts: string[] = [];
    for (const part of parts) {
      if (/[*?[]/.test(part)) break;
      baseParts.push(part);
    }
    const base = baseParts.join("/");
    if (base && !fs.existsSync(pathMod.join(ROOT, base))) {
      return [`path does not exist: ${this.path}`];
    }
    return [];
  }
}
registerClass(Placement);
