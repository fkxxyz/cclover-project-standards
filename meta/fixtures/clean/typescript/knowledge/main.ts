import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "Shop", budget: 2000, where_budget: 300 });

await main(project);
