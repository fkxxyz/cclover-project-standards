import {
  Command,
  Debt,
  Decision,
  EveryFileIsUsed,
  EveryTestIsReferenced,
  Guide,
  Module,
  Rejected,
  Section,
  field,
} from "./_meta/index.ts";
import { busy, sell, sold } from "./needs.ts";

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

/** A part whose files its own data names. */
export class Listed extends Part {
  override entryFiles(): [string, readonly string[]] {
    return ["the list of", ["jobs/listed.py"]];
  }
}

export class Script extends Command {
  override check() {
    return [];
  }
}

export const shop = new Part({
  summary: "Sells",
  paths: ["shop", "bin", "src", "tests", "checks"],
  satisfies: [sell],
  entries: ["tests/conftest.py", "bin/launch", "bin/hook"],
});
export const web = new Part({
  summary: "Serves the shop",
  paths: ["web"],
  satisfies: [sell],
  entries: ["web/vite.config.ts", "web/plugins/**"],
});
export const jobs = new Listed({ summary: "Runs the listed jobs", paths: ["jobs"], satisfies: [sell] });
export const tool = new Script({ summary: "Sells from a terminal", of: shop, line: "bin/tool <item>" });
export const admin = new Script({ summary: "Administers the shop", of: shop, line: "python -m shop.cli" });
export const serve = new Script({ summary: "Serves pages", of: web, line: "node --trace-warnings web/server.js" });
export const job = new Script({ summary: "Runs a job through the launcher", of: shop, line: "bin/launch shop/passed.py <day>" });

export const running = new Guide({ summary: "How to run the shop.", title: "Running", when: busy, serves: [sell] });
export const commands = new Section({ of: running, summary: "Commands", items: [tool, admin, serve, job] });

export const tests_kept = new EveryTestIsReferenced({
  summary: "Every test is referenced",
  because: [sold],
  glob: "tests/test_*.py",
  unmigrated: ["tests/test_old.py"],
});
export const kept = new Decision({
  summary: "An operator loads it by hand",
  because: [sold],
  why: "The operator loads it by hand, so the file is used though no entry names it.",
  options: [new Rejected("Delete it", "Deleting it removes a file the operator loads by hand.")],
});
export const owed = new Debt({ summary: "It is to be removed", concerns: [shop] });
export const every_used = new EveryFileIsUsed({
  summary: "Every code file is used",
  because: [sold],
  whitelist: { "shop/kept.py": kept, "shop/owed.py": owed, "shop/pricing.py": kept },
});
