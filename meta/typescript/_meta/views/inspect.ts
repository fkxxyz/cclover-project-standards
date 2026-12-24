/** One object in full, and every class, element and relation in effect. */

import { Element, showItem } from "../core/element.ts";
import { schemaOf, type SchemaRecord } from "../core/fields.ts";
import { Kind, KnowledgeObject, abstractMethodsOf, classes, relationsOf, resolve } from "../core/model.ts";
import { cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { JOINS, classNames } from "../schema/joins.ts";

export function show(graph: Graph, obj: KnowledgeObject): string[] {
  const cls = obj.constructor as typeof KnowledgeObject;
  const chapter = cls.chapter.length ? `, arc42 ${cls.chapter.join(", ")}` : "";
  const out: string[] = [`## ${graph.nameOf.get(obj)} (${cls.name}${chapter})`, obj.summary];
  if (obj.tag()) out.push(`tag: ${obj.tag()}`);
  if (Object.hasOwn(obj.constructor, "carried_reason")) {
    out.push(`carried reason: ${(obj.constructor as unknown as { carried_reason: string }).carried_reason}`);
  }
  const schema = schemaOf(cls);
  const rec = obj as unknown as Record<string, unknown>;
  for (const fieldName of Object.keys(schema)) {
    if (fieldName === "summary") continue;
    const val = rec[fieldName];
    if (Array.isArray(val)) {
      if (!val.length) continue;
      out.push(`${fieldName}:`);
      for (const item of val) out.push(`  - ${showItem(graph.nameOf, item)}`);
    } else if (
      typeof val === "object" &&
      val !== null &&
      !(val instanceof KnowledgeObject) &&
      !(val instanceof Element) &&
      !(val instanceof Kind)
    ) {
      const keys = Object.keys(val as Record<string, unknown>).sort(cmpStr);
      if (!keys.length) continue;
      out.push(`${fieldName}:`);
      for (const k of keys) {
        out.push(`  - ${k}: ${showItem(graph.nameOf, (val as Record<string, unknown>)[k])}`);
      }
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

export function describeTypes(): string {
  const out: string[] = [];
  const sortedClasses = classes()
    .filter((c) => c !== KnowledgeObject && !Object.prototype.hasOwnProperty.call(c, "_synthetic"))
    .sort((a, b) => cmpStr(a.name, b.name));

  for (const cls of sortedClasses) {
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
    out.push(
      `${cls.name}${chapter}${flags.length ? ` (${flags.join(", ")})` : ""}`,
      `  ${cls.question}`,
      `  parameters: ${fields}  (? = optional)`,
      ...relationLine(cls),
    );
  }
  for (const el of Element.classes()) {
    out.push(
      `${el.name} (element)`,
      `  ${el.doc}`,
      `  parameters: ${parameterList(el.ownSchema)}  (? = optional)`,
      ...relationLine(el),
    );
  }
  for (const [relation, pairs] of JOINS.entries()) {
    out.push(`${relation.value} (relation)`);
    for (const [s, t] of pairs) {
      out.push(`  ${classNames(s)} -> ${classNames(t)}`);
    }
  }
  return out.join("\n");
}
