/** String helpers that keep the output identical to the Python meta-code's. */

export function cmpStr(a: string, b: string): number {
  return a < b ? -1 : a > b ? 1 : 0;
}

export function pyRepr(s: string): string {
  if (s.includes("'") && !s.includes('"')) {
    return `"${s.replace(/\\/g, "\\\\")}"`;
  }
  return `'${s.replace(/\\/g, "\\\\").replace(/'/g, "\\'")}'`;
}

export function escapeRegExp(s: string): string {
  return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

/** Characters counted as code points, as Python counts them, so every language measures a node the same way. */
export function charLength(s: string): number {
  return [...s].length;
}
