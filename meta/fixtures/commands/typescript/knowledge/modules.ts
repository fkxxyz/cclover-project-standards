import { Command, HelpCommand, Module, field } from "./_meta/index.ts";
import { count } from "./needs.ts";

export class Part extends Module.with({
  paths: field<readonly string[]>(),
}) {
  override check() {
    return [];
  }

  override owns(path: string) {
    let best = 0;
    for (const p of this.paths) {
      if ((path === p || path.startsWith(p + "/")) && p.length > best) best = p.length;
    }
    return best;
  }
}

export class Script extends HelpCommand {
  override check() {
    const own = this.line.includes(" remove ") ? ["removes without asking"] : [];
    return [...super.check(), ...own];
  }
}

export const shop = new Part({ summary: "Runs the shop", paths: ["bin"], satisfies: [count] });
export const stock = new Part({ summary: "Counts stock", paths: ["bin/stock"], parent: shop });
export const listed = new Script({ summary: "Lists a shelf", of: stock, line: "bin/shop list [--json] <shelf>" });
export const paged = new Script({ summary: "Lists one page of stock", of: stock, line: "bin/shop list --page <n>" });
export const removed = new Script({ summary: "Removes a shelf", of: shop, line: "bin/shop remove <shelf>" });
export const added = new Script({ summary: "Adds stock", of: shop, line: "bin/shop add --force <item>" });
export const version = new HelpCommand({ summary: "Prints the version", of: shop, line: "bin/shop version" });
export const absent = new Script({ summary: "Runs what is not there", of: shop, line: "bin/absent run" });

export class Tool extends Command {
  override check() {
    return [];
  }
}

export const build = new Tool({ summary: "Builds the site", of: shop, line: "npm run build" });
export const sync = new Tool({ summary: "Syncs the stock", of: shop, line: "python -m tool sync" });
export const job = new Tool({ summary: "Runs the job", of: shop, line: "node bin/job.js sync" });
export const rewrite = new Tool({ summary: "Rewrites history", of: shop, line: "git filter-repo" });
export const install = new Tool({ summary: "Installs a package", of: shop, line: "python -m pip install <package>" });
export const stats = new Script({ summary: "Shows the numbers", of: shop, line: "python -m tool stats --wide" });
