/** The project's files: which there are, how a pattern matches them, and whether a path exists. */

import { cpMod, fs, pathMod, type MiniDirent } from "./node.ts";
import { ROOT, scanned } from "./runtime.ts";
import { cmpStr, escapeRegExp } from "./text.ts";

export function toPosix(p: string): string {
  return p.split(pathMod.sep).join("/").replace(/^\.\//, "");
}

export function normRel(p: string): string {
  const parts: string[] = [];
  for (const seg of p.replace(/\\/g, "/").split("/")) {
    if (!seg || seg === ".") continue;
    if (seg === "..") parts.pop();
    else parts.push(seg);
  }
  return parts.join("/");
}

export function safeRealpath(p: string): string {
  try {
    return fs.realpathSync(p);
  } catch {
    return pathMod.resolve(p);
  }
}

/** Checks whether `relPath` under `ROOT` exists. */
export function pathExists(relPath: string): boolean {
  return fs.existsSync(pathMod.join(ROOT, relPath));
}

/** Checks whether `relPath` under `ROOT` is an existing directory. */
export function isDir(relPath: string): boolean {
  const target = pathMod.join(ROOT, relPath);
  try {
    return fs.existsSync(target) && fs.statSync(target).isDirectory();
  } catch {
    return false;
  }
}

/** Checks whether `relPath` under `ROOT` is an existing regular file. */
export function isFile(relPath: string): boolean {
  const target = pathMod.join(ROOT, relPath);
  try {
    return fs.existsSync(target) && fs.statSync(target).isFile();
  } catch {
    return false;
  }
}

/** Whether a word of a command line names a file inside the project. */
export function isProjectFile(path: string): boolean {
  return !pathMod.isAbsolute(path) && !path.split("/").includes("..") && isFile(path);
}

/** Whether a dotted Python module name is a module or package inside the project. */
export function isProjectModule(name: string): boolean {
  const path = name.replaceAll(".", "/");
  return isProjectFile(`${path}.py`) || isDir(path);
}

/** Reads `relPath` under `ROOT` as UTF-8 text. */
export function readText(relPath: string): string {
  return fs.readFileSync(pathMod.join(ROOT, relPath), "utf-8");
}

const COMPILED = new Map<string, RegExp>();

export function globMatch(filePath: string, pattern: string): boolean {
  let rx = COMPILED.get(pattern);
  if (!rx) COMPILED.set(pattern, (rx = compileGlob(pattern)));
  return rx.test(filePath);
}

/** The expression a pattern stands for, built once: rules match every project file against every pattern. */
function compileGlob(pattern: string): RegExp {
  const pat = pattern.replace(/^\/+|\/+$/g, "");
  // `dir/**` is the directory itself and all below it, its name literal
  if (pat.endsWith("/**")) return new RegExp(`^${escapeRegExp(pat.slice(0, -3))}(?:/[\\s\\S]*)?$`);
  const parts = pat.split("/");
  const rx: string[] = [];
  for (let i = 0; i < parts.length; i++) {
    const part = parts[i]!;
    if (part === "**") {
      rx.push(i === parts.length - 1 ? ".*" : "(?:.+/)?");
    } else {
      let seg = "";
      for (const c of part) {
        seg += c === "*" ? "[^/]*" : c === "?" ? "[^/]" : escapeRegExp(c);
      }
      rx.push(seg + (i < parts.length - 1 ? "/" : ""));
    }
  }
  return new RegExp(`^(?:${rx.join("")})$`);
}

function walkFiles(absDir: string): string[] {
  const out: string[] = [];
  let entries: MiniDirent[];
  try {
    entries = fs.readdirSync(absDir, { withFileTypes: true });
  } catch {
    return out;
  }
  entries.sort((a, b) => cmpStr(a.name, b.name));
  for (const entry of entries) {
    if (entry.name.startsWith(".") || entry.name === "__pycache__" || entry.name === "node_modules") {
      continue;
    }
    const full = pathMod.join(absDir, entry.name);
    if (entry.isDirectory()) {
      out.push(...walkFiles(full));
    } else if (entry.isFile()) {
      out.push(toPosix(pathMod.relative(ROOT, full)));
    }
  }
  return out;
}

export function projectFiles(): string[] {
  return scanned("files", scanFiles);
}

function scanFiles(): string[] {
  let files: string[] | null = null;
  const inGit =
    pathExists(".git") ||
    cpMod.spawnSync("git", ["rev-parse", "--is-inside-work-tree"], { cwd: ROOT, encoding: "utf-8" }).status === 0;
  if (inGit) {
    const done = cpMod.spawnSync(
      "git",
      ["ls-files", "-z", "--cached", "--others", "--exclude-standard"],
      { cwd: ROOT, encoding: "utf-8" },
    );
    if (done.status === 0) {
      files = done.stdout
        .split("\0")
        .filter((p) => p.length > 0 && isFile(p))
        .sort(cmpStr);
    }
  }
  if (files === null) {
    files = walkFiles(ROOT);
  }
  return files;
}

export function relativePath(filename: string): string {
  const abs = safeRealpath(filename);
  const rel = toPosix(pathMod.relative(ROOT, abs));
  return rel.startsWith("..") ? filename : rel;
}

export function missingPath(relPath: string): string[] {
  return pathExists(relPath) ? [] : [`path does not exist: ${relPath}`];
}

export function fileSet(): Set<string> {
  return scanned("file set", () => new Set(projectFiles()));
}

export function readSource(path: string): string {
  return readText(path).replace(/\r\n?/g, "\n");
}

export function dirName(path: string): string {
  return path.slice(0, Math.max(path.lastIndexOf("/"), 0));
}

/** The parts joined and normalised, "" for the project's root; a leading `..` stays and so matches no file. */
export function joinPath(...parts: string[]): string {
  const out: string[] = [];
  for (const seg of parts.join("/").split("/")) {
    if (!seg || seg === ".") continue;
    if (seg === ".." && out.length && out[out.length - 1] !== "..") out.pop();
    else out.push(seg);
  }
  return out.join("/");
}

/** The directory and each one above it, the project's root ("") last. */
export function ancestors(directory: string): string[] {
  const out: string[] = [];
  for (let d = directory; d; d = dirName(d)) out.push(d);
  return [...out, ""];
}
