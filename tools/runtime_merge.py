# -*- coding: utf-8 -*-
"""Merges the R5R S30 runtime cvar dump into apex_launch_options.json.

Runs after i18n_en.py:
  python3 -I runtime_merge.py <in.json> runtime_s30_cvars.json <steam_strings.txt> <out.json>

- Every "+" option gets a "runtime" block (flags, default, min, max) when the name exists at runtime.
- Options whose runtime flags include DEVELOPMENTONLY / CHEAT / HIDDEN are marked as locked in retail.
- Engine help text (English) is added to the notes when the game has one.
- A curated set of client settings that are settable at runtime (no DEVELOPMENTONLY / CHEAT / HIDDEN /
  REPLICATED / PROTECTED, not SDK-only) and also present in the Steam binary are added as expert options.
"""
import json, re, sys

src, rt_path, steam_path, dst = sys.argv[1:5]
d = json.load(open(src, encoding="utf-8"))
rt = json.load(open(rt_path, encoding="utf-8"))
STEAM = set(l.rstrip("\n") for l in open(steam_path, errors="replace"))
CV = {x["name"].lower(): x for x in rt["cvars"]}
CM = {x["name"].lower(): x for x in rt["commands"]}
LOCK = {"DEVELOPMENTONLY", "CHEAT", "HIDDEN"}

d["sources"].append({"id": "r5r_s30_runtime", "type": "binary_analysis",
    "publisher": "本项目（在 R5R S30 社区客户端运行时只读导出，离线运行，未碰 Steam 版）",
    "title": "R5R S30 运行时控制台变量表（3921 个变量、579 个命令，含标记、默认值、范围）",
    "url": None, "date": "2026-12-02"})

def flags_of(x):
    return set(f for f in x["flag_names"].split("|") if f)

def add_note(o, zh, en):
    o["notes_zh"] = ((o.get("notes_zh") or "") + " " + zh).strip()
    o["notes_en"] = ((o.get("notes_en") or "") + " " + en).strip()

def num(s):
    try:
        f = float(s)
        return int(f) if f == int(f) else f
    except (TypeError, ValueError):
        return None

KEEP_VISIBLE_LOCKED = {"+cl_showfps"}
locked_n = 0
for o in d["options"]:
    if not o["flag"].startswith("+"):
        continue
    x = CV.get(o["flag"][1:].lower()) or CM.get(o["flag"][1:].lower())
    if not x:
        o["runtime"] = None
        continue
    o["runtime"] = {k: x.get(k) for k in ("default", "min", "max", "flags", "flag_names")}
    if "r5r_s30_runtime" not in o["sources"]:
        o["sources"].append("r5r_s30_runtime")
    fl = flags_of(x) & LOCK
    if fl:
        locked_n += 1
        names = " / ".join(sorted(fl))
        add_note(o, "运行时标记为 %s：正式版一般不允许修改这个变量，写进启动项大概率不生效。" % names,
                 "Runtime flags include %s: retail normally won't let you change it, so as a launch option it most likely does nothing." % names)
        if o["flag"] in KEEP_VISIBLE_LOCKED:
            o["status"] = "disputed"
        elif o["ui_tier"] in ("basic", "advanced", "expert"):
            o["ui_tier"] = "hidden"
    if x.get("help") and x["help"] not in ("bool",):
        add_note(o, "游戏自带说明（英文原文）：%s" % x["help"], "Engine help text: %s" % x["help"])
    v = o.get("value") or {}
    if v.get("kind") in ("int", "number"):
        lo, hi = num(x.get("min")), num(x.get("max"))
        if lo is not None and hi is not None and v.get("min") is None:
            v["min"], v["max"] = lo, hi

# Specific findings
def opt(flag):
    return next(o for o in d["options"] if o["flag"] == flag)

o = opt("+fps_max")
add_note(o, "运行时确认：默认值是 -1，游戏自带说明写着 -1 = 跟随桌面刷新率，0 = 不限帧。所以“0 = 不限帧”现在有游戏内说明作依据。",
         "Runtime check: default is -1, and the engine help says -1 = use desktop refresh rate, 0 = unlocked. So '0 = unlimited' is now backed by the game's own help text.")
o["value"].setdefault("special", {})["-1"] = "跟随桌面刷新率（游戏默认值）"
o["value"].setdefault("special_en", {})["-1"] = "Use desktop refresh rate (game default)"
o["value"]["min"] = -1
o["value"]["special"]["0"] = "不限帧（游戏自带说明）"
o["value"]["special_en"]["0"] = "Unlimited (per the engine's help text)"

