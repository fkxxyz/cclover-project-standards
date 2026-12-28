import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "Unrenderable", command: "python -m knowledge" });

await main(project);
