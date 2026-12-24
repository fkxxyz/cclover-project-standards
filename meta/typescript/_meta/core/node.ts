/** The Node built-ins the meta-code uses, declared here because the package depends on no `@types/node`. */

export interface MiniDirent {
  readonly name: string;
  isDirectory(): boolean;
  isFile(): boolean;
}

interface MiniStats {
  isDirectory(): boolean;
  isFile(): boolean;
}

interface MiniFs {
  existsSync(p: string): boolean;
  statSync(p: string): MiniStats;
  readdirSync(p: string, opts: { withFileTypes: true }): MiniDirent[];
  readFileSync(p: string, enc: "utf-8"): string;
  writeFileSync(p: string, data: string, enc: "utf-8"): void;
  mkdirSync(p: string, opts: { recursive: true }): void;
  realpathSync(p: string): string;
}

interface MiniPath {
  readonly sep: string;
  dirname(p: string): string;
  basename(p: string, ext?: string): string;
  isAbsolute(p: string): boolean;
  extname(p: string): string;
  join(...paths: string[]): string;
  relative(from: string, to: string): string;
  resolve(...paths: string[]): string;
}

interface MiniUrl {
  fileURLToPath(u: string): string;
  pathToFileURL(p: string): { readonly href: string };
}

interface MiniSpawnResult {
  readonly status: number | null;
  readonly stdout: string;
  readonly stderr: string;
  readonly error?: { readonly code?: string };
}

interface MiniStream {
  setEncoding(encoding: "utf-8"): MiniStream;
  on(event: "data", listener: (chunk: string) => void): void;
  destroy(): void;
}

interface MiniChild {
  readonly stdout: MiniStream;
  readonly stderr: MiniStream;
  on(event: "error", listener: () => void): void;
  on(event: "close", listener: (status: number | null) => void): void;
  kill(signal: "SIGKILL"): void;
}

interface MiniChildProcess {
  spawn(cmd: string, args: readonly string[], opts: { cwd: string; stdio: readonly ("ignore" | "pipe")[] }): MiniChild;
  spawnSync(
    cmd: string,
    args: readonly string[],
    opts: { cwd: string; encoding: "utf-8"; stdio?: readonly ("ignore" | "pipe")[]; timeout?: number },
  ): MiniSpawnResult;
}

interface MiniOs {
  homedir(): string;
}

interface MiniUtil {
  TextEncoder: new () => { encode(s: string): { readonly length: number } };
}

export interface MiniCallSite {
  getFileName(): string | undefined;
  isConstructor(): boolean;
}

interface MiniProcess {
  readonly execPath: string;
  readonly argv: readonly string[];
  readonly env: Readonly<Record<string, string | undefined>>;
  readonly stdout: { write(s: string): boolean };
  readonly stderr: { write(s: string): boolean };
  exit(code?: number): never;
  on(event: "uncaughtException", listener: (err: unknown) => void): void;
  getBuiltinModule(id: "node:fs"): MiniFs;
  getBuiltinModule(id: "node:path"): MiniPath;
  getBuiltinModule(id: "node:url"): MiniUrl;
  getBuiltinModule(id: "node:child_process"): MiniChildProcess;
  getBuiltinModule(id: "node:util"): MiniUtil;
  getBuiltinModule(id: "node:os"): MiniOs;
}

export const proc = (globalThis as unknown as { process: MiniProcess }).process;
export const fs = proc.getBuiltinModule("node:fs");
export const pathMod = proc.getBuiltinModule("node:path");
export const urlMod = proc.getBuiltinModule("node:url");
export const cpMod = proc.getBuiltinModule("node:child_process");

export const osMod = proc.getBuiltinModule("node:os");

const utilMod = proc.getBuiltinModule("node:util");

const utf8Encoder = new utilMod.TextEncoder();

export function utf8Bytes(s: string): number {
  return utf8Encoder.encode(s).length;
}

export function printLine(text: string): void {
  proc.stdout.write(text + "\n");
}

/** Ends the command with a message on stderr. */
export function fail(message: string): never {
  proc.stderr.write(message + "\n");
  return proc.exit(1);
}
