const a = require("./lib/a");
const lazy = () => import("./lazy.mjs");
// const ghost = require("./ghost");
require("#internal/id");
require("@shop/ui");
require("@shop/ui/button");
require("outside");
require("./pn/app");
spawn("node", ["child.mjs", `web/templated.js`]);
