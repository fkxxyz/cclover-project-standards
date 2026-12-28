import { Project, main } from "./_meta/index.ts";
import "./modules.ts"; // created before main(), and still part of the graph

export const project = new Project({ name: "Guides", command: "python -m knowledge" });

await main(project);