o = opt("+cl_fovScale")
o["value"]["min"], o["value"]["max"] = 1.0, 1.7
o["status"] = "community_working"
add_note(o, "运行时确认：引擎把这个变量限制在 1.0 到 1.7 之间，所以 1.7（约 121）就是能设的最大值，填更大也会被压回 1.7。",
         "Runtime check: the engine clamps it to 1.0–1.7, so 1.7 (about 121) is the maximum; larger values are clamped to 1.7.")
o["value"]["presets"] = [p for p in o["value"]["presets"] if p["value"] <= 1.7]

o = opt("+cl_showfps")
add_note(o, "可以试试下面的 +showfps_enabled 1，它在运行时没有被锁定（RELEASE）。",
         "Try +showfps_enabled 1 below instead; it isn't locked at runtime (RELEASE).")

# ── Curated runtime-settable client settings ──
CAT = [(r"^(gamepad|joy)_", "cvar_input"), (r"^(m_|mouse)", "cvar_input"), (r"^(hud_|hudchat|cc_|closecaption|player_|damage_|weapon_setting|toggle_on|sprint_view|mantle|laserSight|fov_)", "cvar_hud"),
       (r"^(sound_|miles_|dialogue_|voice|VoiceChat|speechtotext)", "cvar_audio"), (r"^(showfps)", "fps"), (r".", "cvar_perf")]
CAT_ZH = {"cvar_input": "输入", "cvar_hud": "界面 / 玩法", "cvar_audio": "声音 / 语音", "fps": "帧数显示", "cvar_perf": "画面 / 性能"}
CAT_EN = {"cvar_input": "input", "cvar_hud": "HUD / gameplay", "cvar_audio": "audio / voice", "fps": "FPS display", "cvar_perf": "graphics / performance"}
PICK = """cc_linger_time cc_predisplay_time cc_text_size closecaption chroma_enable CrossPlay_user_optin damage_indicator_style_pilot
dialogue_cat_host_flavor dialogue_cat_host_important dialogue_cat_legend_flavor dialogue_cat_legend_important dialogue_cat_ping_flavor
dialogue_cat_ping_important dialogue_cat_weapon_flavor fov_disableAbilityScaling gamma_adjusted gfx_amdUseLowLatency
hud_setting_accolades_hudState hud_setting_accolades_tier_filter hud_setting_anonymousMode hud_setting_chainHeal hud_setting_damageTextStyle
hud_setting_energyAmmoDisplay hud_setting_pingDoubleTapEnemy hud_setting_showButtonHints hud_setting_showCallsigns hud_setting_showMedals
hud_setting_showObituary hud_setting_showOffscreenPortrait hud_setting_showTeamNamesOnMap hud_setting_showWeaponFlyouts
hudchat_play_text_to_speech hudchat_visibility joy_inverty joy_movement_stick joy_rumble laserSightColor laserSightColorCustomized
m_clamp_to_window m_invert_pitch mantle_boost_input_setting mantle_boost_ui_setting mat_forceaniso mat_letterbox_aspect_min
mat_minimize_on_alt_tab mat_no_stretching mat_wide_pillarbox miles_channels miles_output_device mod_irradiance_volume_quality
not_focus_sleep player_setting_autosprint player_setting_gamestateawareness_callouts player_setting_holdtosprint player_setting_lowammo_setting
player_setting_stickysprintforward player_setting_tutorialization player_use_prompt_enabled r_decals r_createmodeldecals r_particle_low_res_predraw
shadow_lobby_depth_dimen_min shadow_max_dynamic_lobby showfps_enabled showfps_max_ms sound_musicReduced sound_num_speakers sound_volume_music_lobby
sound_volume_voice speechtotext_enabled sprint_view_shake_style ssao_downsample_scale ssao_quality stream_memory_min stream_texture_bandwidth
toggle_on_jump_to_deactivate viewportscale voice_enabled voice_modenable voice_quiet_threshold voice_scale voice_vox VoiceChatMode
weapon_setting_autocycle_on_empty cl_particle_fallback_base cl_particle_fallback_multiplier""".split()
PICK += [x["name"] for x in rt["cvars"] if re.match(r"^gamepad_", x["name"])]
have = {o["flag"][1:].lower() for o in d["options"]}
BAD = LOCK | {"REPLICATED", "PROTECTED", "SERVER_CAN_EXECUTE", "GAMEDLL", "CLIENTDLL"}
added = 0
for name in PICK:
    x = CV.get(name.lower())
    if not x or name.lower() in have or flags_of(x) & BAD or x["name"] not in STEAM:
        continue
    cat = next(c for pat, c in CAT if re.match(pat, x["name"], re.I))
    dv = x["default"]
    isnum = num(dv) is not None
    value = {"kind": "number" if isnum else "string", "examples": []}
    if dv != "":
        value["default"] = num(dv) if isnum else dv
    lo, hi = num(x["min"]), num(x["max"])
    if isnum and lo is not None and hi is not None:
        value["min"], value["max"] = lo, hi
    help_ = x["help"] if x["help"] not in ("", "bool") else ""
    o = {
        "id": "rt_" + re.sub(r"[^a-z0-9]+", "_", x["name"].lower()),
        "flag": "+" + x["name"], "prefix": "+", "aliases": [],
        "name_zh": x["name"], "name_en": x["name"],
        "description_zh": "运行时可修改的%s变量（游戏没有中文说明）。%s" % (CAT_ZH[cat], ("游戏自带说明（英文原文）：" + help_) if help_ else "游戏没有附带说明，用途只能按名称推断。"),
        "description_en": "Runtime-settable %s variable. %s" % (CAT_EN[cat], ("Engine help: " + help_) if help_ else "No help text in the game; purpose inferred from the name."),
        "category": cat, "value": value, "syntax": "{flag} {value}",
        "status": "untested", "confidence": "low", "ui_tier": "expert", "risk": {"level": "low"}, "exclusive_group": None,
        "notes_zh": "S30 社区客户端运行时导出：默认值 %s，标记 %s（没有被锁定）。Steam 正式版程序里也有这个名字。效果没有实测，游戏设置可能会把值改回去。" % (dv if dv != "" else "（空）", x["flag_names"] or "无"),
        "notes_en": "From the S30 runtime dump: default %s, flags %s (not locked). The name also exists in the Steam binary. Effect not tested; game settings may change it back." % (dv if dv != "" else "(empty)", x["flag_names"] or "none"),
        "sources": ["r5r_s30_runtime", "steam_binary_scan"],
        "found_in_s30_binary": True, "found_in_steam_binary": True,
        "runtime": {k: x.get(k) for k in ("default", "min", "max", "flags", "flag_names")},
    }
    d["options"].append(o)
    have.add(name.lower())
    added += 1

