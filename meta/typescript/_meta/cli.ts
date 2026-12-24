/** The commands, the loading of a project's package, and `main`. */

import { evaluate } from "./checks/evaluate.ts";
import { pathExists, readText, relativePath, safeRealpath, toPosix } from "./core/files.ts";
import { Element } from "./core/element.ts";
import { KnowledgeObject, classes, estimateTokens, registerClassChain } from "./core/model.ts";
import { cpMod, fail, fs, osMod, pathMod, printLine, proc, urlMod } from "./core/node.ts";
import { COMMANDS, PACKAGE, Project, ROOT, activate, isMeta } from "./core/runtime.ts";
import { cmpStr } from "./core/text.ts";
import { Graph } from "./graph.ts";
import * as control from "./schema/control.ts";
import { Generated, Guide, guideName, unprintable } from "./schema/documents.ts";
import { GOVERNANCE_KIND_LIST, GovernanceKind } from "./schema/governance.ts";
import { areaListing, whereReport } from "./views/areas.ts";
import { firstLayer, health } from "./views/briefing.ts";
import { describeTypes, show } from "./views/inspect.ts";
import { chainTree, classListing, dependentsList, governanceView, requirementTree } from "./views/queries.ts";

export function importError(err: unknown): string {
  const e = err as { constructor?: { name?: string }; message?: string; stack?: string };
  const eName = e?.constructor?.name ?? "Error";
  const eMsg = e?.message ?? String(err);
  let where = "";
  const stack = e?.stack ?? "";
  const frameMatches = [...stack.matchAll(/(?:file:\/\/\/[^\s):]+|\/[^\s):]+):(\d+)(?::\d+)?/g)];
  for (let i = 0; i < frameMatches.length; i++) {
    const m = frameMatches[i]!;
    const rawBlock = m[0]!;
    const lineNo = m[1]!;
    const rawFile = rawBlock.slice(0, rawBlock.indexOf(`:${lineNo}`));
    const absFile = rawFile.startsWith("file://") ? urlMod.fileURLToPath(rawFile) : rawFile;
    const base = pathMod.basename(absFile);
    const rel = relativePath(absFile);
    if (!isMeta(absFile) && base !== "main.ts" && rel !== absFile) {
      where = `${rel}:${lineNo}: `;
      break;
    }
  }
  return `IMPORT ERROR, fix this first\n${where}${eName}: ${eMsg}`;
}

/** Whether an exception rose while a module of the knowledge package was being imported: the stack then holds the top
 * level of one of its files, unnamed and not awaited, or heads with the file that failed to link. */
function whileImporting(err: unknown): boolean {
  const stack = (err as { stack?: string })?.stack ?? "";
  return [...stack.matchAll(/^(?:\s+at )?(file:\/\/\S+?)(?::\d+)+$/gm)].some((m) => {
    const file = urlMod.fileURLToPath(m[1]!);
    return file.startsWith(PACKAGE + pathMod.sep) && !isMeta(file) && pathMod.basename(file) !== "main.ts";
  });
}

/** Makes an import that fails before `main` runs, in a package with its own entry code, read as one `main` meets. An
 * import that `main.ts` states itself fails before any code runs, so Node reports that one. */
export function reportImportErrors(): void {
  proc.on("uncaughtException", (err) => {
    if (whileImporting(err)) printLine(importError(err));
    else proc.stderr.write(`${(err as { stack?: string })?.stack ?? String(err)}\n`);
    proc.exit(1);
  });
}

function walkKnowledgeModules(dir: string): string[] {
  const out: string[] = [];
  const entries = fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => cmpStr(a.name, b.name));
  for (const entry of entries) {
    if (entry.name.startsWith(".")) continue;
    const full = pathMod.join(dir, entry.name);
    if (entry.isDirectory()) {
      out.push(...walkKnowledgeModules(full));
    } else if (entry.isFile() && entry.name.endsWith(".ts") && !entry.name.endsWith(".d.ts")) {
      out.push(safeRealpath(full));
    }
  }
  return out;
}

