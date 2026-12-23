/** The wording: each string is one sentence, and no two guides share a name. */

import { Element } from "../core/element.ts";
import { schemaOf } from "../core/fields.ts";
import { KnowledgeObject, sentenceProblem } from "../core/model.ts";
import { Graph } from "../graph.ts";
import { Guide, guideName } from "../schema/documents.ts";

function* sentences(value: unknown, fieldPath: string): Generator<[string, string]> {
  if (typeof value === "string") {
    yield [fieldPath, value];
  } else if (Array.isArray(value)) {
    for (let i = 0; i < value.length; i++) {
      yield* sentences(value[i], `${fieldPath}[${i}]`);
    }
  } else if (value instanceof Element) {
    const schema = (value.constructor as typeof Element).ownSchema;
    for (const key of Object.keys(schema)) {
      yield* sentences((value as unknown as Record<string, unknown>)[key], `${fieldPath}.${key}`);
    }
  }
}

/** Every string of an object that is not one sentence short enough to hold. */
export function writingProblems(obj: KnowledgeObject): string[] {
  const found: string[] = [];
  const cls = obj.constructor as typeof KnowledgeObject;
  const values: Array<[string, unknown]> = Object.keys(schemaOf(cls)).map((name) => [
    name,
    (obj as unknown as Record<string, unknown>)[name],
  ]);
  values.push(["class_reason", cls.class_reason]);
  for (const [name, val] of values) {
    for (const [fieldPath, text] of sentences(val, name)) {
      const problem = sentenceProblem(text);
      if (problem) found.push(`${fieldPath}: ${problem}`);
    }
  }
  return found;
}

export function sharedGuideNames(graph: Graph): Array<[string, string]> {
  const names = new Map<string, string[]>();
  for (const o of graph.objs) {
    if (o instanceof Guide) {
      const short = guideName(o);
      const list = names.get(short) ?? [];
      list.push(graph.nameOf.get(o)!);
      names.set(short, list);
    }
  }
  const found: Array<[string, string]> = [];
  for (const [short, full] of names.entries()) {
    if (full.length > 1) {
      found.push([full[0]!, `shares the guide name ${short} with ${full.slice(1).join(", ")}`]);
    }
  }
  return found;
}
