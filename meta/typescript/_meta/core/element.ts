/** The base of every element, and what reads any element: its kind in a section, its citation and how `show` prints it. */

import { type SchemaRecord } from "./fields.ts";
import { Kind, KnowledgeObject, Relation, many, resolve, type Names, type RunKind } from "./model.ts";

// An element is a value inside an object's field, not an object: it has no name of its own and is reached through
// the object holding it. Every string is one sentence; a field that needs several holds a tuple of them.

/** Base of every element. */
export abstract class Element {
  /** Marks a class as a value, so `resolve` does not call it as a deferred reference. */
  static readonly isElement = true;
  static readonly doc: string = "";
  static readonly ownSchema: SchemaRecord = {};
  static readonly relations: Record<string, Relation> = {};

  /** The element as `show` prints it, `names` giving each object's name. */
  shown(_names: Names): string {
    return String(this);
  }

  runKind(): RunKind {
    return this.constructor as unknown as RunKind;
  }

  static renderRun(_run: readonly unknown[], _whole: KnowledgeObject): string[] {
    return [];
  }
}

const SENTENCES: RunKind = { renderRun: (run) => [(run as string[]).join(" ")] };
const SILENT: RunKind = { renderRun: () => [] };

/** The kind that renders an item of a section. */
export function runKind(item: unknown): RunKind {
  if (typeof item === "string") return SENTENCES;
  return item instanceof Element || item instanceof KnowledgeObject ? item.runKind() : SILENT;
}

/** The parenthetical citation of what `see` holds. */
export function citeAll(see: unknown, whole: KnowledgeObject): string {
  if (see === null || see === undefined) return "";
  const cites = many(resolve(see))
    .map((raw) => resolve(raw))
    .filter((target): target is KnowledgeObject => target instanceof KnowledgeObject)
    .map((target) => target.cite(whole));
  return cites.length ? ` (${cites.join("; ")})` : "";
}

/** One value of a field as `show` prints it. */
export function showItem(names: Names, raw: unknown): string {
  const v = resolve(raw);
  if (v instanceof KnowledgeObject) return v.reference(names);
  if (v instanceof Element) return v.shown(names);
  if (typeof v === "boolean") return v ? "true" : "false";
  if (v instanceof Kind) return v.name;
  return String(v);
}

export function reasonLabel(names: Names, reason: unknown): string {
  const value = resolve(reason);
  return value instanceof KnowledgeObject && names.has(value) ? names.get(value)! : String(value);
}

export function moreLines(items: readonly string[], indent: string): string[] {
  return items.map((m) => `${indent}- ${m}`);
}
