import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "Stock", budget: 2000, command: "python -m knowledge" });

// a project's own command, listed by its own `help`
if (process.argv.slice(2).join(" ") === "help") {
  console.log("case <name>: Shows a case.\nhelp: Describes every command.");
} else {
  await main(project);
}
