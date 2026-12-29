// Build-time only. No JavaScript engine or external data files are shipped.
const fs = require("node:fs");
global.window = {};
require("../../js/i18n.js");
const data = require("../../data/apex_launch_options.json");
const dir = ".tmp/native/";
const order = ["popular", "fps", "display", "startup", "cpu", "input", "audio", "config", "integration", "cvar_liveapi", "network",
  "cvar_hud", "cvar_perf", "cvar_input", "cvar_anim", "cvar_audio", "legacy", "security", "not_apex",
  "render_internal", "debug_log", "memory", "platform", "devtools", "cvar_net"];
const tiers = ["basic", "advanced", "expert", "hidden"];
for (const o of data.options) {
  if (!order.includes(o.category) || !tiers.includes(o.ui_tier)) throw Error("Unknown group for " + o.flag);
  if (o.ui_tier !== "hidden" && (o.syntax !== (o.value.kind === "none" ? "{flag}" : "{flag} {value}") ||
      (o.value.pattern && o.value.pattern !== "^-?\\d+ -?\\d+ -?\\d+$"))) {
    throw Error("Check native value formatting for " + o.flag);
  }
  o.order = order.indexOf(o.category) * tiers.length + tiers.indexOf(o.ui_tier);
  o.group = o.popular_rank ? 0 : order.indexOf(o.category) + (o.ui_tier === "hidden" ? order.length : 0);
}
data.options.sort((a, b) => a.order - b.order);
const catalog = {
  strings: window.APEX_I18N, options: data.options, sources: data.sources, categories: data.categories,
  app: String(data.steam_app_id), date: data.compiled_at, build: data.binary_scan.build.split(/[：:]/)[1].split("（")[0]
};
fs.writeFileSync(dir + "catalog.json", JSON.stringify(catalog));
const png = fs.readFileSync("desktop/icon.png");
const header = Buffer.alloc(22);
header.writeUInt16LE(1, 2);
header.writeUInt16LE(1, 4);
header.writeUInt16LE(1, 10);
header.writeUInt16LE(32, 12);
header.writeUInt32LE(png.length, 14);
header.writeUInt32LE(header.length, 18);
fs.writeFileSync(dir + "app.ico", Buffer.concat([header, png]));
fs.writeFileSync(dir + "app.rc", '1 ICON ".tmp/native/app.ico"\n101 RCDATA ".tmp/native/catalog.json"\n');
