/** Which project files a code file loads, read from its text without running it.
 *
 * Python and TypeScript or JavaScript are read by the same small rules in both meta-code copies: comments and strings are
 * set aside first, then the import statements are resolved to files the project has. */

import { projectFiles, readText } from "./files.ts";
import { scanned } from "./runtime.ts";

export type Language = "python" | "script" | "bash";

const SCRIPT_ENDS = [".ts", ".tsx", ".d.ts", ".js", ".jsx", ".mjs", ".cjs"];
const SCRIPT_SUFFIXES = new Set(["ts", "tsx", "js", "jsx", "mjs", "cjs"]);
const SHEBANG = /^#![ \t]*\S*?(?:env(?:[ \t]+-\S+)*[ \t]+)?(python|node|bash)/;

const PY_TOKEN =
  /#[^\n]*|"""[^"\\]*(?:(?:\\[\s\S]|"(?!""))[^"\\]*)*"""|'''[^'\\]*(?:(?:\\[\s\S]|'(?!''))[^'\\]*)*'''|"(?:\\[\s\S]|[^"\\\n])*"|'(?:\\[\s\S]|[^'\\\n])*'/g;
const PY_FROM =
  /(?:^|[;:])[ \t]*from(?![\p{L}\p{N}_])[ \t]*([.\p{L}\p{N}_]+)[ \t]*(?<![\p{L}\p{N}_])(?:import)(?![\p{L}\p{N}_])[ \t]*(\([^)]*\)|[^\n;]*)/gmu;
