import { Project } from "./_meta/index.ts";

export const project = new Project({ name: "Removed", command: "python -m knowledge" });

await (await import("./cli.ts")).main(project);
