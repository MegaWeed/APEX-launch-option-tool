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
  // Source links open in the user's normal browser instead of a new app window.
  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[target="_blank"]') : null;
    if (a && /^https?:/i.test(a.href)) { e.preventDefault(); Neutralino.os.open(a.href); }
  });
})();