# ── Letterbox / stretched-resolution variables (EA forum research, 2026-12-05) ──
d["sources"] += [
    {"id": "ea_forum_43_bars", "type": "community", "publisher": "EA 论坛（玩家帖）", "title": "Apex 4:3 without black bars",
     "url": "https://forums.ea.com/discussions/apex-legends-technical-issues-en/apex-43-without-black-bars/5399161", "date": "约 2019；官方回复约 2022"},
    {"id": "ea_forum_43_broken", "type": "community", "publisher": "EA 论坛（玩家帖）", "title": "I can't play 4:3 resolution on full screen",
     "url": "https://forums.ea.com/discussions/apex-legends-technical-issues-en/i-cant-play-43-resolution-on-full-screen/5352105", "date": "约 2021"},
    {"id": "ea_forum_center_aspect", "type": "community", "publisher": "EA 论坛（玩家帖，引用 2025-03 补丁说明）", "title": "Center Aspect Ratio not working as expected",
     "url": "https://forums.ea.com/discussions/apex-legends-technical-issues-en/center-aspect-ratio-not-working-as-expected/13267510", "date": "2025"},
]
LB_ZH = ("背景：屏幕（或窗口）的宽高比低于某个门槛时，游戏会在上下加黑边（letterbox）或左右加黑边（pillarbox），而不是把画面拉伸。"
         "拉伸屏玩家（比如 16:9 显示器玩 1440x1080 的 4:3）想去掉黑边，老攻略写的是 +mat_letterbox_aspect_goal 0 +mat_letterbox_aspect_threshold 0。"
         "EA 论坛约 2021 年起就有玩家说这两项失效，EA 员工也回复过“4:3 拉伸已经被修掉了”；现在的程序里已经没有 mat_letterbox_aspect_threshold 这个名字。"
         "现在想要拉伸，常见做法是在显卡控制面板里把缩放模式设为“全屏”并勾选“覆盖游戏的缩放模式”。")
