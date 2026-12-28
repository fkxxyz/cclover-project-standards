/** One object in full, and every class, element and relation in effect. */

import { Element, showItem } from "../core/element.ts";
import { schemaOf, type SchemaRecord } from "../core/fields.ts";
import { projectFiles, readText, toPosix } from "../core/files.ts";
import { Kind, KnowledgeObject, Relation, abstractMethodsOf, classes, relationsOf, resolve } from "../core/model.ts";
import { fail } from "../core/node.ts";
import { NODE_LIMIT, PACKAGE, ROOT, runnerCommand, scanned } from "../core/runtime.ts";
import { charLength, cmpStr } from "../core/text.ts";
import { pathMod } from "../core/node.ts";
import { Graph } from "../graph.ts";
import { JOINS, classNames } from "../schema/joins.ts";
import { served, text } from "./needs.ts";

export const RELATIONS = "relations"; // the group the fixed relations are listed under, beside the files defining the classes

type RelationKind = (typeof Relation)[keyof typeof Relation];

/** The kind an object declares: its own `kind` field, or the one its class names in `class_kind`. */
function kindOf(obj: KnowledgeObject): Kind | null {
  const own = resolve((obj as unknown as Record<string, unknown>)["kind"] as Kind | null);
  if (own instanceof Kind) return own;
  const fromClass = (obj.constructor as { class_kind?: Kind | null }).class_kind;
  return fromClass instanceof Kind ? fromClass : null;
}

/** Whether a field's value prints as a list of items, which a node over the limit folds to one line. */
function listed(val: unknown): boolean {
  if (Array.isArray(val)) return val.length > 0;
  return (
    typeof val === "object" &&
    val !== null &&
    !(val instanceof KnowledgeObject) &&
    !(val instanceof Element) &&
    !(val instanceof Kind) &&
    Object.keys(val as Record<string, unknown>).length > 0
  );
}

/** A list field's items, one line each. */
function items(graph: Graph, val: unknown): string[] {
  if (Array.isArray(val)) return val.map((item) => showItem(graph.nameOf, item));
  const rec = val as Record<string, unknown>;
  return Object.keys(rec)
    .sort(cmpStr)
    .map((k) => `${k}: ${showItem(graph.nameOf, rec[k])}`);
}

/** The object's heading, fields and dependents; a list field named in `folded` prints as one line with its count. */
function objectLines(graph: Graph, obj: KnowledgeObject, folded: readonly string[] = []): string[] {
  const cls = obj.constructor as typeof KnowledgeObject;
  const name = graph.nameOf.get(obj)!;
  const out: string[] = [`## ${name} (${cls.name})`, obj.summary];
  const kind = kindOf(obj);
  if (kind) out.push(`kind: ${kind.value}`);
  if (obj.tag() && (!kind || obj.tag() !== kind.name)) out.push(`tag: ${obj.tag()}`);
  const schema = schemaOf(cls);
  const rec = obj as unknown as Record<string, unknown>;
  for (const fieldName of Object.keys(schema)) {
    if (fieldName === "summary" || (fieldName === "kind" && kind)) continue;
    const val = rec[fieldName];
    const isList =
      Array.isArray(val) ||
      (typeof val === "object" &&
        val !== null &&
        !(val instanceof KnowledgeObject) &&
        !(val instanceof Element) &&
        !(val instanceof Kind));
    if (isList) {
      if (!listed(val)) continue;
      if (folded.includes(fieldName)) {
        const count = Array.isArray(val) ? val.length : Object.keys(val as object).length;
        out.push(`${fieldName} (${count}), listed by \`${runnerCommand()} show ${name} ${fieldName}\``);
        continue;
      }
      out.push(`${fieldName}:`);
      for (const item of items(graph, val)) out.push(`  - ${item}`);
    } else {
      const v = resolve(val);
      if (v === null || v === undefined || v === "" || v === false) continue;
      out.push(`${fieldName}: ${showItem(graph.nameOf, v)}`);
    }
  }
  const deps = [...(graph.inn.get(obj) ?? [])].sort((a, b) =>
    cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!),
  );
  if (deps.length) {
    const more = deps.length > 10 ? `, +${deps.length - 10} more` : "";
    out.push(`referenced by (${deps.length}): ${deps.slice(0, 10).map((d) => graph.nameOf.get(d)).join(", ")}${more}`);
  }
  return out;
}

/** The objects whose sentence the printed value already shows: direct fields, never an element's targets. */
function printedObjects(value: unknown, found = new Set<KnowledgeObject>()): Set<KnowledgeObject> {
  const resolved = resolve(value as KnowledgeObject | (() => KnowledgeObject)) as unknown;
  if (resolved instanceof KnowledgeObject) {
    found.add(resolved);
  } else if (Array.isArray(resolved)) {
    for (const item of resolved as unknown[]) printedObjects(item, found);
  }
  return found;
}