const PY_IMPORT = /(?:^|[;:])[ \t]*import[ \t]+([.\p{L}\p{N}_][^\n;]*)/gmu;
const PY_DYNAMIC = /(?<![\p{L}\p{N}_])(?:import_module|__import__)\s*\(\s*"(\d+)"/gu;

const JS_TOKEN = /\/\/[^\n]*|\/\*[\s\S]*?\*\/|"(?:\\[\s\S]|[^"\\\n])*"|'(?:\\[\s\S]|[^'\\\n])*'|[`/{}]/g;
const JS_TEMPLATE = /(?:\\[\s\S]|\$(?!\{)|[^`\\$])*/y;
const JS_REGEX = /\/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n[])+\//y;
// where a `/` starts a regular expression rather than dividing
const JS_BEFORE_REGEX =
  /(?:^|[(,=:[!&|?{;+\-*%^~>]|(?<![\w$.])(?:return|typeof|instanceof|case|delete|void|throw|new|in|of|yield|await|else|do))$/;
const JS_STATIC = /(?<![\w$.])(?:import|export)(?![\w$])[^;"'()=]*?(?<![\w$.])from\s*"(\d+)"/g;
const JS_BARE = /(?<![\w$.])import\s*"(\d+)"/g;
const JS_CALL = /(?<![\w$.])(?:require|import)\s*\(\s*"(\d+)"\s*[,)]/g;

/** The language of a file whose use is checked, else null. */
function language(path: string): Language | null {
  const name = path.slice(path.lastIndexOf("/") + 1);
  const dot = name.lastIndexOf(".");
  if (dot >= 0) {
    const suffix = name.slice(dot + 1);
    if (suffix === "py") return "python";
    return SCRIPT_SUFFIXES.has(suffix) ? "script" : null;
  }
  const found = SHEBANG.exec(readText(path).slice(0, 128));
  if (!found) return null;
  return ({ python: "python", node: "script", bash: "bash" } as const)[found[1] as "python" | "node" | "bash"];
}

/** Each project file whose use is checked, with its language. */
export function codeFiles(): Map<string, Language> {
  return scanned("code", () => {
    const found = new Map<string, Language>();
    for (const p of projectFiles()) {
      const kind = language(p);
      if (kind) found.set(p, kind);
    }
    return found;
  });
}

function files(): Set<string> {
  return scanned("file set", () => new Set(projectFiles()));
}

function read(path: string): string {
  return readText(path).replace(/\r\n?/g, "\n");
}

function dirName(path: string): string {
  return path.slice(0, Math.max(path.lastIndexOf("/"), 0));
}

/** The parts joined and normalised, "" for the project's root; a leading `..` stays and so matches no file. */
function join(...parts: string[]): string {
  const out: string[] = [];
  for (const seg of parts.join("/").split("/")) {
    if (!seg || seg === ".") continue;
    if (seg === ".." && out.length && out[out.length - 1] !== "..") out.pop();
    else out.push(seg);
  }
  return out.join("/");
}

/** The directory and each one above it, the project's root ("") last. */
function ancestors(directory: string): string[] {
  const out: string[] = [];
  for (let d = directory; d; d = dirName(d)) out.push(d);
  return [...out, ""];
}

/** The project files a code file loads, sorted; a Python file also loads the packages that contain it. */
export function imported(path: string): string[] {
  const kind = codeFiles().get(path);
  const found = new Set<string>();
  if (kind === "python") {
    for (const target of pythonImports(path)) found.add(target);
    for (const d of ancestors(dirName(path))) {
      const init = join(d, "__init__.py");
      if (files().has(init)) found.add(init);
    }
  } else if (kind === "script") {
    for (const target of scriptImports(path)) found.add(target);
  }
  found.delete(path);
  return [...found].sort();
}

// --- Python ---------------------------------------------------------------------------------------------------------

function stripPython(text: string): [string, string[]] {
  const strings: string[] = [];
  const code = text.replace(PY_TOKEN, (token) => {
    if (token.startsWith("#")) return "";
    const quote = token.startsWith('"""') || token.startsWith("'''") ? 3 : 1;
    strings.push(token.slice(quote, -quote));
    return `"${strings.length - 1}"`;
  });
  return [code.replaceAll("\\\n", " "), strings];
}

/** A path of parts already normal, which needs no `join`. */
function below(...parts: string[]): string {
  return parts.filter(Boolean).join("/");
}

function moduleFile(base: string): string | null {
  const known = files();
  return [`${base}.py`, below(base, "__init__.py")].find((c) => known.has(c)) ?? null;
}

/** The module at a base path and those of the names that are its submodules. */
function pythonAt(base: string, names: readonly string[]): string[] {
  const found = [moduleFile(base || "__init__"), ...names.map((n) => moduleFile(below(base, n)))];
  return found.filter((f): f is string => f !== null);
}

/** Every name a module or package of the project could be imported by, to pass over the others at once. */
function importable(): Set<string> {
  return scanned("importable", () => new Set([...files()].filter((p) => p.endsWith(".py")).flatMap((p) => p.slice(0, -3).split("/"))));
}

/** Where an absolute import of a file in `folder` is looked up, nearest first. */
function rootsOf(folder: string): string[] {
  return scanned(`roots ${folder}`, () =>
    ancestors(folder).flatMap((above) => {
      // a directory inside a package is not on the import path
      const own = !above || !files().has(below(above, "__init__.py")) ? [above] : [];
      return [...own, below(above, "src")];
    }),
  );
}

/** The files an import of `dotted` in `path` reaches, `names` being what a `from` statement takes. */
function pythonModule(path: string, dotted: string, names: readonly string[]): string[] {
  const level = dotted.length - dotted.replace(/^\.+/, "").length;
  const parts = dotted.slice(level).split(".").filter(Boolean);
  let folder = dirName(path);
  if (level) {
    for (let i = 1; i < level; i++) folder = dirName(folder);
    return pythonAt(below(folder, ...parts), names);
  }
  return scanned(`module ${folder} ${dotted} ${names.join(",")}`, () => {
    if (parts.length && !importable().has(parts[0]!)) return [];
    for (const root of rootsOf(folder)) {
      const found = pythonAt(below(root, ...parts), names);
      if (found.length) return found;
    }
    return [];
  });
}

function words(text: string): string[] {
  return text.split(/\s+/).filter(Boolean);
}

function pythonImports(path: string): string[] {
  const [code, strings] = stripPython(read(path));
  const found: string[] = [];
  for (const m of code.matchAll(PY_FROM)) {
    const names = m[2]!
      .replace(/^[()]+|[()]+$/g, "")
      .split(",")
      .flatMap((n) => words(n).slice(0, 1));
    found.push(...pythonModule(path, m[1]!, names));
  }
  for (const m of code.matchAll(PY_IMPORT)) {
    for (const item of m[1]!.split(",")) {
      const first = words(item)[0];
      if (first) found.push(...pythonModule(path, first, []));
    }
  }
  for (const m of code.matchAll(PY_DYNAMIC)) found.push(...pythonModule(path, strings[Number(m[1])]!, []));
  return found;
}

// --- TypeScript and JavaScript --------------------------------------------------------------------------------------

/** The code with comments removed, and each string, template and regular expression replaced by a placeholder. */
function stripScript(text: string): [string, string[]] {
  const out: string[] = [];
  const strings: string[] = [];
  const depths: number[] = []; // the braces open inside each `${` of a template
  let tail = "";
  let pos = 0;

  const keep = (piece: string) => {
    out.push(piece);
    if (piece.trim()) tail = (tail + piece).trimEnd().slice(-12);
  };
  const string = (value: string) => {
    strings.push(value);
    keep(`"${strings.length - 1}"`);
  };
  const template = (start: number, opened: boolean): number => {
    JS_TEMPLATE.lastIndex = start;
    const end = start + (JS_TEMPLATE.exec(text)?.[0].length ?? 0);
    if (text.startsWith("${", end)) {
      depths.push(0);
      keep("(");
      return end + 2;
    }
    if (opened) string(text.slice(start, end));
    else keep('""');
    return end + 1;
  };

  for (;;) {
    JS_TOKEN.lastIndex = pos;
    const found = JS_TOKEN.exec(text);
    if (!found) break;
    keep(text.slice(pos, found.index));
    const token = found[0];
    pos = found.index + token.length;
    if (token.startsWith("//") || token.startsWith("/*")) {
      out.push(" ");
    } else if ((token.startsWith('"') || token.startsWith("'")) && token.length > 1) {
      string(token.slice(1, -1));
    } else if (token === "`") {
      pos = template(pos, true);
    } else if (token === "/") {
      JS_REGEX.lastIndex = found.index;
      const regex = JS_REGEX.exec(text);
      if (regex && JS_BEFORE_REGEX.test(tail)) {
        keep("_");
        pos = found.index + regex[0].length;
      } else {
        keep(token);
      }
    } else if (token === "{") {
      if (depths.length) depths[depths.length - 1]!++;
      keep(token);
    } else if (depths.length && !depths[depths.length - 1]) {
      depths.pop();
      keep(")");
      pos = template(pos, false);
    } else {
      if (depths.length) depths[depths.length - 1]!--;
      keep(token);
    }
  }
  out.push(text.slice(pos));
  return [out.join(""), strings];
}

function scriptImports(path: string): string[] {
  const [code, strings] = stripScript(read(path));
  return [JS_STATIC, JS_BARE, JS_CALL].flatMap((pattern) =>
    [...code.matchAll(pattern)].flatMap((m) => scriptModule(path, strings[Number(m[1])]!)),
  );
}

/** The files a path without a settled extension means, a JavaScript name standing for its TypeScript source. */
function scriptFile(base: string): string[] {
  const suffix = /\.[mc]?jsx?$/.exec(base)?.[0];
  const candidates = [base, ...SCRIPT_ENDS.map((end) => base + end)];
  if (suffix) candidates.push(...[".ts", ".tsx", ".d.ts"].map((end) => base.slice(0, -suffix.length) + end));
  candidates.push(...SCRIPT_ENDS.map((end) => join(base, "index" + end)));
  const candidate = candidates.find((c) => files().has(c));
  if (candidate === undefined) return [];
  const declared = candidate.replace(/\.[mc]?js$/, ".d.ts");
  return declared !== candidate && files().has(declared) ? [candidate, declared] : [candidate];
}

type Alias = readonly [root: string, target: string];
type Config = readonly [base: string | null, aliases: Map<string, Alias[]>];

function scriptModule(path: string, written: string): string[] {
  const specifier = written.split("?")[0]!;
  const folder = dirName(path);
  if (specifier === "." || specifier === ".." || specifier.startsWith("./") || specifier.startsWith("../")) {
    return scriptFile(join(folder, specifier));
  }
  for (const [base, aliases] of configsOf(folder)) {
    const matches: Array<[number, string, Alias[]]> = [];
    for (const [key, targets] of aliases) {
      const star = key.indexOf("*");
      if (star < 0) {
        if (specifier === key) matches.push([key.length + 1, "", targets]);
        continue;
      }
      const head = key.slice(0, star);
      const end = key.slice(star + 1);
      if (specifier.length >= head.length + end.length && specifier.startsWith(head) && specifier.endsWith(end)) {
        matches.push([head.length, specifier.slice(head.length, specifier.length - end.length), targets]);
      }
    }
    if (matches.length) {
      const [, middle, targets] = matches.reduce((best, m) => (m[0] > best[0] ? m : best));
      for (const [root, target] of targets) {
        const found = scriptFile(join(root, target.replaceAll("*", middle)));
        if (found.length) return found;
      }
    } else if (base !== null) {
      const found = scriptFile(join(base, specifier));
      if (found.length) return found;
    }
  }
  return [];
}

function jsonc(path: string): Record<string, any> {
  const text = read(path)
    .replace(/("(?:\\.|[^"\\\n])*")|\/\/[^\n]*|\/\*[\s\S]*?\*\//g, (_, kept?: string) => kept ?? "")
    .replace(/("(?:\\.|[^"\\\n])*")|,(?=\s*[}\]])/g, (_, kept?: string) => kept ?? "");
  try {
    const data: unknown = JSON.parse(text);
    return data !== null && typeof data === "object" && !Array.isArray(data) ? data : {};
  } catch {
    return {};
  }
}

/** The base directory and the aliases of a tsconfig, what it extends included. */
function config(path: string, seen: ReadonlySet<string>): Config {
  const data = jsonc(path);
  const folder = dirName(path);
  let base: string | null = null;
  const aliases = new Map<string, Alias[]>();
  for (const parent of [data["extends"]].flat()) {
    if (typeof parent !== "string" || !parent.startsWith(".")) continue;
    let target = join(folder, parent);
    if (!files().has(target)) target += ".json";
    if (files().has(target) && !seen.has(target)) {
      const [inherited, more] = config(target, new Set([...seen, path]));
      base = inherited ?? base;
      for (const [key, value] of more) aliases.set(key, value);
    }
  }
  const options = data["compilerOptions"] ?? {};
  if (typeof options.baseUrl === "string") base = join(folder, options.baseUrl);
  const root = base ?? folder;
  for (const [key, targets] of Object.entries<string[]>(options.paths ?? {})) {
    aliases.set(key, targets.map((t): Alias => [root, t]));
  }
  return [base, aliases];
}

/** The configurations of the nearest directory above a file that has any. */
function configsOf(folder: string): Config[] {
  const byFolder = scanned("tsconfig files", () => {
    const found = new Map<string, string[]>();
    for (const p of projectFiles()) {
      const name = p.slice(p.lastIndexOf("/") + 1);
      if (name === "jsconfig.json" || (name.startsWith("tsconfig") && name.endsWith(".json"))) {
        found.set(dirName(p), [...(found.get(dirName(p)) ?? []), p]);
      }
    }
    return found;
  });
  const above = ancestors(folder).find((d) => byFolder.has(d));
  if (above === undefined) return [];
  return scanned(`tsconfig ${above}`, () => byFolder.get(above)!.map((p) => config(p, new Set())));
}

// --- What a command line runs ---------------------------------------------------------------------------------------

/** The project files a command line runs: its program, or what an interpreter is given. */
export function commandFiles(line: string): string[] {
  let parts = words(line);
  while (parts.length && parts[0]!.includes("=")) parts = parts.slice(1);
  const program = parts[0];
  if (program === undefined) return [];
  const known = files();
  if (!["python", "python3", "node", "bash"].includes(program)) {
    return known.has(join(program)) ? [join(program)] : [];
  }
  for (let i = 1; i < parts.length; i++) {
    const word = parts[i]!;
    if (word === "-m" && program.startsWith("python")) {
      const module = parts
        .slice(i + 1, i + 2)
        .join("")
        .replaceAll(".", "/");
      for (const base of [module, join("src", module)]) {
        const found = [`${base}.py`, `${base}/__main__.py`].filter((f) => known.has(f));
        if (found.length) return found;
      }
      return [];
    }
    if (!word.startsWith("-") && known.has(join(word))) return [join(word)];
  }
  return [];
}