LB_EN = ("Background: when the screen or window aspect ratio is below a threshold, the game adds black bars (letterbox / pillarbox) instead of stretching. "
         "Old stretched-res guides (e.g. 4:3 1440x1080 on a 16:9 monitor) used +mat_letterbox_aspect_goal 0 +mat_letterbox_aspect_threshold 0 to remove the bars. "
         "EA forum players have reported them broken since about 2021, an EA staff reply said 4:3 stretch was patched out, and mat_letterbox_aspect_threshold no longer exists in the binary. "
         "Today the usual way to stretch is GPU scaling set to Full-screen with 'override the scaling mode set by games'.")
o = opt("+mat_letterbox_aspect_goal")
o["sources"] += ["ea_forum_43_bars", "ea_forum_43_broken"]
o.update(ui_tier="advanced", status="disputed", category="display",
         name_zh="4:3 去黑边：黑边目标宽高比（mat_letterbox_aspect_goal）", name_en="4:3 no black bars: letterbox aspect goal (mat_letterbox_aspect_goal)")
o["value"]["presets"] = [{"value": 0, "label_zh": "0（老攻略的去黑边写法）", "label_en": "0 (old no-bars trick)"}]
o["description_zh"] = "加黑边的宽高比门槛：窗口宽高比低于这个值就加黑边（游戏自带说明），默认 1.6。"
o["description_en"] = "Letterbox threshold: bars are added when the window aspect ratio is below this value (engine help); default 1.6."
add_note(o, LB_ZH + "这个变量在运行时被锁定（DEVELOPMENTONLY），所以老攻略的 +mat_letterbox_aspect_goal 0 现在基本没用。",
         LB_EN + " This variable is locked at runtime (DEVELOPMENTONLY), so the old +mat_letterbox_aspect_goal 0 most likely does nothing now.")
o = opt("+mat_letterbox_aspect_min")
o["sources"] += ["ea_forum_43_bars", "ea_forum_43_broken"]
o.update(ui_tier="advanced", category="display")
o["name_zh"] = "4:3 去黑边：黑边门槛宽高比（mat_letterbox_aspect_min）"
o["name_en"] = "4:3 no black bars: letterbox aspect threshold (mat_letterbox_aspect_min)"
o["description_zh"] = "推测：画面宽高比低于这个值时加黑边，默认 1.59（约 16:10），可设范围 1–2。拉伸屏玩家可以试 1（4:3 = 1.33 就高于门槛，可能不再加黑边）。"
o["description_en"] = "Inferred: black bars are added when the aspect ratio is below this value. Default 1.59 (about 16:10), range 1–2. Stretched-res players can try 1 (4:3 = 1.33 is then above it, so bars may go away)."
o["value"]["presets"] = [{"value": 1, "label_zh": "1（尝试去掉 4:3 黑边）", "label_en": "1 (try removing 4:3 bars)"},
                         {"value": 1.59, "label_zh": "1.59（游戏默认）", "label_en": "1.59 (game default)"}]
add_note(o, LB_ZH + "它和被锁定的 mat_letterbox_aspect_goal 是一组，而且没有被锁定（CLIENTCMD_CAN_EXECUTE），看起来是旧 threshold 的接班人。"
            "效果是按名称、默认值和范围推断的，没有找到实测；最小只能设到 1，设 0 会被压回 1。",
         LB_EN + " It pairs with the locked mat_letterbox_aspect_goal and is not locked (CLIENTCMD_CAN_EXECUTE), so it looks like the successor of the old threshold. "
                 "The effect is inferred from the name, default and range; no test found. The minimum is 1, so 0 gets clamped to 1.")
o = opt("+mat_no_stretching")
o["sources"].append("ea_forum_center_aspect")
o["name_zh"], o["name_en"] = "禁止拉伸画面（mat_no_stretching）", "Never stretch (mat_no_stretching)"
o["description_zh"] = "设为 1 时画面永远不拉伸，按游戏分辨率加上下或左右黑边。2025-03 补丁说明里加的启动参数。"
o["description_en"] = "When 1, the picture is never stretched; it always letterboxes or pillarboxes to the game resolution. Added as a launch argument in the March 2025 patch notes."
o["value"] = {"kind": "enum", "choices": [{"value": 0, "label_zh": "0（默认，允许拉伸）", "label_en": "0 (default, stretching allowed)"},
                                          {"value": 1, "label_zh": "1（永不拉伸，加黑边）", "label_en": "1 (never stretch, add bars)"}]}