/** The requirements the object serves that its fields did not print, one line each under the command opening them. */
function serves(graph: Graph, obj: KnowledgeObject, printed: Set<KnowledgeObject>): string[] {
  const reqs = served(graph, obj).filter((req) => !printed.has(req));
  if (!reqs.length) return [];
  return [
    "",
    `### Serves (${reqs.length}), open each with \`${runnerCommand()} show <name>\``,
    ...reqs.map((req) => `- ${graph.nameOf.get(req)}: ${text(req)}`),
  ];
}

function showLines(graph: Graph, obj: KnowledgeObject, folded: readonly string[] = []): string[] {
  const printed = new Set<KnowledgeObject>();
  const rec = obj as unknown as Record<string, unknown>;
  for (const fieldName of Object.keys(schemaOf(obj.constructor as typeof KnowledgeObject))) {
    if (fieldName !== "summary") printedObjects(rec[fieldName], printed);
  }
  return [...objectLines(graph, obj, folded), ...serves(graph, obj, printed)];
}

/** The object's list fields, the longest printed first, which a node over the limit folds in that order. */
function longFields(graph: Graph, obj: KnowledgeObject): string[] {
  const rec = obj as unknown as Record<string, unknown>;
  const sized: Array<[number, string]> = [];
  for (const fieldName of Object.keys(schemaOf(obj.constructor as typeof KnowledgeObject))) {
    const val = rec[fieldName];
    if (listed(val)) sized.push([charLength(items(graph, val).join("\n")), fieldName]);
  }
  return sized.sort((a, b) => b[0] - a[0] || cmpStr(a[1], b[1])).map(([, fieldName]) => fieldName);
}

/** (lines, the list fields they fold) of `show <name>`: folds the longest fields while the node would not fit. */
export function showView(graph: Graph, obj: KnowledgeObject): [string[], string[]] {
  const folded: string[] = [];
  let lines = showLines(graph, obj, folded);
  if (charLength(lines.join("\n")) <= NODE_LIMIT) return [lines, folded];
  for (const fieldName of longFields(graph, obj)) {
    folded.push(fieldName);
    lines = showLines(graph, obj, folded);
    if (charLength(lines.join("\n")) <= NODE_LIMIT) break;
  }
  return [lines, folded];
}

/** The object in full, then one line for each requirement it serves that its fields did not already print. */
export function show(graph: Graph, obj: KnowledgeObject): string[] {
  return showView(graph, obj)[0];
}

/** One list field of an object, one line per item, as `show <name> <field>` prints it. */
export function showField(graph: Graph, obj: KnowledgeObject, field: string): string[] {
  const name = graph.nameOf.get(obj)!;
  const rec = obj as unknown as Record<string, unknown>;
  if (!Object.prototype.hasOwnProperty.call(schemaOf(obj.constructor as typeof KnowledgeObject), field)) {
    return fail(`no field ${field} in ${name}`);
  }
  const val = rec[field];
  const lines = listed(val) ? items(graph, val) : [showItem(graph.nameOf, resolve(val))];
  return [`## ${name} ${field} (${lines.length})`, ...lines.map((line) => `- ${line}`)];
}

function parameterList(schema: SchemaRecord): string {
  return Object.entries(schema)
    .map(([name, spec]) => `${name}${spec.optional ? "?" : ""}`)
    .join(", ");
}

function relationLine(cls: Function): string[] {
  const declared = relationsOf(cls);
  const entries = Object.entries(declared);
  return entries.length
    ? [`  relations: ${entries.map(([k, r]) => `${k} (${r.value})`).join(", ")}`]
    : [];
}

function classLines(cls: typeof KnowledgeObject): string[] {
  const flags: string[] = [];
  if (cls.full) flags.push("full");
  if (cls.collect) flags.push("collect");
  if (cls.acyclic) flags.push("acyclic");
  if (cls.reasoned) flags.push(`reasoned by ${cls.reasoned}`);
  if (cls.grounded) flags.push("grounded");
  if (cls.anywhere) flags.push("anywhere");
  if (!cls.cascades) flags.push("does not cascade");
  if (abstractMethodsOf(cls).length > 0) flags.push("abstract");
  const fields = parameterList(schemaOf(cls));
  const chapter = cls.chapter.length ? ` [arc42 ${cls.chapter.join(", ")}]` : "";
  return [
    `${cls.name}${chapter}${flags.length ? ` (${flags.join(", ")})` : ""}`,
    `  ${cls.question}`,
    `  parameters: ${fields}  (? = optional)`,
    ...relationLine(cls),
  ];
}

