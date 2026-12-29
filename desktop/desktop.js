// Desktop (.exe) glue. Only active inside the Neutralino window; does nothing in a normal browser.
(function () {
  "use strict";
  if (!window.Neutralino || !window.NL_PORT) return;
  Neutralino.init();
  var cache = {};
  function key(k) { return String(k).replace(/[^A-Za-z0-9_-]/g, "_"); }
  window.APEX_STORE = {
    get: function (k) { return Object.prototype.hasOwnProperty.call(cache, k) ? cache[k] : null; },
    set: function (k, v) {
      cache[k] = v;
      Neutralino.storage.setData(key(k), v).catch(function () { /* keep going without persistence */ });
    }
  };
  var STORE_KEY = "apexLaunchHelper.v1";
  window.APEX_BOOT = Neutralino.storage.getData(key(STORE_KEY))
    .then(function (v) { cache[STORE_KEY] = v; }, function () { /* first run: nothing saved yet */ });

  // Walk Valve KeyValues without materializing unrelated Steam preferences.
  function apexOptions(text) {
    var path = ["userlocalconfigstore", "software", "valve", "steam", "apps", String(window.APEX_DATA.steam_app_id)];
    var token = /\s+|\/\/[^\r\n]*|"(?:\\.|[^"\\])*"|[{}]|[^\s"{}]+/gy;
    var stack = [], name = null, found = false, options = "";
    while (token.lastIndex < text.length) {
      var match = token.exec(text);
      if (!match) throw new Error("Invalid VDF");
      var part = match[0];
      if (/^\s|^\/\//.test(part)) continue;
      if (part === "{") {
        if (name === null) throw new Error("Missing VDF key");
        stack.push(name);
        name = null;
        if (stack.length === path.length && path.every(function (key, i) { return stack[i] === key; })) found = true;
      } else if (part === "}") {
        if (!stack.length || name !== null) throw new Error("Invalid VDF block");
        if (found && stack.length === path.length) return { status: options.trim() ? "steamLoaded" : "steamEmpty", text: options };
        stack.pop();
      } else {
        var value = part[0] === '"' ? part.slice(1, -1) : part;
        if (name === null) {
          name = value.toLowerCase();
        } else {
          if (found && stack.length === path.length && name === "launchoptions") {
            options = value.replace(/\\(["\\])/g, "$1");
          }
          name = null;
        }
      }
    }
    if (stack.length || name !== null || !text.trim()) throw new Error("Incomplete VDF");
    return { status: "steamNoApex" };
  }

  window.APEX_READ_STEAM = async function () {
    // Fixed registry queries only. Never put paths, user input or launch options in a command.
    var location = await Neutralino.os.execCommand("chcp 65001 >nul && %SystemRoot%\\System32\\reg.exe query HKCU\\Software\\Valve\\Steam /v SteamPath");
    var root = /^\s*SteamPath\s+REG_SZ\s+([A-Z]:[\\/].*?)\s*$/im.exec(location.stdOut);
    if (!root) return { status: "steamNotFound" };
    var session = await Neutralino.os.execCommand("%SystemRoot%\\System32\\reg.exe query HKCU\\Software\\Valve\\Steam\\ActiveProcess /v ActiveUser");
    var user = /^\s*ActiveUser\s+REG_DWORD\s+(0x[0-9a-f]+|\d+)\s*$/im.exec(session.stdOut);
    if (!user || !Number(user[1])) return { status: "steamNoUser" };
    var config = root[1] + "/userdata/" + Number(user[1]) + "/config/localconfig.vdf";
    return apexOptions(await Neutralino.filesystem.readFile(config));
  };

  // Source links open in the user's normal browser instead of a new app window.
  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[target="_blank"]') : null;
    if (a && /^https?:/i.test(a.href)) { e.preventDefault(); Neutralino.os.open(a.href); }
  });
})();
