/** Which project files a TypeScript or JavaScript file loads: its specifiers, tsconfig aliases and package.json names. */

import { ancestors, dirName, fileSet, globMatch, joinPath, projectFiles, readSource } from "./files.ts";
import { scanned } from "./runtime.ts";

const SCRIPT_ENDS = [".ts", ".tsx", ".d.ts", ".js", ".jsx", ".mjs", ".cjs"];
const JS_TOKEN = /\/\/[^\n]*|\/\*[\s\S]*?\*\/|"(?:\\[\s\S]|[^"\\\n])*"|'(?:\\[\s\S]|[^'\\\n])*'|[`/{}]/g;
const JS_TEMPLATE = /(?:\\[\s\S]|\$(?!\{)|[^`\\$])*/y;
const JS_REGEX = /\/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n[])+\//y;
// where a `/` starts a regular expression rather than dividing
const JS_BEFORE_REGEX =
  /(?:^|[(,=:[!&|?{;+\-*%^~>]|(?<![\w$.])(?:return|typeof|instanceof|case|delete|void|throw|new|in|of|yield|await|else|do))$/;
const JS_STATIC = /(?<![\w$.])(?:import|export)(?![\w$])[^;"'()=]*?(?<![\w$.])from\s*"(\d+)"/g;
const JS_BARE = /(?<![\w$.])import\s*"(\d+)"/g;
const JS_CALL = /(?<![\w$.])(?:require|import)\s*\(\s*"(\d+)"\s*[,)]/g;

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

/** Every string of a file, comments aside. */
export function scriptStrings(path: string): string[] {
  return stripScript(readSource(path))[1];
}

export function scriptImports(path: string): string[] {
  const [code, strings] = stripScript(readSource(path));
  return [JS_STATIC, JS_BARE, JS_CALL].flatMap((pattern) =>
    [...code.matchAll(pattern)].flatMap((m) => scriptModule(path, strings[Number(m[1])]!)),
  );
}

/** The files a path without a settled extension means, a JavaScript name standing for its TypeScript source. */
function scriptFile(base: string): string[] {
  const suffix = /\.[mc]?jsx?$/.exec(base)?.[0];
  const candidates = [base, ...SCRIPT_ENDS.map((end) => base + end)];
  if (suffix) candidates.push(...[".ts", ".tsx", ".d.ts"].map((end) => base.slice(0, -suffix.length) + end));
  candidates.push(...SCRIPT_ENDS.map((end) => joinPath(base, "index" + end)));
  const candidate = candidates.find((c) => fileSet().has(c));
  if (candidate === undefined) return [];
  const declared = candidate.replace(/\.[mc]?js$/, ".d.ts");
  return declared !== candidate && fileSet().has(declared) ? [candidate, declared] : [candidate];
}

type Alias = readonly [root: string, target: string];
type Config = readonly [base: string | null, aliases: Map<string, Alias[]>];

function scriptModule(path: string, written: string): string[] {
  const specifier = written.split("?")[0]!;
  const folder = dirName(path);
  if (specifier === "." || specifier === ".." || specifier.startsWith("./") || specifier.startsWith("../")) {
    return scriptFile(joinPath(folder, specifier));
  }
  for (const [base, aliases] of configsOf(folder)) {
    const hit = matched(specifier, aliases);
    if (hit) {
      const [middle, targets] = hit;
      for (const [root, target] of targets) {
        const found = scriptFile(joinPath(root, target.replaceAll("*", middle)));
        if (found.length) return found;
      }
    } else if (base !== null) {
      const found = scriptFile(joinPath(base, specifier));
      if (found.length) return found;
    }
  }
  return specifier.startsWith("#") ? subpathImport(path, specifier) : packageModule(path, specifier);
}

/** What the longest matching key of a table of aliases, exports or imports gives, and what its `*` stands for. */
function matched<T>(specifier: string, table: Iterable<readonly [string, T]>): [string, T] | null {
  let best: [number, string, T] | null = null;
  for (const [key, value] of table) {
    const star = key.indexOf("*");
    let found: [number, string, T] | null = null;
    if (star < 0) {
      if (specifier === key) found = [key.length + 1, "", value];
    } else {
      const head = key.slice(0, star);
      const end = key.slice(star + 1);
      if (specifier.length >= head.length + end.length && specifier.startsWith(head) && specifier.endsWith(end)) {
        found = [head.length, specifier.slice(head.length, specifier.length - end.length), value];
      }
    }
    if (found && (!best || found[0] > best[0])) best = found;
  }
  return best && [best[1], best[2]];
}

// --- package.json ---------------------------------------------------------------------------------------------------

function manifestOf(folder: string): Record<string, any> | null {
  const path = joinPath(folder, "package.json");
  if (!fileSet().has(path)) return null;
  return scanned(`manifest ${folder}`, () => jsonc(path));
}

/** Every target an entry of `exports` or `imports` names, under whichever condition. */
function leaves(value: unknown): string[] {
  if (typeof value === "string") return [value];
  return value !== null && typeof value === "object" ? Object.values(value).flatMap(leaves) : [];
}

/** A `#` import, which the nearest package.json above the file resolves. */
function subpathImport(path: string, specifier: string): string[] {
  for (const above of ancestors(dirName(path))) {
    const manifest = manifestOf(above);
    if (manifest === null) continue;
    const hit = matched<unknown>(specifier, Object.entries(manifest["imports"] ?? {}));
    if (!hit) return [];
    return leaves(hit[1]).flatMap((written) => {
      const target = written.replaceAll("*", hit[0]);
      if (target.startsWith("./")) return scriptFile(joinPath(above, target));
      return target.startsWith("#") ? [] : scriptModule(path, target);
    });
  }
  return [];
}

/** The files of a workspace package that an import by its name loads. */
function packageModule(path: string, specifier: string): string[] {
  const parts = specifier.split("/");
  const size = specifier.startsWith("@") ? 2 : 1;
  const folder = workspace(dirName(path)).get(parts.slice(0, size).join("/"));
  if (folder === undefined) return [];
  const manifest = manifestOf(folder) ?? {};
  const subpath = parts.slice(size).join("/");
  let exports: unknown = manifest["exports"];
  if (exports === undefined || exports === null) {
    const target: unknown = subpath || manifest["main"];
    return scriptFile(joinPath(folder, typeof target === "string" ? target : "index"));
  }
  if (!(typeof exports === "object" && !Array.isArray(exports) && Object.keys(exports!).some((k) => k.startsWith(".")))) {
    exports = { ".": exports };
  }
  const hit = matched<unknown>(subpath ? `./${subpath}` : ".", Object.entries(exports as object));
  if (!hit) return [];
  return leaves(hit[1]).flatMap((target) => scriptFile(joinPath(folder, target.replaceAll("*", hit[0]))));
}

/** The patterns under `packages:` of a pnpm-workspace.yaml, listed one a line or in brackets. */
function pnpmPackages(text: string): string[] {
  const patterns: string[] = [];
  let inside = false;
  for (const written of text.split("\n")) {
    let line = written.replace(/(^|\s)#.*/, "").trimEnd();
    if (line.startsWith("packages:")) {
      inside = true;
      line = line.slice("packages:".length);
    } else if (line && !" \t-".includes(line[0]!)) {
      inside = false;
    }
    if (!inside) continue;
    for (const m of line.matchAll(/'([^']*)'|"([^"]*)"|([^\s,[\]'"]+)/g)) {
      const pattern = m[1] ?? m[2] ?? m[3]!;
      if (pattern !== "-") patterns.push(pattern);
    }
  }
  return patterns;
}

function workspacePatterns(folder: string): string[] {
  let declared: any = manifestOf(folder)?.["workspaces"];
  if (declared && !Array.isArray(declared)) declared = declared.packages;
  const patterns: string[] = Array.isArray(declared) ? declared.filter((p) => typeof p === "string") : [];
  const pnpm = joinPath(folder, "pnpm-workspace.yaml");
  if (fileSet().has(pnpm)) patterns.push(...pnpmPackages(readSource(pnpm)));
  return patterns;
}

/** Name -> directory of each package of the nearest workspace declared above a file. */
function workspace(folder: string): Map<string, string> {
  return scanned(`workspace ${folder}`, () => {
    const members = new Map<string, string>();
    const root = ancestors(folder).find((d) => workspacePatterns(d).length);
    if (root === undefined) return members;
    const patterns = workspacePatterns(root);
    const strip = (p: string) => p.replace(/^\.\//, "");
    const wanted = patterns.filter((p) => !p.startsWith("!")).map(strip);
    const unwanted = patterns.filter((p) => p.startsWith("!")).map((p) => strip(p.slice(1)));
    for (const p of projectFiles()) {
      if (p.slice(p.lastIndexOf("/") + 1) !== "package.json") continue;
      const directory = dirName(p);
      if (root && directory !== root && !directory.startsWith(root + "/")) continue;
      const inner = directory.slice(root.length).replace(/^\/+/, "");
      if (inner && (!wanted.some((g) => globMatch(inner, g)) || unwanted.some((g) => globMatch(inner, g)))) continue;
      const name: unknown = manifestOf(directory)?.["name"];
      if (typeof name === "string") members.set(name, directory);
    }
    return members;
  });
}

function jsonc(path: string): Record<string, any> {
  const text = readSource(path)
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
    let target = joinPath(folder, parent);
    if (!fileSet().has(target)) target += ".json";
    if (fileSet().has(target) && !seen.has(target)) {
      const [inherited, more] = config(target, new Set([...seen, path]));
      base = inherited ?? base;
      for (const [key, value] of more) aliases.set(key, value);
    }
  }
  const options = data["compilerOptions"] ?? {};
  if (typeof options.baseUrl === "string") base = joinPath(folder, options.baseUrl);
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
