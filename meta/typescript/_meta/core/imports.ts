/** Which project files a code file loads, read from its text without running it.
 *
 * Python and TypeScript or JavaScript are read by the same small rules in both meta-code copies: comments and strings are
 * set aside first, then the import statements are resolved to files the project has. */

import { ancestors, dirName, fileSet, joinPath, projectFiles, readSource, readText } from "./files.ts";
import { pathMod } from "./node.ts";
import { PACKAGE, ROOT, scanned } from "./runtime.ts";
import { scriptImports, scriptStrings } from "./script.ts";

export type Language = "python" | "script" | "bash";

const SCRIPT_SUFFIXES = new Set(["ts", "tsx", "js", "jsx", "mjs", "cjs"]);
const SHEBANG =
  /^#![ \t]*(?:\S*\/)?(?:env(?:[ \t]+(?:-\S+|\w+=\S*))*[ \t]+)?(python|node|bun|deno|tsx|bash|zsh|dash|sh)(?![A-Za-z_-])/;
const LANGUAGES: Record<string, Language> = {
  python: "python",
  node: "script",
  bun: "script",
  deno: "script",
  tsx: "script",
  bash: "bash",
};
const SH_COMMENT = /(?<![^\s;&|(])#[^\n]*/g;
const SH_WORD = /[^\s;&|()<>="'`]+/g;
// what follows a directory held by a variable or a substitution, such as `$here/` or `$(dirname "$0")/`
const SH_LED = /(?:\$\w+|\$\{[^{}\n]*\}|\$\((?:[^()\n]|\([^()\n]*\))*\)|`[^`\n]*`)["']?\/+([^\s;&|()<>="'`]+)/g;

const PY_TOKEN =
  /#[^\n]*|"""[^"\\]*(?:(?:\\[\s\S]|"(?!""))[^"\\]*)*"""|'''[^'\\]*(?:(?:\\[\s\S]|'(?!''))[^'\\]*)*'''|"(?:\\[\s\S]|[^"\\\n])*"|'(?:\\[\s\S]|[^'\\\n])*'/g;
const PY_FROM =
  /(?:^|[;:])[ \t]*from(?![\p{L}\p{N}_])[ \t]*([.\p{L}\p{N}_]+)[ \t]*(?<![\p{L}\p{N}_])(?:import)(?![\p{L}\p{N}_])[ \t]*(\([^)]*\)|[^\n;]*)/gmu;
const PY_IMPORT = /(?:^|[;:])[ \t]*import[ \t]+([.\p{L}\p{N}_][^\n;]*)/gmu;
const PY_DYNAMIC = /(?<![\p{L}\p{N}_])(?:import_module|__import__)\s*\(\s*"(\d+)"/gu;

/** The language of a file whose use is checked, else null. */
function language(path: string): Language | null {
  const name = path.slice(path.lastIndexOf("/") + 1);
  const dot = name.lastIndexOf(".");
  if (dot >= 0) {
    const suffix = name.slice(dot + 1);
    if (suffix === "py") return "python";
    return SCRIPT_SUFFIXES.has(suffix) ? "script" : null;
  }
  return LANGUAGES[shebang(path)] ?? null;
}

/** The interpreter a file's first line names, or "". */
function shebang(path: string): string {
  return SHEBANG.exec(readText(path).slice(0, 128))?.[1] ?? "";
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

/** The project files a code file or shell script loads or names by path, sorted; a Python file also loads the packages
 * that contain it. */
export function imported(path: string): string[] {
  const kind = codeFiles().get(path);
  const found = new Set<string>();
  let named: readonly string[] = [];
  if (kind === "python") {
    const [code, strings] = stripPython(readSource(path));
    named = strings;
    for (const target of pythonImports(path, code, strings)) found.add(target);
    for (const d of ancestors(dirName(path))) {
      const init = joinPath(d, "__init__.py");
      if (fileSet().has(init)) found.add(init);
    }
  } else if (kind === "script") {
    for (const target of scriptImports(path)) found.add(target);
    named = scriptStrings(path);
  } else if (kind === "bash" || (fileSet().has(path) && isShell(path))) {
    const text = readSource(path).replace(SH_COMMENT, "");
    // such a directory is taken to be the script's own or the root
    named = [...(text.match(SH_WORD) ?? []), ...Array.from(text.matchAll(SH_LED), (m) => m[1]!)];
  }
  // what the knowledge names by path it declares through its objects, not by running it
  if (!pathMod.join(ROOT, path).startsWith(PACKAGE + pathMod.sep)) {
    for (const target of namedFiles(path, named)) found.add(target);
  }
  found.delete(path);
  return [...found].sort();
}

/** A shell script whose own use is not checked, but which is read for what it runs once something reaches it. */
function isShell(path: string): boolean {
  const name = path.slice(path.lastIndexOf("/") + 1);
  if (name.includes(".")) return name.endsWith(".sh");
  return ["sh", "zsh", "dash"].includes(shebang(path));
}

/** The project files that strings or shell words name, from the file's directory or else from the root. */
function namedFiles(path: string, words: readonly string[]): string[] {
  const known = fileSet();
  return words.flatMap((word) => {
    if (!word || word.startsWith("/") || word.endsWith("/")) return [];
    const target = [dirName(path), ""].map((base) => joinPath(base, word)).find((t) => known.has(t));
    return target === undefined ? [] : [target];
  });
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
  const known = fileSet();
  return [`${base}.py`, below(base, "__init__.py")].find((c) => known.has(c)) ?? null;
}

/** The module at a base path and those of the names that are its submodules. */
function pythonAt(base: string, names: readonly string[]): string[] {
  const found = [moduleFile(base || "__init__"), ...names.map((n) => moduleFile(below(base, n)))];
  return found.filter((f): f is string => f !== null);
}

/** Every name a module or package of the project could be imported by, to pass over the others at once. */
function importable(): Set<string> {
  return scanned("importable", () => new Set([...fileSet()].filter((p) => p.endsWith(".py")).flatMap((p) => p.slice(0, -3).split("/"))));
}

/** Where an absolute import of a file in `folder` is looked up, nearest first. */
function rootsOf(folder: string): string[] {
  return scanned(`roots ${folder}`, () =>
    ancestors(folder).flatMap((above) => {
      // a directory inside a package is not on the import path
      const own = !above || !fileSet().has(below(above, "__init__.py")) ? [above] : [];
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

function pythonImports(path: string, code: string, strings: readonly string[]): string[] {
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

// --- What a command line runs ---------------------------------------------------------------------------------------

/** The project files a command line runs: its program, or what an interpreter is given. */
export function commandFiles(line: string): string[] {
  let parts = words(line);
  while (parts.length && parts[0]!.includes("=")) parts = parts.slice(1);
  const program = parts[0];
  if (program === undefined) return [];
  const known = fileSet();
  if (!["python", "python3", "node", "bun", "deno", "bash", "sh"].includes(program)) {
    return known.has(joinPath(program)) ? [joinPath(program)] : [];
  }
  for (let i = 1; i < parts.length; i++) {
    const word = parts[i]!;
    if (word === "-m" && program.startsWith("python")) {
      const module = parts
        .slice(i + 1, i + 2)
        .join("")
        .replaceAll(".", "/");
      for (const base of [module, joinPath("src", module)]) {
        const found = [`${base}.py`, `${base}/__main__.py`].filter((f) => known.has(f));
        if (found.length) return found;
      }
      return [];
    }
    if (!word.startsWith("-") && known.has(joinPath(word))) return [joinPath(word)];
  }
  return [];
}