function relationNamed(name: string): RelationKind | undefined {
  return Object.values(Relation).find((r) => r.name.toLowerCase() === name);
}

const DECLARATION = /\bclass\s+([A-Za-z_$][\w$]*)/g;

/** The file that declares each class of the knowledge package, by the class's name: what groups the classes. */
function classFiles(): Map<string, string> {
  return scanned("class files", () => {
    const out = new Map<string, string>();
    const pkg = toPosix(pathMod.relative(ROOT, PACKAGE));
    for (const path of projectFiles()) {
      if (!path.startsWith(pkg + "/") || !path.endsWith(".ts")) continue;
      const stem = pathMod.basename(path, pathMod.extname(path));
      for (const match of readText(path).matchAll(DECLARATION)) {
        if (!out.has(match[1]!)) out.set(match[1]!, stem);
      }
    }
    return out;
  });
}

/** Every class and element grouped by the file that defines it, so a project splits a group by splitting its file. */
export function typeGroups(): Map<string, Function[]> {
  const files = classFiles();
  const groups = new Map<string, Function[]>();
  const sortedClasses = classes()
    .filter((c) => c !== KnowledgeObject && !Object.prototype.hasOwnProperty.call(c, "_synthetic"))
    .sort((a, b) => cmpStr(a.name, b.name));
  const elements = [...Element.classes()].sort((a, b) => cmpStr(a.name, b.name));
  for (const cls of [...sortedClasses, ...elements]) {
    const group = files.get(cls.name) ?? "(unnamed)";
    groups.set(group, [...(groups.get(group) ?? []), cls]);
  }
  return groups;
}

/** A class or element as a listing line: its name, its arc42 chapters, and the question it answers. */
function typeLine(cls: Function): string {
  if ((cls as typeof Element).prototype instanceof Element) {
    const el = cls as typeof Element;
    return `- ${el.name}: ${el.doc}`;
  }
  const c = cls as typeof KnowledgeObject;
  const chapter = c.chapter.length ? ` [arc42 ${c.chapter.join(", ")}]` : "";
  return `- ${c.name}${chapter}${c.question ? `: ${c.question}` : ""}`;
}

function relationLineOf(relation: RelationKind): string {
  return `- ${relation.name.toLowerCase()} (${relation.value}): ${(JOINS.get(relation) ?? []).length} pairs`;
}

function groupLines(groups: Map<string, Function[]>, name: string): string[] {
  const cmd = runnerCommand();
  if (name === RELATIONS) {
    const all = Object.values(Relation);
    return [
      `## Relations (${all.length}), open each with \`${cmd} types <relation>\``,
      ...all.map(relationLineOf),
    ];
  }
  const members = groups.get(name) ?? [];
  return [
    `## Types in ${name} (${members.length}), open each with \`${cmd} types <Name>\``,
    ...members.map(typeLine),
  ];
}

/** `types`: the classes and elements grouped by the file that defines them, and the relations; a group lists its
 * classes with their questions, and a class, element or relation opens in full. */
export function describeTypes(name?: string): string {
  const sortedClasses = classes()
    .filter((c) => c !== KnowledgeObject && !Object.prototype.hasOwnProperty.call(c, "_synthetic"))
    .sort((a, b) => cmpStr(a.name, b.name));
  const groups = typeGroups();
  if (name !== undefined) {
    const cls = sortedClasses.find((c) => c.name === name);
    if (cls) return classLines(cls).join("\n");
    const el = Element.classes().find((c) => c.name === name);
    if (el) {
      return [
        `${el.name} (element)`,
        `  ${el.doc}`,
        `  parameters: ${parameterList(el.ownSchema)}  (? = optional)`,
        ...relationLine(el),
      ].join("\n");
    }
    if (name === RELATIONS || groups.has(name)) return groupLines(groups, name).join("\n");
    const relation = relationNamed(name);
    if (relation) {
      return [
        `${relation.name.toLowerCase()} (${relation.value}) (relation)`,
        ...(JOINS.get(relation) ?? []).map(([s, t]) => `  ${classNames(s)} -> ${classNames(t)}`),
      ].join("\n");
    }
    return fail(`no class, element, relation or group ${name}`);
  }
  const names = [...groups.keys(), RELATIONS].sort(cmpStr);
  const out = [`## Types (${names.length} groups), open each with \`${runnerCommand()} types <group>\``];
  for (const group of names) {
    if (group === RELATIONS) {
      const all = Object.values(Relation);
      out.push(`- ${group} (${all.length}): ${all.map((r) => r.name.toLowerCase()).join(", ")}`);
    } else {
      const members = groups.get(group) ?? [];
      out.push(`- ${group} (${members.length}): ${members.map((c) => c.name).join(", ")}`);
    }
  }
  return out.join("\n");
}