export async function load(project: Project): Promise<Graph> {
  if (!(project instanceof Project)) {
    throw new Error("knowledge/main.ts defines no `project = new Project(...)`");
  }
  const pkgDir = PACKAGE;
  const mainFile = safeRealpath(pathMod.join(pkgDir, "main.ts"));
  const files = walkKnowledgeModules(pkgDir).filter((f) => !isMeta(f) && f !== mainFile);
  const bound = new Map<KnowledgeObject, string[]>(
    Object.entries(control).map(([key, val]) => [val, [`control.${key}`]]),
  );

  for (const file of files) {
    const rel = toPosix(pathMod.relative(pkgDir, file)).replace(/\.ts$/, "");
    const modPrefix = (rel.endsWith("/index") ? rel.slice(0, -6) : rel).replace(/\//g, ".");
    const ns = (await import(urlMod.pathToFileURL(file).href)) as Record<string, unknown>;
    for (const [key, val] of Object.entries(ns)) {
      if (typeof val === "function" && val.prototype instanceof KnowledgeObject) {
        registerClassChain(val);
      } else if (typeof val === "function" && val.prototype instanceof Element) {
        Element.register(val);
      } else if (val instanceof KnowledgeObject && val.definedIn() === file) {
        const list = bound.get(val) ?? [];
        list.push(`${modPrefix}.${key}`);
        bound.set(val, list);
      }
    }
  }

  const graph = new Graph(bound, pathMod.join(pkgDir, "main.ts"));
  activate(graph, project);
  return graph;
}

/** The installed standards skill, whose guides every project reads at the moments of a task, or null.
 *
 * `CCLOVER_STANDARDS`, when set, names it and nothing else is tried, so a test can pin the answer.
 */
function standardsDir(): string | null {
  const named = proc.env["CCLOVER_STANDARDS"];
  const homes =
    named !== undefined
      ? [named]
      : [".agents", ".claude"].map((agent) =>
          pathMod.join(osMod.homedir(), agent, "skills", "cclover-project-standards"),
        );
  for (const home of homes) {
    if (fs.existsSync(pathMod.join(home, "knowledge", "__main__.py")) && fs.realpathSync(home) !== fs.realpathSync(ROOT)) {
      return home;
    }
  }
  return null;
}

function registerCommand(
  usage: string,
  does: string,
  arity: readonly [number, number],
  run: (graph: Graph, project: Project, args: readonly string[]) => Promise<void> | void,
): void {
  const name = usage ? usage.split(" ")[0]! : "";
  COMMANDS.set(name, { usage, does, arity, run });
}

function helpText(): string {
  return [...COMMANDS.values()].map(({ usage, does }) => `${usage || "(none)"}: ${does}`).join("\n");
}

registerCommand(
  "",
  "Prints the first layer: goals and standards in full, the areas, how to ask further, the size against the budget, and the health line.",
  [0, 0],
  async (graph, project) => {
    const layer = firstLayer(graph, project);
    const size = estimateTokens(layer);
    const [found, warned] = await evaluate(graph, project, project.check_timeout, size);
    printLine(`${layer}\n\n## Size\nfirst layer: ${size} of ${project.budget} tokens\n\n## Health\n${health(found, warned)}`);
  },
);

registerCommand(
  "check",
  "Lists every failure and then every warning, and exits non-zero when anything fails.",
  [0, 0],
  async (graph, project) => {
    const [found, warned] = await evaluate(graph, project, null, estimateTokens(firstLayer(graph, project)));
    const lines = [
      ...found.map(([subject, problem]) => `${subject}: ${problem}`),
      ...warned.map(([subject, note]) => `warning: ${subject}: ${note}`),
    ];
    printLine(lines.length ? lines.join("\n") : "clean");
    proc.exit(found.length ? 1 : 0);
  },
);

registerCommand(
  "types",
  "Lists every class in effect with its question, arc42 chapter, flags and parameters.",
  [0, 0],
  () => {
    printLine(describeTypes());
  },
);

registerCommand(
  "render",
  "Writes every rendered file whose content differs from its objects, and names them.",
  [0, 0],
  (graph, project) => {
    const generated = graph.objs.filter((o): o is Generated => o instanceof Generated);
    const texts = generated.map((obj) => printed(project, obj.path, obj, () => obj.render()));
    const written: string[] = [];
    generated.forEach((obj, i) => {
      const text = texts[i]!;
      const abs = pathMod.join(ROOT, obj.path);
      if (!pathExists(obj.path) || readText(obj.path) !== text) {
        fs.mkdirSync(pathMod.dirname(abs), { recursive: true });
        fs.writeFileSync(abs, text, "utf-8");
        written.push(obj.path);
      }
    });
    printLine(written.length ? written.map((p) => `wrote ${p}`).join("\n") : "every rendered file is current");
  },
);

/** `compose()`, refused with a clean error when `whole` cannot be printed. */
function printed(project: Project, what: string, whole: Guide | Generated, compose: () => string): string {
  const hint = `${what} cannot be printed, run \`${project.command} check\``;
  let broken: string[];
  try {
    broken = unprintable(whole);
    if (!broken.length) return compose();
  } catch (err: unknown) {
    const e = err as { constructor?: { name?: string }; message?: string };
    fail(`${hint}: ${e?.constructor?.name ?? "Error"}: ${e?.message ?? String(err)}`);
  }
  return fail(`${hint}: ${broken[0]}`);
}

registerCommand(
  "guide <name>",
  "Prints a guide as Markdown, named by the last part of its object's name.",
  [1, 1],
  (graph, project, args) => {
    const guides = graph.objs
      .filter((o): o is Guide => o instanceof Guide)
      .sort((a, b) => cmpStr(guideName(a), guideName(b)));
    const hits = guides.filter((g) => guideName(g) === args[0]);
    if (hits.length === 1) {
      proc.stdout.write(printed(project, `guide ${args[0]}`, hits[0]!, () => hits[0]!.markdown()));
      return;
    }
    const own = guides.map(guideName).join(", ") || "none";
    const standards = standardsDir();
    if (standards === null) {
      fail(
        `no guide ${args[0]}; guides: ${own}; the standards skill's guides were not found: install it under ` +
          "~/.agents/skills or ~/.claude/skills, or set CCLOVER_STANDARDS to its directory",
      );
    }
    const found = cpMod.spawnSync("python3", ["-m", "knowledge", "guide", args[0]!], {
      cwd: standards,
      encoding: "utf-8",
    });
    if (found.status === 0) {
      proc.stdout.write(found.stdout);
      return;
    }
    const message = found.stderr.trim();
    const cut = message.lastIndexOf("guides: ");
    fail(`no guide ${args[0]}; guides: ${own}; standards skill guides: ${(cut < 0 ? "" : message.slice(cut + 8)) || "none"}`);
  },
);

registerCommand(
  "requirements [situation]",
  "Prints the features, their stories and the stories' criteria, each tagged with how it is verified; given a situation, only the stories in it.",
  [0, 1],
  (graph, _project, args) => {
    printLine(requirementTree(graph, args.length ? graph.find(args[0]!) : null).join("\n"));
  },
);

registerCommand(
  "governance [kind]",
  "Prints repository governance: standards, placements, automated rules and managed files; given a kind (`layout`, `workflow`, `knowledge`), only that pillar.",
  [0, 1],
  (graph, project, args) => {
    let kind: GovernanceKind | null = null;
    if (args.length) {
      const hit = GOVERNANCE_KIND_LIST.find((k) => k.value === args[0]);
      if (!hit) {
        fail(
          `unknown governance kind ${args[0]}; kinds: ${GOVERNANCE_KIND_LIST.map((k) => k.value).join(", ")}`,
        );
      }
      kind = hit;
    }
    printLine(governanceView(graph, project, kind).join("\n"));
  },
);

registerCommand(
  "area <module|system>",
  "Prints what a module depends on and what uses it, its parts, and every object belonging to it; `system` prints architectural objects that touch no module.",
  [1, 1],
  (graph, _project, args) => {
    printLine(areaListing(graph, args[0]!).join("\n"));
  },
);

registerCommand(
  "where <path>",
  "Names the module that owns a file and prints its area with each object's binding lines, which is what binds a change to the file.",
  [1, 1],
  (graph, project, args) => {
    const cleanPath = relativePath(args[0]!).replace(/^\.\//, "").replace(/\/+$/, "");
    printLine(whereReport(graph, cleanPath, project.where_budget).join("\n"));
  },
);

registerCommand(
  "show <name>",
  "Prints every field, relation and dependent count of one object in full.",
  [1, 1],
  (graph, _project, args) => {
    printLine(show(graph, graph.find(args[0]!)).join("\n"));
  },
);

registerCommand(
  "list <class>",
  "Prints every object of a class, one line each.",
  [1, 1],
  (graph, _project, args) => {
    const known = classes();
    const cls = known.find((c) => c.name === args[0]);
    if (!cls) {
      fail(`no class ${args[0]}; classes: ${known.map((c) => c.name).sort(cmpStr).join(", ")}`);
    }
    printLine(classListing(graph, cls).join("\n"));
  },
);

registerCommand(
  "dependents <name>",
  "Prints everything resting on an object, directly or not, each with its distance, for judging a change to a premise.",
  [1, 1],
  (graph, _project, args) => {
    printLine(dependentsList(graph, graph.find(args[0]!)).join("\n"));
  },
);

registerCommand(
  "chain <name> [depth]",
  "Prints what rests on an object as a tree, through the fields that link them, three levels deep by default.",
  [1, 2],
  (graph, _project, args) => {
    if (args.length === 2 && !/^\d+$/.test(args[1]!)) fail(`invalid depth: ${args[1]}`);
    const depth = args.length === 2 ? Number(args[1]) : 3;
    printLine(chainTree(graph, graph.find(args[0]!), depth).join("\n"));
  },
);

registerCommand("help", "Describes every command.", [0, 0], () => {
  printLine(helpText());
});

export async function main(project: Project, argv?: readonly string[]): Promise<void> {
  const rawArgs = argv ?? proc.argv.slice(2);
  const command = rawArgs[0] ?? "";
  const args = rawArgs.slice(1);
  const entry = COMMANDS.get(command);
  if (!entry || args.length < entry.arity[0] || args.length > entry.arity[1]) {
    fail(`unknown command or arguments; the commands are:\n${helpText()}`);
  }
  let graph: Graph;
  try {
    graph = await load(project);
  } catch (err: unknown) {
    printLine(importError(err));
    return proc.exit(1);
  }
  await entry.run(graph, project, args);
  proc.exit(0);
}
