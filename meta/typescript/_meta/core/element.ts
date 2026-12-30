/** The base of every element, and what reads any element: its kind in a section, its citation and how `show` prints it. */

import { schemaOf, type SchemaRecord } from "./fields.ts";
import { Kind, KnowledgeObject, Relation, many, resolve, type Names, type RunKind } from "./model.ts";

// An element is a value inside an object's field, not an object: it has no name of its own and is reached through
// the object holding it. Every string is one sentence; a field that needs several holds a tuple of them.

export interface ElementClass extends Function {
  readonly doc: string;
  readonly ownSchema: SchemaRecord;
  readonly relations: Record<string, Relation>;
}

/** Base of every element. */
export abstract class Element {
  /** Marks a class as a value, so `resolve` does not call it as a deferred reference. */
  static readonly isElement = true;
  static readonly doc: string = "";
  static readonly ownSchema: SchemaRecord = {};
  static readonly relations: Record<string, Relation> = {};
  private static readonly registry = new Set<ElementClass>();

  /** Lists an element class, after the elements it extends, among those in effect. */
  static register(cls: Function): void {
    if (cls === Element || typeof cls !== "function") return;
    Element.register(Object.getPrototypeOf(cls));
    Element.registry.add(cls as ElementClass);
  }

  static classes(): ElementClass[] {
    return [...Element.registry];
  }

  /** Assigns the fields of the class's schema: the required ones from the arguments in order, the rest by name from
   * one options object after them. */
  constructor(...args: unknown[]) {
    const cls = new.target;
    Element.register(cls);
    const schema = schemaOf(cls);
    const required = Object.keys(schema).filter((key) => !schema[key]!.optional);
    const options = args[required.length] ?? {};
    const form = `${cls.name} takes (${required.join(", ")}) positionally and the rest in one options object`;
    if (args.length > required.length + 1 || !isPlainObject(options)) throw new TypeError(form);
    for (const key of Object.keys(options)) {
      if (!schema[key]?.optional) throw new TypeError(`${form}: '${key}' is not an option`);
    }
    for (const [key, spec] of Object.entries(schema)) {
      const at = required.indexOf(key);
      const value = at < 0 ? options[key] : args[at];
      if (at >= 0 && (value === undefined || (isPlainObject(value) && key in value))) {
        throw new TypeError(`${form}: '${key}' is missing`);
      }
      (this as Record<string, unknown>)[key] = value === undefined ? spec.defaultValue : value;
    }
  }

  /** The element as `show` prints it, `names` giving each object's name. */
  shown(_names: Names): string {
    return String(this);
  }

  /** [field, value] of each value the element prints as a sentence. */
  said(): Array<[string, unknown]> {
    return [];
  }

  /** What renders the element: only a kind with a `renderRun` prints anything. */
  runKind(): Partial<RunKind> {
    return this.constructor as unknown as Partial<RunKind>;
  }

  /** Checks of this element's values against the project, beyond structural renderability. */
  problems(_field: string, _inline = false): string[] {
    return [];
  }
}

function isPlainObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && Object.getPrototypeOf(value) === Object.prototype;
}

const SENTENCES: RunKind = { renderRun: (run) => [(run as string[]).join(" ")] };

/** The kind that renders an item of a section. */
export function runKind(item: unknown): Partial<RunKind> {
  if (typeof item === "string") return SENTENCES;
  if (item instanceof Element || item instanceof KnowledgeObject) return item.runKind();
  return ((item as object | null | undefined)?.constructor ?? {}) as Partial<RunKind>;
}

type Citable = { cite(whole: KnowledgeObject): string };

function isCitable(target: unknown): target is Citable {
  return (
    target instanceof KnowledgeObject ||
    (typeof target === "object" && target !== null && typeof (target as { cite?: unknown }).cite === "function")
  );
}

/** The parenthetical citation of what `see` holds. */
export function citeAll(see: unknown, whole: KnowledgeObject): string {
  if (see === null || see === undefined) return "";
  const cites = many(resolve(see))
    .map((raw) => resolve(raw))
    .filter(isCitable)
    .map((target) => target.cite(whole));
  return cites.length ? ` (${cites.join("; ")})` : "";
}

/** One value of a field as `show` prints it. */
export function showItem(names: Names, raw: unknown): string {
  const v = resolve(raw);
  if (v instanceof KnowledgeObject) return v.reference(names);
  if (v instanceof Element) return v.shown(names);
  if (Array.isArray(v)) return v.map((part) => showItem(names, part)).join(": ");
  if (typeof v === "boolean") return v ? "true" : "false";
  if (v instanceof Kind) return v.name;
  return String(v);
}

/** Why a value cannot be printed as a sentence, if it cannot. */
export function unsayable(field: string, value: unknown): string[] {
  const v = resolve(value);
  if (typeof v === "string" || v instanceof KnowledgeObject) return [];
  return [`${field}: holds ${held(v)}, which prints as no sentence: write a string or name an object`];
}

/** Why a section cannot print an item, or what the item cites. */
export function itemProblems(field: string, raw: unknown): string[] {
  const item = resolve(raw);
  if (!runKind(item).renderRun) {
    return [
      `${field}: holds ${held(item)}, which renders nothing: a section holds sentences, elements that print, commands, guides and documents`,
    ];
  }
  if (typeof item === "string") return [];
  const found = (item as Element | KnowledgeObject).said().flatMap(([name, value]) => unsayable(`${field}.${name}`, value));
  let targets: unknown[] = [];
  try {
    const see = resolve((item as { see?: unknown }).see);
    targets = see === null || see === undefined ? [] : many(see).map((t) => resolve(t));
  } catch {
    // the graph reports a reference that does not resolve
  }
  for (const target of targets) {
    if (!isCitable(target)) {
      found.push(`${field}.see: holds ${held(target)}, which cannot be cited: name an object`);
    }
  }
  return found;
}

/** Checks of an element item and any cited elements against the project. */
export function itemValueProblems(field: string, raw: unknown): string[] {
  const item = resolve(raw);
  if (typeof item === "string") return [];
  const found = item instanceof Element ? item.problems(field) : [];
  let targets: unknown[] = [];
  try {
    const see = resolve((item as { see?: unknown }).see);
    targets = see === null || see === undefined ? [] : many(see).map((t) => resolve(t));
  } catch {
    // the graph reports a reference that does not resolve
  }
  for (const target of targets) {
    if (target instanceof Element) {
      found.push(...target.problems(`${field}.see`, true));
    }
  }
  return found;
}

function held(value: unknown): string {
  if (Array.isArray(value)) return "a nested sequence";
  return value instanceof Element || value instanceof KnowledgeObject ? value.constructor.name : "a plain value";
}

export function reasonLabel(names: Names, reason: unknown): string {
  const value = resolve(reason);
  return value instanceof KnowledgeObject && names.has(value) ? names.get(value)! : String(value);
}

export function moreLines(items: readonly string[], indent: string): string[] {
  return items.map((m) => `${indent}- ${m}`);
}
