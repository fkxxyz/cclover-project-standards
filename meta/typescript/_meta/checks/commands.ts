/** Commands stay owned and named truly: each is cited by a guide or page, and no knowledge string runs one differently. */

import { Code } from "../core/elements.ts";
import { Element } from "../core/element.ts";
import { schemaOf } from "../core/fields.ts";
import { isProjectFile, isProjectModule } from "../core/files.ts";
import { KnowledgeObject } from "../core/model.ts";
import { COMMANDS, PACKAGE, ROOT, Project, scanned } from "../core/runtime.ts";
import { cpMod, pathMod, proc } from "../core/node.ts";
import { Graph } from "../graph.ts";
import { Command, flagsOf, leadingWords } from "../schema/architecture.ts";
import { Guide, Page, Section } from "../schema/documents.ts";

const SEPARATOR = /\||&&|;|\s#/; // where a shell ends one command

/** What is wrong with an object as a command, and with the commands its strings write. */
export function commandProblems(graph: Graph, project: Project, obj: KnowledgeObject): string[] {
  const found: string[] = [];
  const citing = graph.inn.get(obj) ?? [];
  if (obj instanceof Command && !citing.some((o) => o instanceof Guide || o instanceof Page || o instanceof Section)) {
    found.push("no guide or page cites it: place it where the command is written, or delete it");
  }
  const declared = graph.objs.filter((o): o is Command => o instanceof Command).map((o) => o.line);
  for (const field of Object.keys(schemaOf(obj.constructor))) {
    for (const [where, text, isCode] of written((obj as unknown as Record<string, unknown>)[field], field)) {
      const spans = [...text.matchAll(/`([^`]+)`/g)].map((m) => m[1]!);
      const runs: [string, boolean][] = isCode ? [[text.trim(), true]] : [];
      for (const [run, isLine] of [...runs, ...spans.map((s): [string, boolean] => [s, false])]) {
        const first = run.split(SEPARATOR)[0]!.trim();
        if (isLine || !onlyNames(wordsOf(first))) {
          found.push(...runProblems(first, declared, project).map((p) => `${where}: ${p}`));
        }
      }
    }
  }
  return found;
}

/** [path, string, whether it is a line of code] of every string in a field, skipping the objects it references. */
function* written(value: unknown, field: string, code = false): Generator<[string, string, boolean]> {
  if (typeof value === "string") {
    yield [field, value, code];
  } else if (Array.isArray(value)) {
    for (let i = 0; i < value.length; i++) yield* written(value[i], `${field}[${i}]`, code);
  } else if (value instanceof Element) {
    for (const key of Object.keys((value.constructor as typeof Element).ownSchema)) {
      const inner = value instanceof Code && key === "lines";
      yield* written((value as unknown as Record<string, unknown>)[key], `${field}.${key}`, inner);
    }
  }
}

function wordsOf(text: string): string[] {
  const words = text.split(/\s+/).filter(Boolean);
  if (words[0] === "python3") words[0] = "python";
  return words;
}

/** What a command line runs: its first word, with the module or file an interpreter is given. */
function programOf(words: readonly string[]): string[] {
  if (words[0] === "python" && words[1] === "-m") return words.slice(0, 3);
  return words.slice(0, words[0] === "node" ? 2 : 1);
}

function startsWith(words: readonly string[], lead: readonly string[]): boolean {
  return lead.every((w, i) => words[i] === w);
}

/** Whether the program is the project's: its file, or a module or script of its own that an interpreter is given. */
function isOwn(program: readonly string[]): boolean {
  if (program[0] === "python" && program[1] === "-m") return program.length === 3 && isProjectModule(program[2]!);
  return isProjectFile(program[program.length - 1]!);
}

/** Whether a mention names a program of the project's, at most with an ellipsis for what it takes, and runs nothing. */
function onlyNames(words: readonly string[]): boolean {
  const program = programOf(words);
  return words.length > 0 && isOwn(program) && words.slice(program.length).every((w) => w === "..." || w === "…");
}

/** Whether a run that matches no declared command must be one because of this one. Every run of the project's own
 * program must; of a program from outside, only one of the family the command names below the program itself. */
function guarded(words: readonly string[], line: string): boolean {
  const declared = wordsOf(line);
  if (!declared.length) return false;
  const program = programOf(declared);
  if (isOwn(program)) return programOf(words).join(" ") === program.join(" ");
  const family = wordsOf(leadingWords(line).join(" ")).slice(0, -1);
  return family.length > program.length && startsWith(words, family);
}

/** The commands the project's own `help` lists, those its package adds beside the meta-code's included. */
function listedCommands(): Set<string> {
  return scanned("listed commands", () => {
    const done = cpMod.spawnSync(proc.execPath, [pathMod.join(PACKAGE, "main.ts"), "help"], {
      cwd: ROOT,
      encoding: "utf-8",
      timeout: 10_000,
    });
    return new Set([...String(done.stdout ?? "").matchAll(/^([\p{L}\p{N}_-]+)[ :]/gmu)].map((m) => m[1]!));
  });
}

function runProblems(run: string, declared: readonly string[], project: Project): string[] {
  const words = wordsOf(run);
  if (!words.length) return [];
  const matching = declared.filter((line) => {
    const lead = wordsOf(leadingWords(line).join(" "));
    return lead.length > 0 && startsWith(words, lead);
  });
  if (matching.length) {
    const known = new Set(matching.flatMap(flagsOf));
    return flagsOf(run)
      .filter((flag) => !known.has(flag))
      .map((flag) => `\`${run}\` uses \`${flag}\`, which no Command it matches has`);
  }
  const own = wordsOf(project.command);
  if (startsWith(words, own)) {
    const name = words[own.length] ?? "";
    if (name && !/^[-<[]/.test(name) && !COMMANDS.has(name)) {
      // a command of the project's own reads its flags itself
      if (listedCommands().has(name)) return [];
      return [`\`${run}\` names no knowledge command \`${name}\`: \`help\` lists them`];
    }
    return flagsOf(run).map((flag) => `\`${run}\` uses \`${flag}\`, which no knowledge command takes`);
  }
  if (declared.some((line) => guarded(words, line))) {
    return [`\`${run}\` runs \`${programOf(words).join(" ")}\` but starts like no Command declared for it: correct it, or declare it`];
  }
  return [];
}