add_note(o, "据 EA 论坛玩家引用的 2025-03 补丁说明：“+mat_no_stretching 1 会阻止所有分辨率拉伸，总是按游戏分辨率加黑边”。和拉伸屏正好相反，想要拉伸就别加。有玩家报告换成 DX12 后不生效。",
         "Per the March 2025 patch note quoted on the EA forum: '+mat_no_stretching 1 prevents all resolution stretching and always letterboxes or pillarboxes'. The opposite of stretched res, so leave it out if you want stretching. One player reports it doesn't work since DX12.")
o = opt("+mat_wide_pillarbox")
o["description_zh"] = "推测：超宽屏（比如 21:9）时是否左右加黑边，默认 1。没有找到公开资料。"
o["description_en"] = "Inferred: whether to pillarbox (side bars) on ultrawide screens such as 21:9; default 1. No public documentation found."

o = opt("+showfps_enabled")
o["ui_tier"] = "advanced"
o["value"] = {"kind": "enum", "choices": [{"value": 0, "label_zh": "关", "label_en": "Off"}, {"value": 1, "label_zh": "开", "label_en": "On"}]}
o["name_zh"], o["name_en"] = "显示帧数（showfps_enabled）", "Show FPS (showfps_enabled)"
add_note(o, "名称推断是帧数显示开关；和 +cl_showfps 不同，它在运行时没有被锁定。", "Inferred from the name to toggle an FPS display; unlike +cl_showfps it isn't locked at runtime.")

# ── -dev: no longer skips the intro (user test, 2026-12-03) ──
d["sources"].append({"id": "user_report_dev", "type": "community", "publisher": "本项目作者实测反馈",
    "title": "-dev 已经不能跳过开场动画", "url": None, "date": "2026-12-03"})
o = opt("-dev")
o.update(status="no_effect", ui_tier="hidden", category="legacy", confidence="high",
         name_zh="开发者模式（-dev，已失效）", name_en="Developer mode (-dev, no longer works)",
         description_zh="老攻略说它能跳过开场动画，现在已经不行了。",
         description_en="Old guides say it skips the intro videos; it no longer does.")
o["sources"].insert(0, "user_report_dev")
old_risk = o["risk"]
o["risk"] = {"level": "low", "note_zh": "已经不能跳过开场动画了，留着没用，可以删掉。",
             "note_en": "It no longer skips the intro, so it does nothing; you can remove it."}
add_note(o, "以前的风险提示：" + old_risk["note_zh"], "Earlier warning: " + old_risk["note_en"])
add_note(o, "2026-12 实测：加了 -dev 开场动画照样播放，已不能跳过，所以改为已失效。参数名在正式版程序里还在，但没有可见效果。",
         "Tested 2026-12: the intro still plays with -dev, so it is now marked as no effect. The name is still in the retail binary, but it does nothing visible.")

# ── Popular options, ranked by how often forum / community guides recommend them ──
d["sources"].append({"id": "popular_survey", "type": "community", "publisher": "本项目整理",
    "title": "常用启动项排序依据：ProSettings、GamersDecide、PositionIsEverything 的启动项榜单，EA 论坛启动项讨论帖，B 站 APEX CFG 启动项专栏",
    "url": "https://prosettings.net/blog/best-apex-legends-launch-commands/", "date": "2026-12-03"})
POPULAR = ["-novid", "+fps_max", "-fullscreen", "-high", "+cl_fovScale", "+exec", "+cl_showfps",
           "-no_render_on_input_thread", "+lobby_max_fps", "+miles_language", "+reticle_color",
           "+mat_letterbox_aspect_goal", "+mat_letterbox_aspect_min"]
for i, f in enumerate(POPULAR, 1):
    o = opt(f)
    assert o["ui_tier"] in ("basic", "advanced"), f
    o["popular_rank"] = i
    if "popular_survey" not in o["sources"]:
        o["sources"].append("popular_survey")
d["categories"].insert(0, {"id": "popular", "name_zh": "常用启动项（论坛 / 社区最常推荐）",
                           "name_en": "Popular (most recommended in forums & community)"})

d["runtime_dump"] = {"what_zh": rt["source"], "locked_flags": sorted(LOCK),
                     "note_zh": "DEVELOPMENTONLY / CHEAT / HIDDEN 标记的变量在正式版里一般改不了；每个 + 选项的 runtime 字段记录了运行时的标记、默认值和范围。"}
json.dump(d, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("locked", locked_n, "added", added, "total", len(d["options"]))
