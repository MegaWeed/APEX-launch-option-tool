/* Apex Launch Options Helper — plain JS, works offline from file:// */
(function () {
  "use strict";

  var DATA = window.APEX_DATA;
  var I18N = window.APEX_I18N;
  var STORE_KEY = "apexLaunchHelper.v1";

  // Category display order: selectable groups first, reference-only groups last.
  var CAT_ORDER = ["popular", "fps", "display", "startup", "cpu", "input", "audio", "config", "integration", "cvar_liveapi", "network",
    "cvar_hud", "cvar_perf", "cvar_input", "cvar_anim", "cvar_audio",
    "legacy", "security", "not_apex", "render_internal", "debug_log", "memory", "platform", "devtools",
    "cvar_net"];
  var TIER_RANK = { basic: 0, advanced: 1, expert: 2, hidden: 3 };

  var byFlag = {};       // lower-case flag or alias -> option
  var catName = {};
  var srcById = {};
  var optIndex = {};     // flag -> order index (for stable output order)

  DATA.categories.forEach(function (c) { catName[c.id] = c; });
  DATA.sources.forEach(function (s) { srcById[s.id] = s; });

  var ordered = DATA.options.slice().sort(function (a, b) {
    var ca = CAT_ORDER.indexOf(a.category), cb = CAT_ORDER.indexOf(b.category);
    if (ca !== cb) return ca - cb;
    return TIER_RANK[a.ui_tier] - TIER_RANK[b.ui_tier];
  });
  ordered.forEach(function (o, i) {
    optIndex[o.flag] = i;
    byFlag[o.flag.toLowerCase()] = o;
    (o.aliases || []).forEach(function (a) {
      if (!byFlag[a.toLowerCase()]) byFlag[a.toLowerCase()] = o;
    });
  });

  // ---------- state ----------
  var state = {
    lang: (navigator.language || "").toLowerCase().indexOf("zh") === 0 ? "zh" : "en",
    selected: {},          // flag -> value string ("" for switches)
    showExpert: false,
    showReference: false,
    onlySelected: false,
    search: ""
  };
  // Storage: the browser version uses localStorage; the desktop (.exe) build
  // sets window.APEX_STORE = {get(key), set(key, json)} backed by a file.
  function loadSaved() {
    try {
      var raw = window.APEX_STORE ? window.APEX_STORE.get(STORE_KEY) : localStorage.getItem(STORE_KEY);
      var saved = JSON.parse(raw || "null");
      if (!saved) return;
      if (saved.lang === "zh" || saved.lang === "en") state.lang = saved.lang;
      if (saved.selected && typeof saved.selected === "object") {
        Object.keys(saved.selected).forEach(function (f) {
          var o = byFlag[f.toLowerCase()];
          if (o && o.flag === f && o.ui_tier !== "hidden") state.selected[f] = String(saved.selected[f]);
        });
      }
      state.showExpert = !!saved.showExpert;
    } catch (e) { /* storage unavailable or corrupt: start fresh */ }
  }

  function save() {
    var json = JSON.stringify({ lang: state.lang, selected: state.selected, showExpert: state.showExpert });
    try {
      if (window.APEX_STORE) window.APEX_STORE.set(STORE_KEY, json);
      else localStorage.setItem(STORE_KEY, json);
    } catch (e) { /* ignore */ }
  }

  // ---------- helpers ----------
  function t(key, vars) {
    var s = I18N[state.lang][key];
    if (typeof s === "string" && vars) {
      Object.keys(vars).forEach(function (k) { s = s.split("{" + k + "}").join(vars[k]); });
    }
    return s;
  }
  function L(o, base) {           // localized field of an option, falls back to zh
    var v = o[base + "_" + state.lang];
    return v == null ? o[base + "_zh"] : v;
  }
  function el(tag, attrs, children) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v == null || v === false) return;
      if (k === "class") n.className = v;
      else if (k === "text") n.textContent = v;
      else if (k.indexOf("on") === 0) n.addEventListener(k.slice(2), v);
      else n.setAttribute(k, v === true ? "" : v);
    });
    (children || []).forEach(function (c) {
      if (c == null) return;
      n.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
    });
    return n;
  }
  function colon() { return state.lang === "zh" ? "：" : ": "; }
  function isNumeric(kind) { return kind === "int" || kind === "number"; }

  // Quoted multi-number values (e.g. reticle color "R G B"): the game accepts them with or
  // without quotes, so strip any quotes (straight or curly) and accept commas as separators.
  function normValue(o, raw) {
    var s = String(raw == null ? "" : raw).trim();
    if (o.value && o.value.quote) s = s.replace(/["'\u201C\u201D\u2018\u2019]/g, "").replace(/[,\uFF0C]/g, " ").replace(/\s+/g, " ").trim();
    return s;
  }

  function validate(o, raw) {
    var v = o.value || { kind: "none" };
    if (v.kind === "none") return { ok: true };
    var s = normValue(o, raw);
    if (s === "") return { ok: false, msg: t(v.kind === "string" ? "needText" : "needValue") };
    if (isNumeric(v.kind)) {
      var special = v.special && Object.prototype.hasOwnProperty.call(v.special, s);
      if (!special) {
        if (!/^-?\d+(\.\d+)?$/.test(s)) return { ok: false, msg: t("notNumber") };
        if (v.kind === "int" && s.indexOf(".") >= 0) return { ok: false, msg: t("notNumber") };
        var n = parseFloat(s);
        if ((v.min != null && n < v.min) || (v.max != null && n > v.max)) {
          return { ok: false, msg: t("outOfRange", { min: v.min, max: v.max }) };
        }
      }
    }
    if (v.pattern && !new RegExp(v.pattern).test(s)) return { ok: false, msg: t("badFormat") };
    if (v.kind === "enum") {
      var okChoice = v.choices.some(function (c) { return String(c.value) === s; });
      if (!okChoice) return { ok: false, msg: t("needValue") };
    }
    return { ok: true, value: s };
  }

  function formatOption(o, value) {
    var v = o.value || { kind: "none" };
    if (v.kind === "none") return o.flag;
    value = normValue(o, value);
    var val = (v.quote || /\s/.test(value)) ? '"' + value.replace(/"/g, "") + '"' : value;
    return (o.syntax || "{flag} {value}").replace("{flag}", o.flag).replace("{value}", val);
  }

  function buildOutput() {
    var flags = Object.keys(state.selected).sort(function (a, b) {
      var pa = a.charAt(0) === "+" ? 1 : 0, pb = b.charAt(0) === "+" ? 1 : 0;
      if (pa !== pb) return pa - pb;              // engine switches first, console commands last
      return optIndex[a] - optIndex[b];
    });
    var parts = [], invalid = [];
    flags.forEach(function (f) {
      var o = byFlag[f.toLowerCase()];
      var r = validate(o, state.selected[f]);
      if (r.ok) parts.push(formatOption(o, r.value));
      else invalid.push(o.flag + colon() + r.msg);
    });
    return { text: parts.join(" "), invalid: invalid, count: flags.length };
  }

  // ---------- rendering ----------
  var $ = function (id) { return document.getElementById(id); };
  var flash = null;

  function badge(cls, text) {
    return text ? el("span", { class: "badge " + cls, text: text }) : null;
  }

  function sourceList(o) {
    var list = el("ol", { class: "sources" });
    o.sources.forEach(function (id) {
      var s = srcById[id];
      if (!s) return;
      var label = s.publisher + (s.date ? " · " + s.date : "");
      list.appendChild(el("li", null, [
        s.url ? el("a", { href: s.url, target: "_blank", rel: "noopener noreferrer", text: s.title }) : el("span", { text: s.title }),
        el("span", { class: "source-meta muted", text: label })
      ]));
    });
    return list;
  }

  function appendNotes(notes, text) {
    // Keep the labeled passages appended by runtime_merge.py together.
    var parts = text.split(/(游戏自带说明（英文原文）：|运行时确认：|Engine help text: |Runtime check: )/);
    var limit = state.lang === "zh" ? 70 : 170;
    var paragraph = "";
    parts[0].split(/(?<=。)|(?<=\. )(?=[A-Z0-9])/).forEach(function (sentence) {
      if (paragraph && paragraph.length + sentence.length > limit) {
        notes.appendChild(el("p", { text: paragraph.trim() }));
        paragraph = "";
      }
      paragraph += sentence;
    });
    if (paragraph.trim()) notes.appendChild(el("p", { text: paragraph.trim() }));
    for (var i = 1; i < parts.length; i += 2) {
      notes.appendChild(el("p", null, [el("strong", { text: parts[i] }), parts[i + 1].trim()]));
    }
  }

  function optionDetails(o) {
    var details = el("section", { class: "option-details", "aria-labelledby": "detailsTitle", tabindex: "0" });
    var notes = el("div", { class: "option-notes" }, [el("h3", { id: "detailsTitle", text: t("details") })]);
    var text = L(o, "notes");
    if (text) appendNotes(notes, text);
    notes.appendChild(el("p", { class: "binary-note muted", text: o.found_in_steam_binary ? "✓ " + t("foundInBinary") : "✗ " + t("notInBinary") }));
    details.appendChild(notes);
    var sources = sourceList(o);
    details.appendChild(el("section", { class: "option-sources" }, [
      el("h3", null, [t("sources"), el("span", { class: "source-count", text: sources.childElementCount })]),
      sources
    ]));
    return details;
  }

  function valueEditor(o, cur) {
    var v = o.value;
    var wrap = el("div", { class: "value" });
    var inputId = "val-" + o.id;
    var label = el("label", { for: inputId, class: "sr-only", text: t("valueFor", { flag: o.flag }) });
    var input, updateReadout;
    var msg = el("span", { id: "valueError", class: "msg", role: "status" });
    function checkValue() {
      var r = validate(o, input.value);
      input.setAttribute("aria-invalid", String(!r.ok));
      msg.textContent = r.ok ? "" : r.msg;
      wrap.querySelectorAll(".preset").forEach(function (button) {
        button.setAttribute("aria-pressed", String(button.value === r.value));
      });
      if (updateReadout) updateReadout();
      return r;
    }
    function fill(value) {
      input.value = value;
      checkValue();
      input.focus();
    }
    if (v.kind === "enum") {
      input = el("select", { id: inputId, onchange: checkValue });
      input.appendChild(el("option", { value: "", text: "—" }));
      v.choices.forEach(function (c) {
        input.appendChild(el("option", { value: String(c.value), text: c.value + " · " + L(c, "label") }));
      });
      input.value = cur;
    } else {
      input = el("input", {
        id: inputId, type: "text", inputmode: isNumeric(v.kind) && !v.special ? "decimal" : null,
        value: cur, autocomplete: "off", spellcheck: "false", oninput: checkValue
      });
    }
    input.setAttribute("aria-describedby", "valueHint valueError");
    input.autofocus = true;
    var hints = [];
    if (v.min != null && v.max != null) hints.push(t("range", { min: v.min, max: v.max }));
    if (v.default != null && v.default !== "") hints.push(t("defaultIs", { v: v.default }));
    if (v.unit) hints.push(v.unit);
    wrap.appendChild(el("div", { class: "value-row" }, [label, input,
      el("span", { id: "valueHint", class: "muted small", text: hints.join(" · ") })]));
    wrap.appendChild(msg);

    if (v.kind !== "enum") {
      var presets = new Map();
      (v.presets || []).forEach(function (p) {
        var label = L(p, "label");
        presets.set(String(p.value), label.indexOf(String(p.value)) === 0 ? label : label + " · " + p.value);
      });
      (v.examples || []).concat([v.default, v.suggest], Object.keys(v.special || {})).forEach(function (value) {
        if (value == null || value === "" || presets.has(String(value)) || !validate(o, value).ok) return;
        presets.set(String(value), String(value));
      });
      if (presets.size) {
        var chips = el("div", { class: "chips" }, [el("span", { class: "muted small", text: t("presets") })]);
        presets.forEach(function (text, value) {
          chips.appendChild(el("button", { type: "button", class: "chip preset", text: text, value: value,
            "aria-pressed": "false", onclick: function () { fill(value); } }));
        });
        wrap.appendChild(chips);
      }
    }
    if (v.fov_formula) {
      var ff = v.fov_formula;
      var readout = el("span", { class: "muted small fov-readout" });
      updateReadout = function () {
        var m = parseFloat(input.value);
        readout.textContent = isFinite(m) ? t("fovNow", { v: ((ff.c * m - ff.b) / ff.a).toFixed(1) }) : "";
      };
      var fovIn = el("input", { type: "text", inputmode: "decimal", class: "fov-in", placeholder: "120",
        autocomplete: "off", "aria-label": t("fovCalc") });
      function apply() {
        var f = parseFloat(fovIn.value);
        if (isFinite(f)) fill(String(Math.round((ff.a * f + ff.b) / ff.c * 100000) / 100000));
      }
      fovIn.addEventListener("keydown", function (e) {
        if (e.key === "Enter") { e.preventDefault(); apply(); }
      });
      wrap.appendChild(el("div", { class: "chips fov-calc" }, [
        el("span", { class: "muted small", text: t("fovCalc") + colon() }), fovIn, el("span", { class: "muted small", text: "FOV" }),
        el("button", { type: "button", class: "chip", text: t("fovApply"), onclick: apply }), readout]));
      updateReadout();
    }
    var special = v["special_" + state.lang] || v.special;
    if (special) {
      var sp = el("ul", { class: "special small" });
      Object.keys(special).forEach(function (k) { sp.appendChild(el("li", null, [el("code", { text: k }), " — " + special[k]])); });
      wrap.appendChild(sp);
    }
    if (cur !== "") checkValue();
    return { element: wrap, input: input, check: checkValue };
  }

  function openOption(o, edit) {
    var dialog = $("optionDialog"), form = $("optionForm");
    var selected = state.selected.hasOwnProperty(o.flag);
    var name = L(o, "name");
    dialog.classList.toggle("editing", edit);
    form.textContent = "";
    var settings = el("div", { class: "option-settings" });
    settings.appendChild(el("h2", { id: "dialogTitle" }, [
      el("code", { text: o.flag }), name !== o.flag ? el("span", { text: name }) : null
    ]));
    settings.appendChild(el("div", { class: "badges" }, [
      badge("st-" + o.status, I18N[state.lang].status[o.status]),
      o.ui_tier === "expert" ? badge("tier-expert", I18N[state.lang].tier.expert) : null,
      badge("risk-" + o.risk.level, I18N[state.lang].risk[o.risk.level])
    ]));
    settings.appendChild(el("p", { class: "description", text: L(o, "description") }));
    if (o.ui_tier === "expert") settings.appendChild(el("p", { class: "warn small", text: t("expertWarn") }));
    var risk = L(o.risk, "note");
    if (risk) settings.appendChild(el("p", { class: "warn small", text: risk }));

    var editor;
    if (edit) {
      var v = o.value;
      var initial = selected ? state.selected[o.flag] : (v.suggest != null ? v.suggest : v.default);
      editor = valueEditor(o, initial == null ? "" : String(initial));
      settings.appendChild(editor.element);
    }
    form.appendChild(settings);
    form.appendChild(optionDetails(o));

    var actions = el("div", { class: "btn-row dialog-actions" });
    if (edit && selected) {
      actions.appendChild(el("button", { type: "button", class: "remove", text: t("removeOption"),
        onclick: function () { dialog.close(); toggle(o, false); } }));
    }
    actions.appendChild(el("button", { type: "button", text: t(edit ? "cancel" : "close"),
      onclick: function () { dialog.close(); } }));
    if (edit) actions.appendChild(el("button", { type: "submit", class: "primary", text: t(selected ? "saveOption" : "addOption") }));
    form.appendChild(actions);
    form.onsubmit = function (e) {
      e.preventDefault();
      if (!editor) return;
      var result = editor.check();
      if (!result.ok) { editor.input.focus(); return; }
      dialog.close();
      toggle(o, true, result.value);
    };
    dialog.showModal();
    dialog.scrollTop = 0;
    if (editor && editor.input.tagName === "INPUT") editor.input.select();
  }

  function optionCard(o, readonly) {
    var selected = state.selected.hasOwnProperty(o.flag);
    var needsValue = o.value && o.value.kind !== "none";
    var description = L(o, "description");
    var brief = description.match(/^.*?(?:。|\.(?=\s+[A-Z])|$)/)[0];
    var card = el("article", {
      class: "opt" + (selected ? " selected" : "") + (readonly ? " readonly" : ""),
      id: "opt-" + o.id
    });
    var main = el("button", {
      type: "button", class: "opt-main", id: "chk-" + o.id,
      "aria-pressed": readonly ? null : String(selected),
      "aria-haspopup": readonly || needsValue ? "dialog" : null,
      title: description,
      onclick: function () {
        if (readonly || needsValue) openOption(o, !readonly);
        else toggle(o, !state.selected.hasOwnProperty(o.flag));
      }
    }, [
      el("code", { class: "flag", text: o.flag }),
      el("span", { class: "desc", text: brief })
    ]);
    card.appendChild(main);
    if (!readonly && !needsValue) {
      card.appendChild(el("button", {
        type: "button", class: "info-btn", text: "i", title: t("details"),
        "aria-label": o.flag + " · " + t("details"), "aria-haspopup": "dialog",
        onclick: function () { openOption(o, false); }
      }));
    }
    return card;
  }

  function matches(o, q) {
    if (!q) return true;
    var hay = [o.flag, o.name_zh, o.name_en, o.description_zh, o.description_en].concat(o.aliases || [])
      .join(" ").toLowerCase();
    return q.split(/\s+/).every(function (w) { return hay.indexOf(w) >= 0; });
  }

  function renderList() {
    var list = $("list");
    list.textContent = "";
    var q = state.search.trim().toLowerCase();
    var groups = {};
    ordered.forEach(function (o) {
      var selectable = o.ui_tier === "basic" || o.ui_tier === "advanced" || (o.ui_tier === "expert" && state.showExpert);
      var reference = o.ui_tier === "hidden" && state.showReference;
      if (!selectable && !reference) return;
      if (state.onlySelected && !state.selected.hasOwnProperty(o.flag)) return;
      if (!matches(o, q)) return;
      var key = reference ? "ref:" + o.category : (o.popular_rank ? "popular" : o.category);
      (groups[key] = groups[key] || []).push(o);
    });
    if (groups.popular) groups.popular.sort(function (a, b) { return a.popular_rank - b.popular_rank; });
    var keys = Object.keys(groups).sort(function (a, b) {
      var ra = a.indexOf("ref:") === 0 ? 1 : 0, rb = b.indexOf("ref:") === 0 ? 1 : 0;
      if (ra !== rb) return ra - rb;
      return CAT_ORDER.indexOf(a.replace("ref:", "")) - CAT_ORDER.indexOf(b.replace("ref:", ""));
    });
    if (!keys.length) { list.appendChild(el("p", { class: "empty", text: t("noMatch") })); return; }
    var bannerShown = false;
    keys.forEach(function (k) {
      var ref = k.indexOf("ref:") === 0;
      if (ref && !bannerShown) { list.appendChild(el("p", { class: "ref-banner", text: t("referenceBanner") })); bannerShown = true; }
      var c = catName[k.replace("ref:", "")];
      var sec = el("section", { class: "cat" + (ref ? " ref" : "") }, [
        el("h2", null, [L(c, "name"), el("span", { class: "cat-count", text: groups[k].length })]),
        el("div", { class: "cards" }, groups[k].map(function (o) { return optionCard(o, ref); }))
      ]);
      list.appendChild(sec);
    });
  }

  function renderOutput() {
    var out = buildOutput();
    var box = $("output");
    box.value = out.text;
    box.placeholder = t("outputEmpty");
    $("count").textContent = t("selectedCount", { n: out.count });
    $("copyBtn").disabled = !out.text;
    var notice = $("optionNotice");
    notice.textContent = flash || "";
    var selected = Object.keys(state.selected).map(function (f) { return byFlag[f.toLowerCase()]; });
    if (selected.some(function (o) { return o.ui_tier === "expert"; })) {
      notice.appendChild(el("p", { class: "warn", text: t("expertWarn") }));
    }
    selected.forEach(function (o) {
      if (o.risk.level !== "low" && L(o.risk, "note")) {
        notice.appendChild(el("p", { class: "warn", text: o.flag + colon() + L(o.risk, "note") }));
      }
    });
    var inv = $("invalid");
    inv.textContent = "";
    if (out.invalid.length) {
      inv.appendChild(el("p", { text: t("invalidSkipped") }));
      var ul = el("ul");
      out.invalid.forEach(function (s) { ul.appendChild(el("li", { text: s })); });
      inv.appendChild(ul);
    }
  }

  function renderStatic() {
    document.documentElement.lang = state.lang === "zh" ? "zh-CN" : "en";
    document.title = t("appTitle");
    $("appTitle").textContent = t("appTitle");
    $("appSub").textContent = t("appSub");
    $("langBtn").textContent = t("langBtn");
    $("langBtn").title = t("langBtnTitle");
    $("search").placeholder = t("search");
    $("search").setAttribute("aria-label", t("search"));
    $("lblExpert").textContent = t("showExpert");
    $("lblReference").textContent = t("showReference");
    $("lblOnlySelected").textContent = t("onlySelected");
    $("outputTitle").textContent = t("outputTitle");
    $("copyBtn").textContent = t("copy");
    $("clearBtn").textContent = t("clear");
    $("howTitle").textContent = t("howTitle");
    var ol = $("howSteps"); ol.textContent = "";
    I18N[state.lang].howSteps.forEach(function (s) { ol.appendChild(el("li", { text: s })); });
    $("safety").textContent = t("safety");
    $("importTitle").textContent = t("importTitle");
    $("importHint").textContent = t("importHint");
    $("importText").placeholder = t("importPlaceholder");
    renderSteamRead();
    var scan = DATA.binary_scan || {};
    var build = (scan.build || "").replace(/^[^：:]*[：:]/, "").split("（")[0].trim();
    $("footerData").textContent = t("footerData", {
      build: build, date: DATA.compiled_at, n: DATA.options.length, s: DATA.sources.length
    });
    $("footerNote").textContent = t("footerNote");
    $("chkExpert").checked = state.showExpert;
    $("chkReference").checked = state.showReference;
    $("chkOnlySelected").checked = state.onlySelected;
  }

  function renderAll() { renderStatic(); renderList(); renderOutput(); renderImportReport(); }

  // ---------- actions ----------
  function toggle(o, on, value) {
    flash = null;
    if (on) {
      if (o.exclusive_group) {
        DATA.options.forEach(function (x) {
          if (x !== o && x.exclusive_group === o.exclusive_group && state.selected.hasOwnProperty(x.flag)) {
            delete state.selected[x.flag];
            flash = t("exclusiveSwapped", { old: x.flag, "new": o.flag });
          }
        });
      }
      state.selected[o.flag] = value == null ? "" : value;
    } else {
      delete state.selected[o.flag];
    }
    save();
    renderList();
    renderOutput();
    var card = $("chk-" + o.id);
    (card || $("chkOnlySelected")).focus({ preventScroll: true });
  }

  function copyOutput() {
    var text = $("output").value;
    if (!text) return;
    var btn = $("copyBtn");
    function done(ok) {
      btn.textContent = ok ? t("copied") : t("copy");
      $("copyMsg").textContent = ok ? "" : t("copyFail");
      if (ok) setTimeout(function () { btn.textContent = t("copy"); }, 1600);
    }
    function fallback() {
      var ta = $("output");
      ta.removeAttribute("readonly"); ta.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      ta.setAttribute("readonly", "");
      done(ok);
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, fallback);
    } else fallback();
  }

  // ---------- import ----------
  var steamStatus = "";
  var steamRequest = 0;
  function renderSteamRead() {
    if (!window.APEX_READ_STEAM) return;
    var btn = $("steamRead");
    btn.hidden = false;
    btn.disabled = steamStatus === "steamReading";
    btn.textContent = t(btn.disabled ? "steamReading" : "steamRead");
    $("steamStatus").textContent = steamStatus && !btn.disabled ? t(steamStatus) : "";
    $("steamStatus").classList.toggle("warn", !!steamStatus && steamStatus !== "steamLoaded");
  }

  async function readSteam() {
    var request = ++steamRequest;
    steamStatus = "steamReading";
    renderSteamRead();
    var result;
    try {
      result = await window.APEX_READ_STEAM();
    } catch (e) {
      result = { status: "steamFailed" };
    }
    // Ignore a late response after a manual edit or Clear.
    if (request !== steamRequest) return;
    steamStatus = result.status;
    renderSteamRead();
    if (result.status === "steamLoaded") {
      $("importText").value = result.text;
      doImport(result.text);
    }
  }

  function resetSteamRead() {
    steamRequest++;
    steamStatus = "";
    renderSteamRead();
  }

  var importReport = null;   // [{kind, flag, value, note}]

  function tokenize(s) {
    var out = [], re = /["\u201C\u201D]([^"\u201C\u201D]*)["\u201C\u201D]|(\S+)/g, m;
    while ((m = re.exec(s))) out.push(m[1] != null ? m[1] : m[2]);
    return out;
  }
  function isFlag(tok) { return /^[-+][A-Za-z_]/.test(tok); }

  function doImport(text) {
    if (!text.trim()) {
      importReport = null;
      renderImportReport();
      return;
    }
    var toks = tokenize(text);
    var report = [];
    for (var i = 0; i < toks.length; i++) {
      var tok = toks[i];
      if (!isFlag(tok)) continue;
      var name = tok, inlineVal = null;
      var eq = tok.indexOf("=");
      if (eq > 0) { name = tok.slice(0, eq); inlineVal = tok.slice(eq + 1); }
      var o = byFlag[name.toLowerCase()];
      if (!o && name.charAt(0) === "+") {
        // "+cvar1" style typos: try stripping a trailing digit glued to the name (e.g. +twitch_prime_linked1)
        o = byFlag[name.replace(/\d+$/, "").toLowerCase()];
      }
      var takesValue = o && o.value && o.value.kind !== "none";
      var val = inlineVal;
      if (val == null && (takesValue || !o) && i + 1 < toks.length && !isFlag(toks[i + 1])) {
        val = toks[i + 1]; i++;
        // Multi-word values pasted without quotes, e.g. +reticle_color 255 0 0
        if (o && o.value.quote && o.value.pattern) {
          var re = new RegExp(o.value.pattern), j = i, joined = val;
          while (!re.test(normValue(o, joined)) && j + 1 < toks.length && !isFlag(toks[j + 1])) { j++; joined += " " + toks[j]; }
          if (re.test(normValue(o, joined))) { val = normValue(o, joined); i = j; }
        }
      }
      if (!o) { report.push({ kind: "unknown", flag: name, value: val }); continue; }
      var note = (o.risk["note_" + state.lang] || o.risk.note_zh) || L(o, "notes") || L(o, "description");
      if (o.category === "security" || o.risk.level === "high") { report.push({ kind: "danger", flag: o.flag, value: val, o: o }); continue; }
      if (o.category === "not_apex") { report.push({ kind: "notapex", flag: o.flag, value: val, o: o }); continue; }
      if (o.status === "no_effect" || o.status === "removed") { report.push({ kind: "dead", flag: o.flag, value: val, o: o }); continue; }
      if (o.ui_tier === "hidden") { report.push({ kind: "hidden", flag: o.flag, value: val, o: o }); continue; }
      if (o.exclusive_group) {
        DATA.options.forEach(function (x) {
          if (x !== o && x.exclusive_group === o.exclusive_group) delete state.selected[x.flag];
        });
      }
      state.selected[o.flag] = takesValue ? (val == null ? "" : String(val)) : "";
      if (o.ui_tier === "expert") state.showExpert = true;
      var r = validate(o, state.selected[o.flag]);
      report.push({ kind: r.ok ? "ok" : "badvalue", flag: o.flag, value: takesValue ? val : null, o: o });
    }
    // Sort only the report. Mutually exclusive options must be applied in input order.
    function priority(r) { return r.kind === "dead" ? 0 : r.kind === "ok" ? 2 : 1; }
    importReport = report.sort(function (a, b) { return priority(a) - priority(b); });
    flash = null;
    save();
    $("chkExpert").checked = state.showExpert;
    renderOutput();
    renderImportReport();

    // A click on an option blurs the textarea before the card gets its click.
    // Keep the target in place until release. toggle() may already redraw the list.
    var list = $("list"), first = list.firstChild;
    function refreshList() {
      if (list.firstChild !== first) return;
      if (list.matches(":active")) requestAnimationFrame(refreshList);
      else renderList();
    }
    refreshList();
  }

  function renderImportReport() {
    var box = $("importReport");
    box.textContent = "";
    if (!importReport) return;
    box.appendChild(el("h3", { text: t("importReport") }));
    if (!importReport.length) { box.appendChild(el("p", { class: "muted", text: t("imp_nothing") })); return; }
    var ul = el("ul", { class: "report" });
    importReport.forEach(function (r) {
      var label = t("imp_" + r.kind);
      var why = null;
      if (r.o && r.kind !== "ok") why = (r.o.risk["note_" + state.lang] || r.o.risk.note_zh) || L(r.o, "notes");
      if (r.o && r.kind === "badvalue") why = validate(r.o, state.selected[r.o.flag]).msg;
      ul.appendChild(el("li", { class: "rep-" + r.kind }, [
        el("code", { text: r.flag + (r.value != null && r.value !== "" ? " " + r.value : "") }),
        el("span", { class: "rep-label", text: " — " + label }),
        why ? el("div", { class: "muted small", text: why }) : null
      ]));
    });
    box.appendChild(ul);
  }

  // ---------- wire up ----------
  document.addEventListener("DOMContentLoaded", function () {
    var dialog = $("optionDialog");
    var startedOutside = false;
    function onBackdrop(e) {
      if (e.target !== dialog) return false;
      var rect = dialog.getBoundingClientRect();
      return e.clientX < rect.left || e.clientX >= rect.right || e.clientY < rect.top || e.clientY >= rect.bottom;
    }
    // A drag from the editor or a scrollbar can end on the backdrop.
    dialog.addEventListener("pointerdown", function (e) { startedOutside = onBackdrop(e); });
    dialog.addEventListener("click", function (e) {
      if (startedOutside && onBackdrop(e)) dialog.close();
      startedOutside = false;
    });

    $("langBtn").addEventListener("click", function () {
      state.lang = state.lang === "zh" ? "en" : "zh"; flash = null; save(); renderAll();
    });
    $("search").addEventListener("input", function (e) { state.search = e.target.value; renderList(); });
    $("chkExpert").addEventListener("change", function (e) { state.showExpert = e.target.checked; save(); renderList(); });
    $("chkReference").addEventListener("change", function (e) { state.showReference = e.target.checked; renderList(); });
    $("chkOnlySelected").addEventListener("change", function (e) { state.onlySelected = e.target.checked; renderList(); });
    $("copyBtn").addEventListener("click", copyOutput);
    $("clearBtn").addEventListener("click", function () {
      resetSteamRead();
      // Empty the box too: pasting the same text again must count as a change and re-import.
      $("importText").value = "";
      state.selected = {}; flash = null; importReport = null; save(); renderAll();
    });
    if (window.APEX_READ_STEAM) {
      $("steamRead").addEventListener("click", readSteam);
      $("importText").addEventListener("input", resetSteamRead);
    }
    // Textareas fire change on focus loss only when the user edited the text.
    $("importText").addEventListener("change", function (e) { doImport(e.target.value); });
    // The desktop build may need to load its saved file first (window.APEX_BOOT is a promise).
    Promise.resolve(window.APEX_BOOT).catch(function () { /* start fresh */ }).then(function () {
      loadSaved();
      // An expert option that is already selected must stay visible.
      if (Object.keys(state.selected).some(function (f) { return byFlag[f.toLowerCase()].ui_tier === "expert"; })) state.showExpert = true;
      renderAll();
    });
  });

  // exposed for automated checks
  window.__apexHelper = { state: state, buildOutput: buildOutput, tokenize: tokenize };
})();
