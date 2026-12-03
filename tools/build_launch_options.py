# -*- coding: utf-8 -*-
"""Builds apex_launch_options.json (Steam 版 Apex Legends 启动项清单).

游戏更新后重新生成数据（只读取程序里的字符串，不运行、不修改游戏）：
  strings -a -n 3 "<R5R S30 客户端>/r5apex_dx12.exe" > s30_strings.txt
  strings -a -n 3 "<Steam 版 r5apex_dx12.exe 的副本>" > steam_strings.txt
  python3 -I build_launch_options.py raw.json s30_strings.txt steam_strings.txt
  python3 -I i18n_en.py raw.json i18n.json
  python3 -I runtime_merge.py i18n.json runtime_s30_cvars.json steam_strings.txt ../data/apex_launch_options.json
  python3 -I make_options_js.py ../data/apex_launch_options.json ../data/options.js
"""
import json, sys

OUT = sys.argv[1]

SOURCES = [
    {"id": "ea_help_fps", "type": "official", "publisher": "EA Help",
     "title": "Apex Legends FPS guide: show, cap, and change your frame rate",
     "url": "https://help.ea.com/en/articles/apex-legends/change-and-cap-fps/",
     "date": "约 2026-08（页面显示 3 个月前更新）"},
    {"id": "ea_dx12_beta", "type": "official", "publisher": "EA 论坛官方博客 (EA_David)",
     "title": "Season 15 DX 12 Beta info",
     "url": "https://forums.ea.com/blog/apex-legends-game-info-hub-en/season-15-dx-12-beta-info/9465500",
     "date": "2022（第 15 赛季）"},
    {"id": "ea_forum_dx11_drop", "type": "community", "publisher": "EA 论坛（玩家帖）",
     "title": "Heads up! DX11 Support will be dropped soon",
     "url": "https://forums.ea.com/discussions/apex-legends-general-discussion-en/heads-up-dx11-support-will-be-dropped-soon/11928628",
     "date": "约 2025-02"},
    {"id": "ea_forum_dx12json", "type": "community", "publisher": "EA 论坛（玩家帖）",
     "title": "Apex legends: SettingsDX12.json not found (EA Client)",
     "url": "https://forums.ea.com/discussions/apex-legends-technical-issues-en/apex-legends-settingsdx12-json-not-found-ea-client/5788247",
     "date": "约 2025"},
    {"id": "note_binary_2026", "type": "binary_analysis", "publisher": "note.com (Kariya)",
     "title": "[Apex Legends] Comprehensive list of current launch options（r5apex_dx12.exe 静态分析）",
     "url": "https://note.com/kaaariyaaa/n/n33e7d5db456d",
     "date": "2026-09-13"},
    {"id": "note_dx11_gone", "type": "community", "publisher": "note.com (ApexConfig)",
     "title": "As of May 2025, there is no way to switch to DirectX 11",
     "url": "https://note.com/apexconfig/n/n46b58e6cb822",
     "date": "2025-05-09"},
    {"id": "apexdb", "type": "community", "publisher": "apexdb.gg",
     "title": "Apex Legends launch options — the commands that work, and a builder",
     "url": "https://apexdb.gg/launch-options/",
     "date": "2026-10-15（页面标注核对日期）"},
    {"id": "xtendedview", "type": "community", "publisher": "XtendedView",
     "title": "Apex Legends Launch Options Commands List for Steam",
     "url": "https://xtendedview.com/apex-legends-launch-options-commands/",
     "date": "2026-11-19"},
    {"id": "steam_guide_jowimp", "type": "community", "publisher": "Steam 社区指南 (Jowimp)",
     "title": "APEX LEGENDS LAUNCH OPTIONS（指南已被 Steam 下架）",
     "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3358097760",
     "date": "2024-11-01"},
    {"id": "steam_guide_intro", "type": "community", "publisher": "Steam 社区指南 (Maxonymous)",
     "title": "How To Disable The Respawn Entertainment Intro（指南已被 Steam 下架）",
     "url": "https://steamcommunity.com/sharedfiles/filedetails/?id=2289409715",
     "date": "2020-12-01"},
    {"id": "steam_thread_cpu", "type": "community", "publisher": "Steam 社区讨论",
     "title": "Apex now consumes more CPU（玩家引用的补丁说明）",
     "url": "https://steamcommunity.com/app/1172470/discussions/0/595152778808007571/",
     "date": "2025-06-24"},
    {"id": "prosettings", "type": "community", "publisher": "ProSettings.net",
     "title": "Best Apex Legends Launch Commands",
     "url": "https://prosettings.net/blog/best-apex-legends-launch-commands/",
     "date": "2023-09-15"},
    {"id": "gamertagzero", "type": "community", "publisher": "GamerTagZero",
     "title": "Apex Legends - Best Launch Options for Steam (Updated)",
     "url": "https://gamertagzero.com/apex-legends-useful-launch-options-for-steam/",
     "date": "2024-12-26"},
    {"id": "apexseasons", "type": "community", "publisher": "ApexSeasons",
     "title": "Apex Legends Launch Options: Steam Command Generator",
     "url": "https://apexseasons.online/tools/launch-options-generator/",
     "date": "2026-11-09（页面标注核对日期）"},
    {"id": "fpstweak", "type": "vendor", "publisher": "FpsTweak（卖优化软件的厂商）",
     "title": "Best Apex Legends Settings for Max FPS and Visibility (2026)",
     "url": "https://fpstweak.com/blog/best-apex-legends-settings-for-fps",
     "date": "2026-10-23"},
    {"id": "ghostcfg", "type": "vendor", "publisher": "GhostCFG（卖配置的厂商）",
     "title": "Apex Legends Config: autoexec.cfg Location, Launch Options",
     "url": "https://ghostcfg.com/apex-config",
     "date": "2026-08-01"},
    {"id": "javelin_news", "type": "community", "publisher": "The Esports Library（转述 EA 公告）",
     "title": "Apex Legends Moves to EA Javelin Anticheat Sept 29",
     "url": "https://theesportslibrary.com/apex-legends/apex-legends-ea-javelin-anticheat-switch/",
     "date": "2026-09-27"},
]

CATEGORIES = [
    ("fps", "帧率与性能显示"),
    ("display", "显示与窗口"),
    ("startup", "启动与片头"),
    ("cpu", "CPU 与线程"),
    ("input", "输入"),
    ("audio", "音频"),
    ("config", "配置文件"),
    ("integration", "第三方集成"),
    ("render_internal", "DX12 / PSO 底层（开发用）"),
    ("debug_log", "日志与调试（开发用）"),
    ("memory", "内存（开发用）"),
    ("network", "网络（开发用）"),
    ("platform", "平台与登录（开发用）"),
    ("security", "反作弊与安全相关（禁止提供）"),
    ("devtools", "开发 / QA 工具（开发用）"),
    ("legacy", "已失效 / 旧版本遗留"),
    ("not_apex", "不属于 Apex 的参数（别填进 Apex）"),
    ("cvar_hud", "控制台变量：HUD / 界面"),
    ("cvar_perf", "控制台变量：性能 / 渲染"),
    ("cvar_anim", "控制台变量：动画 / 布娃娃"),
    ("cvar_audio", "控制台变量：声音"),
    ("cvar_input", "控制台变量：输入"),
    ("cvar_net", "控制台变量：网络 / 插值"),
    ("cvar_liveapi", "LiveAPI（直播 / 赛事数据接口，官方）"),
]

STATUS = {
    "official": "EA / Respawn 官方文档明确写了，可以放心用",
    "community_working": "官方没写，但多个社区来源近期报告有效",
    "disputed": "来源互相矛盾，效果不确定",
    "untested": "游戏程序里存在这个参数名（或是通用 Source 参数），但没有可靠的实测",
    "no_effect": "据报现在不起作用，或已被游戏设置接管",
    "removed": "已确认失效 / 已被移除",
}

UI_TIER = {
    "basic": "放在主菜单，普通玩家可以直接勾选",
    "advanced": "放在“高级”折叠区，带说明",
    "expert": "放在“实验 / 专家”区，需要醒目警告，默认隐藏",
    "hidden": "不要在 UI 里提供，只作记录（开发、调试、反作弊相关或已失效）",
}

opts = []

def add(flag, name, desc, category, status, tier, sources, value=None, risk="low",
        risk_note=None, note=None, aliases=None, group=None, confidence="medium",
        syntax=None, name_en=None, desc_en=None, note_en=None):
    if value is None:
        value = {"kind": "none"}
    if syntax is None:
        syntax = "{flag}" if value["kind"] == "none" else "{flag} {value}"
    o = {
        "id": flag.lstrip("-+").lower().replace("=", "_"),
        "flag": flag,
        "prefix": flag[0],
        "aliases": aliases or [],
        "name_zh": name,
        "description_zh": desc,
        "category": category,
        "value": value,
        "syntax": syntax,
        "status": status,
        "confidence": confidence,
        "ui_tier": tier,
        "risk": {"level": risk, "note_zh": risk_note} if risk_note else {"level": risk},
        "exclusive_group": group,
        "notes_zh": note,
        "sources": sources,
    }
    if name_en:
        o["name_en"], o["description_en"], o["notes_en"] = name_en, desc_en, note_en
    opts.append(o)

# ───────────────────────── 帧率 ─────────────────────────
add("+fps_max", "帧率上限",
    "限制游戏最高帧率。EA 官方帮助页写明可在 Steam 启动选项里填 +fps_max <帧数>。",
    "fps", "official", "basic", ["ea_help_fps", "apexdb", "gamertagzero", "fpstweak", "steam_guide_jowimp"],
    value={"kind": "int", "min": 0, "max": 1000, "unit": "fps",
           "examples": [0, 60, 144, 165, 240, 300],
           "special": {"0": "不限帧（社区说法，官方没写）", "unlimited": "部分玩家用 unlimited 代替 0，哪个有效有争议"}},
    confidence="high",
    note="官方只写了“填一个帧数”。0 = 不限帧是社区说法。默认上限有说 144、也有说约 300，来源不一。开了可变刷新率（G-Sync/FreeSync）时，社区建议比显示器刷新率低约 3 帧。EA 提醒：设一个电脑跑不到的上限可能导致性能问题。ProSettings 旧文写成“+fps max”（中间是空格）是笔误，正确是下划线。")

add("+lobby_max_fps", "大厅帧率上限",
    "限制大厅 / 菜单里的帧率（默认 60）。",
    "fps", "disputed", "advanced", ["apexdb"],
    value={"kind": "int", "min": 0, "max": 1000, "unit": "fps", "default": 60, "examples": [60, 144, 0]},
    confidence="low",
    note="apexdb 说它出现在 2025 年 3 月的补丁说明里，但那份补丁说明已被 EA 撤下，EA 帮助页没有收录。没找到第二个独立来源。")

add("+cl_showfps", "显示帧数计数器",
    "在画面上显示帧率（和帧时间）。",
    "fps", "community_working", "advanced", ["prosettings", "apexseasons", "gamertagzero", "steam_guide_jowimp", "fpstweak", "note_binary_2026"],
    value={"kind": "enum", "choices": [
        {"value": 0, "label_zh": "关闭"}, {"value": 1, "label_zh": "简单帧数"},
        {"value": 4, "label_zh": "详细（社区最常用）"}]},
    note="EA 没有文档。官方推荐的做法是游戏内 设置 > 游戏玩法 > 性能显示（Performance Display）。各来源用 1 或 4，具体每个值的效果没有官方说明。")

# ───────────────────────── 显示 ─────────────────────────
add("-fullscreen", "强制全屏（独占）", "以独占全屏模式启动。",
    "display", "community_working", "basic",
    ["note_binary_2026", "gamertagzero", "prosettings", "apexseasons", "fpstweak", "steam_guide_jowimp", "apexdb"],
    aliases=["-full"], group="display_mode",
    note="Windows 老是把游戏切成无边框时有用。游戏内“显示模式”设置能做同样的事。")
add("-windowed", "强制窗口化", "以窗口模式启动。",
    "display", "community_working", "advanced",
    ["note_binary_2026", "gamertagzero", "prosettings", "apexseasons", "xtendedview"],
    aliases=["-window", "-sw"], group="display_mode")
add("-noborder", "无边框窗口", "以无边框窗口启动。",
    "display", "untested", "advanced", ["note_binary_2026"], group="display_mode",
    note="2026-09 的程序分析里存在，标为“普通玩家可用”，但没有找到实测报告。一般与 -windowed 一起用。")
add("-forceborder", "强制窗口边框", "窗口模式下强制显示边框。",
    "display", "untested", "expert", ["note_binary_2026"])
add("-width", "启动分辨率宽度", "指定启动时的水平分辨率。",
    "display", "untested", "advanced", ["note_binary_2026", "xtendedview"],
    aliases=["-w"], value={"kind": "int", "min": 640, "max": 7680, "unit": "px", "examples": [1920, 2560, 1728, 1440]},
    note="程序分析里是 -width；-w 是 Valve 通用写法，Apex 是否认 -w 未验证。游戏内分辨率设置会覆盖它。")
add("-height", "启动分辨率高度", "指定启动时的垂直分辨率。",
    "display", "untested", "advanced", ["note_binary_2026", "xtendedview", "prosettings", "apexseasons"],
    aliases=["-h"], value={"kind": "int", "min": 480, "max": 4320, "unit": "px", "examples": [1080, 1440, 1080, 720]},
    note="同上。-h 在 ProSettings 和 ApexSeasons 出现过。")
add("-refresh", "刷新率", "强制使用指定的显示器刷新率。",
    "display", "disputed", "advanced", ["xtendedview", "apexdb", "apexseasons", "gamertagzero", "steam_guide_jowimp"],
    aliases=["-freq"], value={"kind": "int", "min": 30, "max": 540, "unit": "Hz", "examples": [60, 144, 165, 240, 360]},
    confidence="low",
    note="GamerTagZero（2024-12）说“由游戏设置管理，这个参数不起作用”；其他来源列出但没说实测。2026-09 的程序分析清单里没出现。只能填显示器支持的刷新率。")
add("-adapter", "指定显卡编号", "多显卡时指定用第几块显卡（从 0 开始）。",
    "display", "untested", "expert", ["note_binary_2026"],
    value={"kind": "int", "min": 0, "max": 7, "examples": [0, 1]},
    note="笔记本双显卡更推荐在 Windows 图形设置里给 r5apex_dx12.exe 指定高性能 GPU。")
add("-mat_vsync", "启动时垂直同步", "启动时设定垂直同步（数值）。",
    "display", "untested", "expert", ["note_binary_2026"],
    value={"kind": "int", "min": 0, "max": 1, "examples": [0, 1]},
    note="游戏内 V-Sync 设置更可靠。")
add("-mat_antialias_mode", "启动时抗锯齿模式", "启动时设定抗锯齿模式（数值）。",
    "display", "untested", "expert", ["note_binary_2026"],
    value={"kind": "int", "min": 0, "max": 12, "examples": [0]}, confidence="low",
    note="具体数值含义没有资料。")
add("-resizing", "允许窗口缩小", "允许把窗口拖得比平常更小。",
    "display", "untested", "expert", ["note_binary_2026"])
add("-handheld", "掌机配置", "强制使用 PC 掌机（如 ROG Ally、Legion Go）的硬件配置档。",
    "display", "untested", "expert", ["note_binary_2026"])
add("-forcenovsync", "强制关闭垂直同步", "强制关闭垂直同步。",
    "display", "disputed", "advanced", ["prosettings", "apexseasons", "gamertagzero", "steam_guide_jowimp", "apexdb"],
    confidence="low",
    note="GamerTagZero 说“由游戏设置管理”；apexdb 说 EA 没提过，游戏内 V-Sync 设置做的是同一件事。2026-09 程序分析清单里没出现。建议 UI 里引导用户用游戏内设置。")

# ───────────────────────── 启动 ─────────────────────────
add("-novid", "跳过片头视频", "启动时不播放 EA / Respawn 片头。",
    "startup", "disputed", "basic",
    ["note_binary_2026", "xtendedview", "fpstweak", "ghostcfg", "steam_guide_jowimp", "apexdb", "gamertagzero", "steam_guide_intro"],
    aliases=["-novideo"], confidence="medium",
    note="2026 年的多个来源（程序分析、FpsTweak、GhostCFG）说有效；GamerTagZero（2024-12）和 2021 年的 Steam 指南作者说无效；apexdb 提到 2019 年有过加了它游戏打不开的报告。参数名在 2026-09 的程序里确实存在。无害，最坏情况是没效果。")
add("-dev", "开发者模式（跳过片头）", "跳过片头，直接进“点击继续”界面。",
    "startup", "community_working", "advanced",
    ["steam_guide_intro", "prosettings", "apexseasons", "gamertagzero", "xtendedview", "apexdb"],
    risk="medium", risk_note="有玩家报告加了以后对局中随机崩溃（2021），GamerTagZero 作者不推荐。",
    note="通常 -novid 就够了。旧说法“可修复低端显卡崩溃”没有官方依据。")
add("-nomenuvid", "关闭菜单背景视频", "不播放菜单背景视频。",
    "startup", "untested", "advanced", ["note_binary_2026"])
add("-endgamevid", "使用 EndGameVids 列表", "使用 EndGameVids 视频列表（开发用途）。",
    "startup", "untested", "hidden", ["note_binary_2026"])
add("-recapvid", "使用 RecapVids 列表", "使用 RecapVids 视频列表（开发用途）。",
    "startup", "untested", "hidden", ["note_binary_2026"])

# ───────────────────────── CPU ─────────────────────────
add("-high", "高进程优先级", "让 Windows 以“高”优先级运行游戏进程。",
    "cpu", "community_working", "advanced",
    ["prosettings", "apexseasons", "fpstweak", "gamertagzero", "ghostcfg", "steam_guide_jowimp", "apexdb"],
    risk="medium", risk_note="可能让后台程序（语音、直播）卡顿，弱机可能不稳定；有人报告会弹出更新错误。",
    note="GhostCFG 的评价是“无害，但效果被夸大”。")
add("-no_render_on_input_thread", "不在输入线程上渲染", "把渲染从输入线程上分离。",
    "cpu", "community_working", "advanced", ["steam_thread_cpu", "apexdb", "note_binary_2026", "steam_guide_jowimp"],
    group="render_thread", confidence="medium",
    note="据玩家引用的 2025-06 补丁说明：8 核及以上 CPU 已默认开启；少于 8 核可以手动加上。2026-09 程序分析作者提醒不要把它当成“降低输入延迟”的命令。官方原文（X/Twitter）本次无法直接打开核对。")
add("-render_on_input_thread", "在输入线程上渲染（关闭上一项）", "恢复旧行为，关闭 -no_render_on_input_thread。",
    "cpu", "community_working", "advanced", ["steam_thread_cpu", "apexdb", "note_binary_2026"],
    group="render_thread",
    note="8 核及以上 CPU 如果升级后反而卡顿，可以试这个。和上一项二选一。")
add("-numworkerthreads", "工作线程数", "强制指定游戏的工作线程数量。",
    "cpu", "untested", "expert", ["note_binary_2026"],
    value={"kind": "int", "min": 1, "max": 64, "examples": [6, 8, 12]},
    risk="medium", risk_note="覆盖游戏自己的调度，可能让 1% low 帧和帧时间变差。",
    note="旧的 -threads 已据报无效，这个才是 2026 年程序里实际存在的参数名。必须实测帧时间。")
add("-numreservedcores", "保留核心数", "从任务系统中保留若干核心不用。",
    "cpu", "untested", "expert", ["note_binary_2026"],
    value={"kind": "int", "min": 0, "max": 16, "examples": [1, 2]},
    risk="medium", risk_note="同上，可能降低帧时间稳定性。")
add("-disableECores", "不使用小核（E 核）", "Intel 12 代及以后的混合架构 CPU 上，不把游戏线程放到 E 核。",
    "cpu", "untested", "expert", ["note_binary_2026"],
    risk="medium", risk_note="同上。")
add("-forcedAffinity", "强制 CPU 亲和性", "强制设定 CPU 亲和性。",
    "cpu", "untested", "expert", ["note_binary_2026"],
    value={"kind": "string", "examples": []}, confidence="low",
    risk="medium", risk_note="值的格式没有资料，不建议提供。")
add("-numPSOThreads", "PSO 编译线程数", "DX12 管线状态（着色器）创建用的工作线程数。",
    "cpu", "untested", "expert", ["note_binary_2026"],
    value={"kind": "int", "min": 1, "max": 32, "examples": [2, 4]},
    risk="medium", risk_note="可能让着色器编译不均匀，引起卡顿。")
add("-threads", "线程数（旧）", "旧 Source 引擎的线程数参数。",
    "legacy", "no_effect", "hidden", ["gamertagzero", "apexseasons", "steam_guide_jowimp"],
    value={"kind": "int", "min": 1, "max": 64, "examples": [8]},
    note="GamerTagZero：“游戏自己控制线程，这个不起作用”。2026-09 程序分析里没有这个参数名，对应的是 -numworkerthreads。")

# ───────────────────────── 输入 ─────────────────────────
add("-nojoy", "禁用手柄", "关闭手柄 / 摇杆子系统。",
    "input", "untested", "advanced", ["note_binary_2026"],
    note="只用键鼠的玩家可以考虑；用手柄的千万别加。")
add("-gamepad_ignore_local", "忽略本地手柄", "忽略本机连接的手柄。",
    "input", "untested", "expert", ["note_binary_2026"])
add("-nomouse", "禁用鼠标", "关闭鼠标输入。",
    "input", "untested", "hidden", ["note_binary_2026"], note="正常游戏不会用到。")
add("+m_rawinput", "原始鼠标输入", "使用原始鼠标输入，忽略 Windows 鼠标设置。",
    "input", "untested", "expert", ["steam_guide_jowimp"],
    value={"kind": "enum", "choices": [{"value": 0, "label_zh": "关"}, {"value": 1, "label_zh": "开"}]},
    confidence="low",
    note="只有一个已被下架的 Steam 指南提到；2026-09 程序分析的 cvar 清单里没列出它（输入类列的是 cl_use_raw_input_buffer）。")

# ───────────────────────── 音频 ─────────────────────────
add("-nosound", "关闭声音", "完全关闭声音系统。",
    "audio", "untested", "advanced", ["note_binary_2026", "prosettings", "apexseasons"],
    note="竞技游戏里基本没用，只用于排查问题。")
add("-channels", "输出声道数", "覆盖 Miles/XAudio 的输出声道数。",
    "audio", "untested", "expert", ["note_binary_2026"],
    value={"kind": "int", "min": 1, "max": 8, "examples": [2, 6, 8]}, confidence="low")
add("-binkchannels", "视频声道数", "Bink 视频使用的声道数。",
    "audio", "untested", "hidden", ["note_binary_2026"],
    value={"kind": "int", "min": 1, "max": 8, "examples": [2]})
add("-rate", "音频采样相关", "Miles/XAudio 初始化附近引用的参数，不是旧 Source 的网络 rate。",
    "audio", "untested", "hidden", ["note_binary_2026"],
    value={"kind": "int", "examples": []}, confidence="low")
add("-milesdump", "Miles 音频诊断转储", "音频调试用。", "audio", "untested", "hidden", ["note_binary_2026"])
add("-milesrecord", "Miles 音频录制", "音频调试用。", "audio", "untested", "hidden", ["note_binary_2026"])

# ───────────────────────── 配置 ─────────────────────────
add("+exec", "启动时执行配置文件", "启动时运行 cfg 文件夹里的配置文件（通常是 autoexec.cfg）。",
    "config", "community_working", "advanced", ["ghostcfg", "steam_guide_jowimp", "apexdb"],
    value={"kind": "string", "default": "autoexec", "examples": ["autoexec"]},
    note="写 +exec autoexec，不要带 .cfg 后缀。Steam 版路径：Steam\\steamapps\\common\\Apex Legends\\cfg\\autoexec.cfg（文件夹可能需要自己建）。apexdb 说 Respawn 在 2024-02 限制了 exec（对局中链式执行被禁），GhostCFG（2026-08）仍然推荐使用，两者矛盾。这个 App 只帮用户生成启动项字符串，不去写游戏目录。",
    confidence="medium")
add("-autoconfig", "恢复默认画质", "按检测到的硬件把视频和性能设置恢复默认；加着它时会忽略 cfg 文件。",
    "config", "untested", "expert", ["xtendedview"],
    note="这是 Valve 通用参数，XtendedView 提醒 Apex 不是 Valve 游戏，需自行验证。用完要删掉，否则每次启动都会重置。")

# ───────────────────────── 集成 ─────────────────────────
add("-nodiscord", "关闭 Discord 集成", "关闭 Discord 集成 / 状态显示（Rich Presence）。",
    "integration", "untested", "advanced", ["note_binary_2026"])

# ───────────────────────── DX12 底层 ─────────────────────────
for f, d in [
    ("-gpubuffer_capacity_mb", "GPU 缓冲池容量（MB）"),
    ("-rhi_dx12_large_upload_buffer_size_kb", "DX12 大上传缓冲大小（KB）"),
    ("-rhi_dx12_small_upload_buffer_size_kb", "DX12 小上传缓冲大小（KB）"),
    ("-rhi_dx12_max_worker_threads_for_high_prio_copies", "DX12 高优先级拷贝的最大工作线程数"),
]:
    add(f, d, d + "。DX12 后端内部参数。", "render_internal", "untested", "hidden", ["note_binary_2026"],
        value={"kind": "int", "examples": []},
        note="程序分析作者：调大不会提高帧数，一般不应修改。")
add("-rhi_dx12_uma_always_use_high_prio_copies", "UMA 总是使用高优先级拷贝", "DX12 后端内部参数（集显 / 统一内存架构相关）。",
    "render_internal", "untested", "hidden", ["note_binary_2026"])
for f, d in [
    ("-new_pso_cache", "使用新的 PSO 缓存实现"),
    ("-no_pso_caching", "关闭 PSO 缓存（不建议）"),
    ("-pso_hash_scramble", "打乱 PSO 缓存哈希（测试用）"),
    ("-dx12_instrumented", "DX12 插桩路径"),
    ("-dxdebug", "DirectX 调试"),
    ("-gpuhang_dred", "用 DRED 诊断 GPU 挂起"),
    ("-renderdoc", "RenderDoc 抓帧路径"),
    ("-ref", "参考光栅化器（调试渲染器）"),
]:
    add(f, d, d + "。渲染开发 / 故障分析用。", "render_internal", "untested", "hidden", ["note_binary_2026"],
        note="程序分析作者：这一组大多是给开发和故障分析用的，不是给玩家的。")

# ───────────────────────── 日志 ─────────────────────────
for f, d in [
    ("-condebug", "把控制台输出记到 console.log"),
    ("-conclearlog", "启动时删除 console.log"),
    ("-logflush", "主动刷新日志（可能增加磁盘读写）"),
    ("-logtofile", "日志写入文件"),
    ("-logtostdout", "日志输出到标准输出"),
    ("-logtodebugoutput", "日志输出到 Windows 调试输出"),
    ("-fs_log", "文件系统访问日志"),
    ("-fs_debug", "文件系统调试"),
    ("-reportbadopen", "报告有问题的文件打开 / 读取"),
    ("-nocrashdialog", "不弹出部分“内存不能为 read”错误框"),
]:
    src = ["xtendedview"] if f in ("-condebug", "-nocrashdialog") else ["note_binary_2026"]
    add(f, d, d + "。", "debug_log", "untested", "hidden", src)
add("-heapsize", "堆大小（KB）", "旧 Source 引擎的堆内存大小参数。",
    "legacy", "no_effect", "hidden", ["xtendedview"],
    value={"kind": "int", "examples": []},
    note="Valve 通用参数，针对 32 位老游戏；Apex 是 64 位，基本可以确定无意义（推断）。")

# ───────────────────────── 内存 ─────────────────────────
for f, d in [
    ("-heapcheck", "堆检查"), ("-leakcheck", "内存泄漏检查"),
    ("-randomizememory", "随机化内存内容"), ("-memWaste", "模拟内存不足"),
    ("-noinitmemory", "不初始化内存"), ("-pakNoVirtAlloc", "资源包不使用虚拟内存分配"),
]:
    add(f, d, d + "。开发与验证用，不能省内存。", "memory", "untested", "hidden", ["note_binary_2026"])

# ───────────────────────── 网络 ─────────────────────────
for f, d in [
    ("-port", "网络端口"), ("-ip", "绑定的 IP 地址"), ("-netspike", "网络尖峰诊断"), ("-reuse", "套接字复用"),
    ("-nodns", "不使用 DNS"), ("-noip", "不使用 IP"),
    ("-NoQueuedPacketThread", "不使用排队发包线程"), ("-noearlynet", "不提前初始化网络"),
]:
    add(f, d, d + "。", "network", "untested", "hidden", ["note_binary_2026"],
        note="程序分析作者：不是用来改善 ping 的设置。")

# ───────────────────────── 平台 ─────────────────────────
for f, d in [
    ("-origin", "使用 Origin 平台"), ("-noorigin", "不使用 Origin 平台"),
    ("-origin_use_jwt", "Origin 使用 JWT"), ("-origin_not_use_jwt", "Origin 不使用 JWT"),
    ("-originForceUpToDate", "强制 Origin 为最新"), ("-noplatform", "不使用平台层"),
    ("-nocrossplay", "关闭跨平台"),
]:
    add(f, d, d + "。", "platform", "untested", "hidden", ["note_binary_2026"],
        risk="medium", risk_note="可能导致无法登录或匹配。",
        note="程序分析作者：不是普通玩家该调整的部分。跨平台匹配请用游戏内设置。")

# ───────────────────────── 安全（禁止提供） ─────────────────────────
for f, d in [
    ("-insecure", "非安全模式启动（Source 引擎旧参数）"),
    ("-EOS_FORCE_ANTICHEATCLIENTNULL", "把 EOS 反作弊客户端指向空 / 测试路径（内部测试用）"),
    ("-netconpassword", "远程网络控制台密码"),
    ("-netconport", "远程网络控制台端口"),
    ("-defaultKey", "内部网络加密 / 认证"),
]:
    add(f, d, d + "。", "security", "untested", "hidden", ["note_binary_2026"],
        risk="high",
        risk_note="和反作弊 / 安全相关。即使只是“试试”，也可能导致无法进入对局，或被反作弊系统标记。绝对不要在 App 里提供。",
        note="程序分析作者：程序里有这个参数名，不代表在正式版里能用；-insecure 也不代表能关掉反作弊。")

# ───────────────────────── 开发工具 ─────────────────────────
for f, d in [
    ("-buildcubemaps", "生成环境贴图"), ("-navanalyze", "导航网格分析"),
    ("-navforceanalyze", "强制导航网格分析"), ("-makereslists", "生成资源列表"),
    ("-makedevshots", "生成开发截图"), ("-profileinit", "初始化性能分析"),
    ("-profilemapload", "地图加载性能分析"), ("-run_headless", "无界面运行"),
    ("-allowmultiple", "允许多开"), ("-prerelease_test", "预发布测试"),
]:
    add(f, d, d + "。开发 / QA 用，不是隐藏的优化项。", "devtools", "untested", "hidden", ["note_binary_2026"],
        aliases=["-multiple"] if f == "-allowmultiple" else None,
        risk="medium" if f == "-allowmultiple" else "low",
        risk_note="多开客户端在正式服可能违反用户协议。" if f == "-allowmultiple" else None)

# ───────────────────────── 已失效 ─────────────────────────
add("-eac_launcher_settings", "DX12 测试版开关（旧）", "第 15 赛季（2022）官方 DX12 测试版的开启参数：-eac_launcher_settings SettingsDX12.json。",
    "legacy", "removed", "hidden", ["ea_dx12_beta", "ea_forum_dx12json", "fpstweak", "xtendedview"],
    value={"kind": "string", "examples": ["SettingsDX12.json"]}, confidence="high",
    note="DX12 已在 2025 年成为唯一渲染器，2026-09-29 起 PC 版反作弊也从 Easy Anti-Cheat 换成了 EA Javelin，这个 EAC 参数已无意义。旧指南里还能看到它。如果用户的启动项里还留着，App 应提示删掉。")
add("-anticheat_settings", "DX11 反作弊配置（旧）", "DX11 过渡期用来以 DX11 启动：-anticheat_settings=SettingsDX11.json。",
    "legacy", "removed", "hidden", ["ea_forum_dx11_drop", "apexdb", "ea_forum_dx12json"],
    value={"kind": "string", "examples": ["SettingsDX11.json", "Settings.json"]},
    syntax="{flag}={value}", confidence="high",
    note="DX11 支持已于 2025-03-25 补丁移除（玩家帖转述官方通知），之后 PC 又换到 EA Javelin 反作弊。")
add("+r_dx11", "强制 DX11（旧）", "旧的 DX11 切换方式。", "legacy", "removed", "hidden", ["note_dx11_gone"],
    value={"kind": "int", "examples": [1]}, confidence="high",
    note="2025-05 起已无任何方法切回 DX11。")
add("-d3d11", "强制 DX11（旧）", "旧的 DX11 切换方式。", "legacy", "removed", "hidden", ["note_dx11_gone"],
    confidence="high", note="同上。Steam 启动时的“Play Apex Legends (DirectX 11)”选项也已失效。")
add("-dxlevel", "DirectX 等级（旧 Source）", "旧 Source 引擎的 DirectX 等级参数，常见写法 -dxlevel 95。",
    "legacy", "no_effect", "hidden", ["prosettings", "apexseasons", "gamertagzero", "steam_guide_jowimp"],
    value={"kind": "int", "examples": [95]}, confidence="medium",
    note="Apex 现在只有 DX12，2026-09 程序分析里也没有这个参数名。“用 DX9 启动更省资源”的说法不成立（推断）。")
add("-console", "开发者控制台（旧）", "旧 Source 参数，启动时打开开发者控制台。",
    "legacy", "removed", "hidden", ["gamertagzero", "xtendedview"],
    note="GamerTagZero：正式版里已禁用开发者控制台。")
add("-preload", "预加载资源", "开局前预加载贴图和地图资源。",
    "legacy", "disputed", "advanced", ["ghostcfg", "steam_guide_jowimp", "gamertagzero", "apexdb", "prosettings", "apexseasons"],
    aliases=["-cl_forcepreload"],
    risk="low", risk_note="Steam 指南作者说在大逃杀里可能造成卡顿和冻结。",
    note="GamerTagZero 说已过时（游戏自己处理预加载）；GhostCFG 说开局卡顿时可以用。2026-09 程序分析里没列出。另有写法 -cl_forcepreload 1。")
add("+twitch_prime_linked1", "Twitch Prime 福利（假）", "网传可以白嫖 Twitch Prime 会员福利。",
    "legacy", "no_effect", "hidden", ["prosettings"],
    risk="medium", risk_note="就算有效也属于绕过付费权益，可能违反用户协议。",
    note="只有 2022 年一篇文章提到，没有任何证据有效。")
add("+gfx_nvnUseLowLatency", "NVIDIA 低延迟（假）", "网传可以开 NVIDIA 低延迟。",
    "legacy", "no_effect", "hidden", ["gamertagzero"],
    value={"kind": "int", "examples": [1]},
    note="只出现在 2021 年的一条读者评论里。NVN 是任天堂 Switch 的图形 API，PC 上没有意义（推断）。请用游戏内的 NVIDIA Reflex 设置。")

# ───────────────────────── 不属于 Apex ─────────────────────────
for f, d in [("-login", "Steam 客户端登录参数"), ("-tcp", "Steam 客户端网络参数"), ("-silent", "Steam 客户端静默启动")]:
    add(f, d, d + "，是 Steam 本身的参数，不是 Apex 的。", "not_apex", "no_effect", "hidden", ["xtendedview"],
        risk="medium" if f == "-login" else "low",
        risk_note="-login 会把账号密码明文写进启动项，共用电脑上很危险。" if f == "-login" else None)

# ───────────────────────── 控制台变量（+ 前缀） ─────────────────────────
CVAR_NOTE = "2026-09 程序分析确认程序里存在，可以用 +名称 值 的形式写进启动项。作者提醒：能注入 ≠ 正式版允许修改 ≠ 值会被保留。"
def cvar(name, cat, desc, default=None, rng=None, tier="expert", extra=None, risk="low", risk_note=None):
    v = {"kind": "number"}
    if default is not None: v["default"] = default
    if rng: v["min"], v["max"] = rng
    add("+" + name, name, desc, cat, "untested", tier, ["note_binary_2026"], value=v,
        note=CVAR_NOTE + (" " + extra if extra else ""), risk=risk, risk_note=risk_note)

cvar("cl_showfps_altframetime", "cvar_hud", "帧数计数器的另一种帧时间显示。")
cvar("cl_checkForFrametimeHitch", "cvar_perf", "检测帧时间卡顿。")
cvar("cl_drawhud", "cvar_hud", "是否绘制 HUD。", 1, extra="设为 0 会隐藏整个界面。")
cvar("cl_safearea", "cvar_hud", "界面安全区域。")
cvar("cl_showClanTags", "cvar_hud", "显示战队标签。", 1, tier="advanced")
cvar("cl_deathhints_enabled", "cvar_hud", "死亡提示。", 1)
cvar("cl_prevent_weapon_text_hints", "cvar_hud", "屏蔽武器文字提示。", 1)
cvar("cl_showpausedimage", "cvar_hud", "暂停画面显示。")
cvar("cl_showpos", "cvar_hud", "显示坐标、速度和视角（+cl_showpos 1）。", tier="advanced",
     extra="ProSettings、ApexSeasons、GamerTagZero 都列过，社区报告有效。")
cvar("cl_mouseenable", "cvar_input", "启用鼠标。")
cvar("cl_use_raw_input_buffer", "cvar_input", "使用原始输入缓冲。")
cvar("cl_anglespeedkey", "cvar_input", "按键转向速度倍率。", 0.67)
cvar("cl_idealpitchscale", "cvar_input", "理想俯仰缩放。", 0)
cvar("cl_async_bone_setup", "cvar_perf", "异步骨骼计算。", 1)
cvar("cl_updatedirty_async", "cvar_perf", "异步更新脏数据。", 0)
cvar("cl_cull_weapon_fx", "cvar_perf", "剔除武器特效。", 1)
cvar("cl_model_fx_gib_cull_radius", "cvar_perf", "碎块特效剔除半径。", 1000)
cvar("cl_retire_low_priority_lights", "cvar_perf", "淘汰低优先级光源。", 0)
cvar("cl_show_splashes", "cvar_perf", "显示水花效果。", 1)
cvar("cl_precache_root_lgnd_skins", "cvar_perf", "预缓存传奇皮肤。", 1, extra="关掉可能把加载挪到对局中，造成卡顿。")
cvar("cl_precache_use_pso_threads", "cvar_perf", "预缓存使用 PSO 线程。", 1, extra="同上。")
cvar("cl_anim_detail_dist", "cvar_anim", "动画细节距离。", 1500)
cvar("cl_anim_face_dist", "cvar_anim", "面部动画距离。", 250)
cvar("cl_anim_blend_transition_dist", "cvar_anim", "动画混合过渡距离。", 2500)
cvar("cl_anim_attachment_sound_enabled", "cvar_anim", "动画附件音效。", 1)
cvar("cl_anim_sequence_transition_full_weight_optimization", "cvar_anim", "动画序列过渡优化。", 0)
cvar("cl_anim_sounds_seek", "cvar_anim", "动画音效定位。", 1)
cvar("cl_disable_ragdolls", "cvar_anim", "关闭布娃娃物理。", 0)
cvar("cl_ragdoll_maxcount", "cvar_anim", "布娃娃最大数量。", 8, (0, 8))
cvar("cl_ragdoll_self_collision", "cvar_anim", "布娃娃自碰撞。", 1)
cvar("cl_ragdoll_force_fade_time", "cvar_anim", "布娃娃强制淡出时间（秒）。", 5)
cvar("cl_ragdoll_force_fade_time_local_view_player", "cvar_anim", "自己视角下布娃娃淡出时间（秒）。", 20)
cvar("cl_approx_footstep_origin", "cvar_audio", "近似计算脚步声位置。", 1,
     extra="脚步声相关，改动可能影响听声辨位。")
cvar("cl_footstep_event_max_dist", "cvar_audio", "脚步声事件最大距离。", 4000,
     extra="服务器端可能仍有限制。")
cvar("cl_footstep_event_max_dist_titan", "cvar_audio", "泰坦脚步声最大距离（泰坦陨落遗留）。", 4000)
cvar("cl_viewmodel_audio_seek_correction", "cvar_audio", "第一人称模型音频校正。", 1)
cvar("cl_voicein_normalize", "cvar_audio", "语音输入归一化。", 0)
cvar("cl_voice_lvl_blocks", "cvar_audio", "语音电平块数。", 30, (1, 200))
cvar("cl_voice_lvl_samples_per_block", "cvar_audio", "每块语音电平采样数。", 500, (1, 10000))
NET_RISK = "程序分析作者：照搬 Source 引擎的网络调参建议（interp 0、调高 updaterate 等）是“危险”的，服务器端限制依然有效。"
for n, d, dv, r in [
    ("cl_interpolate", "插值开关", 1.0, None), ("cl_interp_all", "全部插值", 0, None),
    ("cl_interpolation_before_prediction", "预测前插值", 1, None),
    ("cl_lagcompensation", "延迟补偿", 1, None),
    ("cl_updaterate_mp", "多人更新频率", 20, None), ("cl_updaterate_mp_override", "更新频率覆盖", 0, None),
    ("cl_resend", "重发间隔（秒）", 0.5, (0.5, 20.0)), ("cl_resend_timeout", "重发超时", 10, (0.5, 20000)),
    ("cl_forceAdjustTime", "强制调整时间", None, None),
    ("cl_restoreSimulationTimeBase", "恢复模拟时间基准", None, None),
    ("cl_snapshot_draw", "绘制快照信息", None, None),
]:
    cvar(n, "cvar_net", d + "。", dv, r, tier="hidden", risk="medium", risk_note=NET_RISK)
for n, d, dv in [
    ("cl_phys_maxticks", "物理最大 tick", 3), ("cl_phys_timescale", "物理时间缩放", 1.0),
    ("cl_phys_show_active", "显示活跃物理对象", 0), ("cl_physicsshadowupdate_render", "物理阴影渲染更新", 0),
    ("cl_allowABSCalculationDuringSnapshotScriptCalls", "快照脚本调用期间允许 ABS 计算", 1),
    ("cl_allowABSDuringSnapshotScriptCalls", "快照脚本调用期间允许 ABS", 1),
    ("cl_entCreateDeleteDebug", "实体创建删除调试", 0),
    ("cl_release_children_on_release", "释放时释放子对象", 1),
]:
    cvar(n, "cvar_perf", d + "。", dv, tier="hidden")
# ───────────────────────── LiveAPI（Respawn 官方文档：游戏目录 LiveAPI/readme.txt） ─────────────────────────
SOURCES.append({"id": "liveapi_readme", "type": "official", "publisher": "Respawn（随游戏安装的 LiveAPI/readme.txt、changelog.txt）",
    "title": "Apex Legends Live API readme（LiveAPI 2.5，第 29 赛季）", "url": None, "date": "readme 2025-03-26，changelog 至 2026-05-05"})
LIVE_NOTE_ZH = ("Respawn 在游戏目录 LiveAPI/readme.txt 里官方说明了这个参数。LiveAPI 是给直播、赛事和赛后分析用的数据接口："
                "游戏会通过 WebSocket 把对局事件发给你指定的程序。注意：只有在服务器允许时才会发送事件（一般是自定义比赛 / 赛事服务器），"
                "普通匹配里开了也收不到数据。")
LIVE_NOTE_EN = ("Officially documented by Respawn in LiveAPI/readme.txt in the game folder. LiveAPI is a data interface for streaming, "
                "tournaments and post-match analysis: the game sends match events over WebSocket to a program you choose. Events are only "
                "sent when the server allows it (usually custom matches / tournament servers); in normal matchmaking you won't get data.")
ONOFF = lambda d, s=None: {"kind": "enum", "default": d, **({"suggest": s} if s is not None else {}),
                           "choices": [{"value": 0, "label_zh": "关", "label_en": "Off"}, {"value": 1, "label_zh": "开", "label_en": "On"}]}
def live(n, zh, en, dzh, den, value, tier="advanced", status="official", src=("liveapi_readme",), extra_zh="", extra_en=""):
    add("+" + n, zh, dzh, "cvar_liveapi", status, tier, list(src), value=value,
        note=(LIVE_NOTE_ZH if status == "official" else "") + extra_zh,
        name_en=en, desc_en=den, note_en=(LIVE_NOTE_EN if status == "official" else "") + extra_en, confidence="high" if status == "official" else "low")
live("cl_liveapi_enabled", "启用 LiveAPI", "Enable LiveAPI", "开启 LiveAPI 功能（官方说明：只能通过启动参数开启）。",
     "Turns LiveAPI on (per Respawn, it can only be activated with this launch option).", ONOFF(0, 1))
live("cl_liveapi_ws_servers", "WebSocket 服务器地址", "WebSocket server addresses",
     "游戏要连接的 WebSocket 服务器，多个用英文逗号隔开，格式必须是 ws://地址:端口。",
     "WebSocket servers the game connects to; comma-separated, in the form ws://host:port.",
     {"kind": "string", "default": "", "examples": ["ws://127.0.0.1:7777"], "quote": True},
     extra_zh=" 官方示例：+cl_liveapi_enabled 1 +cl_liveapi_ws_servers \"ws://127.0.0.1:7777\"。使用 wss:// 时端口必须是 443。",
     extra_en=" Official example: +cl_liveapi_enabled 1 +cl_liveapi_ws_servers \"ws://127.0.0.1:7777\". wss:// must use port 443.")
live("cl_liveapi_use_protobuf", "使用 Protobuf 格式", "Use Protobuf", "用 Protobuf 作为数据格式，设为 0 则用 JSON。",
     "Use protobuf for serialization; 0 = JSON.", ONOFF(1))
live("cl_liveapi_pretty_print_log", "JSON 美化输出", "Pretty-print JSON", "让 JSON 输出更易读。", "Makes JSON output more human-readable.", ONOFF(0))
live("cl_liveapi_allow_requests", "允许接收请求", "Allow requests", "允许处理和执行收到的请求（比如切换观战视角）。",
     "Allow processing and running incoming requests (e.g. changing the spectator camera).", ONOFF(1))
live("cl_liveapi_ws_keepalive", "心跳间隔", "Keep-alive interval", "向已连接的服务器发送 Pong 的间隔（秒）。",
     "Interval for sending Pong to connected servers (seconds).", {"kind": "int", "min": 1, "max": 3600, "default": 30, "unit": "s"})
live("cl_liveapi_ws_retry_count", "重连次数", "Retry count", "连接失败时重试的次数，超过后标记为不可用。",
     "How many times to retry before marking the connection unavailable.", {"kind": "int", "min": 0, "max": 1000, "default": 5})
live("cl_liveapi_ws_retry_time", "重连间隔", "Retry interval", "两次重连之间的间隔（秒）。", "Time between retries (seconds).",
     {"kind": "int", "min": 1, "max": 3600, "default": 30, "unit": "s"})
live("cl_liveapi_ws_timeout", "连接超时", "Connection timeout", "WebSocket 连接超时（秒）。", "WebSocket connection timeout (seconds).",
     {"kind": "int", "min": 1, "max": 86400, "default": 300, "unit": "s"})
live("cl_liveapi_ws_lax_ssl", "宽松 SSL 校验", "Lax SSL", "对 wss 连接跳过证书校验，允许自签名证书。",
     "Skip certificate validation for wss connections; allows self-signed certificates.", ONOFF(1),
     extra_zh=" 官方提醒：在不可信的网络上应关闭，并配合预共享密钥使用。", extra_en=" Respawn advises turning it off on untrusted networks and using a pre-shared key.")
live("cl_liveapi_ws_event_delay", "事件广播延迟", "Event broadcast delay", "向所有连接广播事件前的延迟（秒）。",
     "Delay before broadcasting an event to all connections (seconds).", {"kind": "number", "min": 0, "max": 3600, "examples": [0, 30, 60], "unit": "s"},
     extra_zh=" 赛事直播常用来做延迟，防止“看直播报点”。", extra_en=" Tournaments use it as a broadcast delay.")
live("cl_liveapi_requests_psk", "请求预共享密钥", "Request pre-shared key", "设置后，密钥不匹配的请求会被拒绝。",
     "When set, requests with a non-matching key are rejected.", {"kind": "string", "default": "", "examples": []},
     extra_zh=" 这个值会以明文写在启动项里，别用重要密码。", extra_en=" It is stored in plain text in your launch options; don't reuse an important password.")
live("cl_liveapi_requests_psk_tries", "密钥错误允许次数", "Wrong-key attempts", "密钥错误多少次后断开连接（最少 10 次）。",
     "Wrong-key attempts allowed before the connection is dropped (minimum 10).", {"kind": "int", "min": 10, "max": 1000, "default": 10})
live("cl_liveapi_session_name", "会话名称", "Session name", "在 WebSocket 连接中用来识别这个客户端的名字。",
     "Name used to identify this client in WebSocket connections.", {"kind": "string", "default": "", "examples": []})
live("cl_liveapi_use_websocket", "使用 WebSocket", "Use WebSocket", "使用 WebSocket 客户端连接服务器（官方示例 config.json 里的选项）。",
     "Use the WebSocket client to connect to servers (an option in Respawn's sample config.json).", ONOFF(1), tier="expert", status="community_working",
     extra_zh="readme 的参数列表里没写，只出现在官方示例 config.json 里。", extra_en="Not in the readme's option list; only in the official sample config.json.")
for n, zh, en in [("cl_liveapi_config_file", "LiveAPI 配置文件名", "LiveAPI config file name"), ("cl_liveapi_dir", "LiveAPI 目录", "LiveAPI folder"),
                  ("cl_liveapi_allow_stdout", "输出到标准输出", "Output to stdout"), ("cl_liveapi_spectator_only", "仅观战者启用", "Spectator only"),
                  ("cl_liveapi_write_event_file", "写入事件文件（旧）", "Write event file (old)")]:
    extra_zh = "程序里存在，但官方 readme 没有说明。" + (" 官方说旧的 JSON 文件方式已弃用，以后可能失效。" if "write_event" in n else "")
    extra_en = "Exists in the binary but isn't in the official readme." + (" Respawn says the old JSON file stream is deprecated." if "write_event" in n else "")
    live(n, zh, en, zh + "。", en + ".", {"kind": "string", "default": "", "examples": []}, tier="expert", status="untested",
         src=() if "write_event" in n else ("note_binary_2026",), extra_zh=extra_zh, extra_en=extra_en)
for n in ["cl_liveapi_skipservermessage", "cl_liveapi_stdout_prefix_filter"]:
    live(n, n, n, "LiveAPI 内部参数，用途没有说明。", "Internal LiveAPI option; purpose undocumented.",
         {"kind": "string", "default": "", "examples": []}, tier="hidden", status="untested", src=(),
         extra_zh="程序里存在，官方没有说明。", extra_en="Exists in the binary; not documented.")

# ═════════════ 用 S30 客户端程序（2026-09-16 构建）静态扫描结果修正 ═════════════
STR_FILE = sys.argv[2]
BIN = set(l.rstrip("\n") for l in open(STR_FILE, errors="replace"))
STEAM = set(l.rstrip("\n") for l in open(sys.argv[3], errors="replace"))
SCAN_SRC = "r5r_s30_binary_scan"
SCAN_STEAM = "steam_binary_scan"
SOURCES.append({"id": SCAN_SRC, "type": "binary_analysis", "publisher": "本项目（只读静态扫描，未运行游戏）",
    "title": "R5R S30 客户端中的 r5apex_dx12.exe 字符串扫描（构建 R5pc_r5-301_J28_CL11570498，2026-09-16）",
    "url": None, "date": "2026-11-30"})

SOURCES.append({"id": SCAN_STEAM, "type": "binary_analysis", "publisher": "本项目（只读复制后静态扫描，未启动游戏、未修改文件）",
    "title": "Steam 正式版 r5apex_dx12.exe 字符串扫描（构建 R5pc_r5-310_J40_CL11775409，v3.0.2.40，2026-11-18）",
    "url": None, "date": "2026-11-30"})

def find(flag):
    for o in opts:
        if o["flag"] == flag:
            return o
    raise KeyError(flag)

def upd(flag, **kw):
    o = find(flag)
    for k, v in kw.items():
        if k == "note_add":
            o["notes_zh"] = ((o["notes_zh"] or "") + " " + v).strip()
        elif k == "risk":
            o["risk"] = v
        else:
            o[k] = v
    if SCAN_SRC not in o["sources"]:
        o["sources"].append(SCAN_SRC)

ABSENT = "Steam 正式版程序（2026-11-18 构建）和 R5R S30 客户端程序（2026-09-16 构建）里都找不到这个参数名，基本可以确定游戏不读它。"
upd("-EOS_FORCE_ANTICHEATCLIENTNULL", status="removed",
    note_add="2026-09 的 S30 程序里还有，2026-11-18 的 Steam 正式版里已经没有了（PC 版改用 EA Javelin 之后）。")
upd("+lobby_max_fps", status="community_working", confidence="medium",
    note_add="正式版程序里确认存在 lobby_max_fps 这个变量，所以参数名是对的；具体效果仍只有社区说法。")
upd("-width", aliases=[], note_add="正式版程序里确认有 -width。-w 只有两个字符，程序里到处都是这种碎片，扫描无法判断它是不是参数，所以用 -width 最稳。")
upd("-height", aliases=[], note_add="正式版程序里确认有 -height。-h 同理无法判断，用 -height 最稳。")
upd("-windowed", aliases=["-window", "-sw"], note_add="正式版程序里 -windowed、-window、-sw 三种写法都存在。")
upd("-novid", aliases=[], status="community_working", confidence="medium",
    note_add="正式版程序里确认有 -novid（没有 -novideo）。")
upd("-refresh", status="no_effect", category="legacy", ui_tier="hidden", aliases=["-freq"], confidence="high",
    note_add=ABSENT + " -freq 也找不到。请用游戏内的刷新率设置。")
upd("-forcenovsync", status="no_effect", category="legacy", ui_tier="hidden", confidence="high",
    note_add=ABSENT + " 请用游戏内的垂直同步设置。")
upd("+m_rawinput", status="no_effect", category="legacy", ui_tier="hidden", confidence="high",
    note_add="正式版程序里没有 m_rawinput 这个变量（Apex 本身就用原始输入）。")
upd("-preload", status="no_effect", category="legacy", ui_tier="hidden", confidence="high",
    note_add=ABSENT + " cl_forcepreload / sv_forcepreload 变量也都不存在。")
upd("-threads", confidence="high", note_add=ABSENT)
upd("-dxlevel", confidence="high", note_add=ABSENT)
upd("-console", status="no_effect", confidence="high", note_add=ABSENT)
upd("-heapsize", confidence="high", note_add=ABSENT)
upd("-condebug", status="no_effect", category="legacy", note_add=ABSENT)
upd("-autoconfig", note_add="正式版程序里确认存在。")
upd("-nocrashdialog", note_add="正式版程序里确认存在。")
upd("-high", note_add="正式版程序里确认存在（另有 -low）。")
upd("-dev", note_add="正式版程序里确认存在。")
upd("+exec", note_add="正式版程序里确认存在 exec 命令。")
upd("+cl_showfps", note_add="正式版程序里确认存在 cl_showfps 和 cl_showfps_altframetime。")
upd("+fps_max", note_add="正式版程序里确认存在，旁边还有 fps_max_vsync、fps_max_use_refresh、fps_absolute_max 等相关变量。")
upd("+gfx_nvnUseLowLatency", note_add="正式版程序里这个变量名确实存在，但 NVN 是 Switch 的图形接口，PC 版大概率不起作用（推断）。")
upd("+twitch_prime_linked1", confidence="high", note_add="正式版程序里没有 twitch_prime_linked 相关变量。")
for f in ["-eac_launcher_settings", "-anticheat_settings", "-d3d11"]:
    upd(f, note_add=ABSENT)

add("+miles_language", "语音语言", "单独切换游戏语音（角色台词）的语言，不影响文字语言。",
    "audio", "untested", "basic", [SCAN_SRC],
    value={"kind": "enum", "choices": [
        {"value": "english", "label_zh": "英语"}, {"value": "mandarin", "label_zh": "普通话"},
        {"value": "japanese", "label_zh": "日语"}, {"value": "korean", "label_zh": "韩语"},
        {"value": "french", "label_zh": "法语"}, {"value": "german", "label_zh": "德语"},
        {"value": "italian", "label_zh": "意大利语"}, {"value": "polish", "label_zh": "波兰语"},
        {"value": "russian", "label_zh": "俄语"}, {"value": "spanish", "label_zh": "西班牙语"}]},
    confidence="medium",
    note="正式版程序里不仅有这个变量，还直接写着它的可选值列表（上面 10 种）。社区里常用来“文字中文、语音英文/日文”，但这次没有找到书面资料核实，选 UI 默认值时先用 english / mandarin。改错了可能导致没有语音，删掉参数即可恢复。")
add("-low", "低进程优先级", "让 Windows 以“低”优先级运行游戏进程（和 -high 相反）。",
    "cpu", "untested", "expert", [SCAN_SRC], group="priority",
    note="正式版程序里存在。正常玩家用不到，可能降低帧数。")
upd("-high", exclusive_group="priority")
add("-startwindowed", "窗口化启动", "以窗口模式启动（可能只影响首次启动的窗口状态）。",
    "display", "untested", "expert", [SCAN_SRC], group="display_mode",
    note="正式版程序里存在，具体和 -windowed 有什么区别没有资料（推断用途来自名称）。")
add("-safe", "安全模式", "名称推断：以安全的默认显示设置启动，用于设置错误导致黑屏时。",
    "display", "untested", "expert", [SCAN_SRC], confidence="low",
    note="正式版程序里存在，用途只是按名称推断，没有资料。")
add("-noupnp", "关闭 UPnP", "启动时不使用 UPnP 端口映射。",
    "network", "untested", "expert", [SCAN_SRC], confidence="low",
    note="正式版程序里存在，用途按名称推断。")
add("-stablePowerState", "GPU 稳定功耗状态", "D3D12 的“稳定功耗状态”，把显卡锁在基础频率，用于性能分析。",
    "render_internal", "untested", "hidden", [SCAN_SRC], risk="medium",
    risk_note="按 D3D12 同名功能推断：会把显卡频率锁低，帧数会明显下降。不要提供。")
add("-singlethreaded", "单线程模式", "强制单线程运行。",
    "cpu", "untested", "hidden", [SCAN_SRC], risk="medium",
    risk_note="会严重降低性能，只用于调试。")
add("-dev_telemetry_disabled", "关闭开发遥测", "关闭开发版遥测上报（名称推断）。",
    "devtools", "untested", "hidden", [SCAN_SRC], confidence="low",
    note="正式版程序里存在，但很可能只对开发版有效。不建议提供，以免被误解为“关闭数据上报”。")
add("+fps_max_use_refresh", "帧率上限跟随刷新率", "名称推断：让帧率上限跟随显示器刷新率。",
    "fps", "untested", "expert", [SCAN_SRC], value={"kind": "enum", "choices": [{"value": 0, "label_zh": "关"}, {"value": 1, "label_zh": "开"}]},
    confidence="low", note="正式版程序里存在，旁边紧挨着字符串 300.0（可能是某个帧率默认值，未确认）。")
add("+mat_queue_mode", "多线程渲染模式（旧 Source）", "旧 Source 引擎的多线程渲染开关，常被老指南推荐。",
    "legacy", "no_effect", "hidden", [SCAN_SRC], confidence="high",
    value={"kind": "int", "examples": [2]}, note="正式版程序里没有这个变量。")
cvar("hud_setting_minimapRotate", "cvar_hud", "小地图跟随视角旋转。", tier="advanced",
     extra="Steam 指南里提到过；正式版程序里存在。游戏设置里也有对应选项。")
cvar("mat_screen_blur_enabled", "cvar_hud", "界面背景模糊（关掉后 HUD 背景更透明）。", tier="advanced",
     extra="Steam 指南里提到过；正式版程序里存在。")
cvar("mat_letterbox_aspect_goal", "cvar_hud", "黑边目标宽高比（拉伸屏玩家常调）。",
     extra="GhostCFG 提到过；正式版程序里存在。")
cvar("r_lod_switch_scale", "cvar_perf", "模型细节等级切换距离倍率。",
     extra="Steam 指南警告设成 0 画面会“变成我的世界”。正式版程序里存在。")
SOURCES.append({"id": "mousesens_fov", "type": "community", "publisher": "mouse-sensitivity.com 论坛（DPI Wizard 等）",
    "title": "Apex 110 FOV multiplier 1.55 vs 1.571429 / cl_fovScale does not match the FOV",
    "url": "https://mouse-sensitivity.com/forums/topic/6892-apex-110-fov-multiplier-155-vs-1571429", "date": "2019–2020"})
SOURCES.append({"id": "mousesens_fov2", "type": "community", "publisher": "mouse-sensitivity.com 论坛",
    "title": "Possible bug: Apex Legends cl_fovScale does not match the FOV the calculator says it will give",
    "url": "https://mouse-sensitivity.com/forums/topic/7334-possible-bug-apex-legends-cl_fovscale-does-not-match-the-fov-the-calculator-says-it-will-give", "date": "2020-12"})
SOURCES.append({"id": "ea_forum_fov", "type": "community", "publisher": "EA 论坛（志愿者回复）",
    "title": "FOV steam", "url": "https://forums.ea.com/discussions/apex-legends-general-discussion-en/fov-steam/13329987", "date": "未标注"})

def fov_scale(f):
    return round((11 * f + 30) / 800, 5)

FOV_PRESETS = [(f, fov_scale(f)) for f in (90, 100, 104, 106, 110, 115, 120)]
add("+cl_fovScale", "视野缩放（FOV）", "设置视野。游戏内 FOV 滑条（70–110）背后就是这个变量，用启动项还能设到 110 以上，比如常见的 120。",
    "display", "community_working", "advanced", ["note_binary_2026", "mousesens_fov", "mousesens_fov2", "ea_forum_fov"],
    value={"kind": "number", "min": 1.0, "max": 1.75, "examples": [],
           "presets": [{"value": v, "label_zh": "%d FOV" % f, "label_en": "%d FOV" % f} for f, v in FOV_PRESETS]
                      + [{"value": 1.7, "label_zh": "常说的 120（约 121）", "label_en": "the common \"120\" (≈121)"}],
           "fov_formula": {"a": 11, "b": 30, "c": 800}},
    confidence="medium",
    note="换算公式（社区实测，非官方）：cl_fovScale = (11 × FOV + 30) ÷ 800，也就是 70 FOV = 1.0，每加 1 FOV 加 0.01375，游戏里 110 = 1.55。"
         "社区常说 1.7 = 120，按公式 1.7 约等于 121，120 精确是 1.6875。110 以上超出了游戏内滑条，部分玩家反映改了游戏内 FOV 设置后会被重置，"
         "EA 论坛的志愿者也不建议超出滑条范围；有人认为超过 1.55 不再生效，社区说法不一。游戏内显示的 FOV 是 4:3 的水平视野，和 16:9 的实际视野不同。",
    name_en="FOV scale (field of view)",
    desc_en="Sets the field of view. It's the variable behind the in-game FOV slider (70–110); as a launch option it can go past 110, e.g. the popular 120.",
    note_en="Conversion (community-measured, not official): cl_fovScale = (11 × FOV + 30) ÷ 800, i.e. 70 FOV = 1.0, +0.01375 per FOV, in-game 110 = 1.55. "
            "The community says 1.7 = 120; by the formula 1.7 is about 121 and exactly 120 is 1.6875. Above 110 is beyond the in-game slider: some players report it resets "
            "when the in-game FOV setting is changed, an EA forum volunteer advises against it, and some say nothing above 1.55 takes effect; reports differ. "
            "The in-game FOV number is 4:3 horizontal FOV, not your actual 16:9 FOV.")
SOURCES.append({"id": "gamersdecide", "type": "community", "publisher": "GamersDecide",
    "title": "[Top 25] Apex Legends Best Launch Options That Give You An Advantage",
    "url": "https://gamersdecide.com/articles/apex-legends-best-launch-options", "date": "2023-05-28"})
SOURCES.append({"id": "ea_forum_reticle_bug", "type": "community", "publisher": "EA 论坛（玩家 bug 报告）",
    "title": "Reticle changes to black every launch",
    "url": "https://forums.ea.com/idea/apex-legends-bug-reports-en/reticle-changes-to-black-every-launch/11875084", "date": "约 2025"})
add("+reticle_color", "准星颜色", "设置准星颜色，写法是 +reticle_color \"R G B\"（红 绿 蓝三个数，用空格隔开）。",
    "display", "untested", "advanced", ["gamersdecide", "ea_forum_reticle_bug"],
    value={"kind": "string", "quote": True, "pattern": "^-?\\d+ -?\\d+ -?\\d+$", "examples": [],
           "presets": [
               {"value": "-255 255 1255", "label_zh": "霓虹蓝", "label_en": "Neon blue"},
               {"value": "-255 1255 107", "label_zh": "荧光绿", "label_en": "Lime green"},
               {"value": "255 0 0", "label_zh": "红色", "label_en": "Red"},
               {"value": "255 255 0", "label_zh": "黄色", "label_en": "Yellow"},
               {"value": "255 255 255", "label_zh": "白色", "label_en": "White"}]},
    confidence="low",
    note="游戏程序里确认有 reticle_color 这个变量。超出 0–255 的写法（如 -255、1255）是社区用来让颜色更“亮”的技巧，出自 GamersDecide（2023-05），没有找到实测对比。"
         "EA 论坛有玩家报告过准星颜色每次启动被重置的 bug，启动项写入的值也可能被游戏设置覆盖。另见下面的 +reticle。",
    name_en="Reticle color",
    desc_en="Sets the reticle (crosshair) color as +reticle_color \"R G B\" (red, green and blue separated by spaces).",
    note_en="reticle_color is confirmed in the game binary. Values outside 0–255 (like -255 or 1255) are a community trick to make the color 'brighter', from GamersDecide (2023-05); no tested comparison found. "
            "EA forum players have reported a bug where the reticle color resets on every launch, and the game settings may override the launch-option value. See also +reticle below.")

# ── 2026-12-02：游戏设置文件（settings.cfg / videoconfig.txt）里常见、Steam 正式版程序里确认存在的变量 ──
SET_ZH = "游戏设置文件（settings.cfg / videoconfig.txt）里的同名项，Steam 正式版程序里确认存在。启动项只在启动时设一次，之后游戏内设置和设置文件可能把它改回去；效果没有实测。"
SET_EN = ("Same name as an entry in the game's settings files (settings.cfg / videoconfig.txt); confirmed in the Steam binary. "
          "A launch option only sets it once at startup, and the in-game settings or settings files may change it back; effect not tested.")
OFFON = lambda: {"kind": "enum", "choices": [{"value": 0, "label_zh": "关", "label_en": "Off"}, {"value": 1, "label_zh": "开", "label_en": "On"}]}
def num(lo=None, hi=None, ex=()):
    v = {"kind": "number", "examples": list(ex)}
    if lo is not None: v["min"], v["max"] = lo, hi
    return v
def sv(name, cat, zh, desc_zh, en, desc_en, value, tier="advanced", nz="", ne=""):
    add("+" + name, zh, desc_zh, cat, "untested", tier, ["steam_binary_scan"], value=value, confidence="low",
        note=SET_ZH + (" " + nz if nz else ""), name_en=en, desc_en=desc_en, note_en=SET_EN + (" " + ne if ne else ""))

# 声音
sv("sound_volume", "cvar_audio", "总音量", "游戏总音量，0 到 1。", "Master volume", "Master game volume, 0 to 1.", num(0, 1, [0.5, 1]))
sv("sound_volume_music_game", "cvar_audio", "游戏内音乐音量", "对局中的音乐音量，0 到 1。", "In-game music volume", "Music volume during matches, 0 to 1.", num(0, 1, [0, 0.5]))
sv("sound_volume_dialogue", "cvar_audio", "语音台词音量", "角色台词音量，0 到 1。", "Dialogue volume", "Character dialogue volume, 0 to 1.", num(0, 1, [0.5, 1]))
sv("sound_volume_sfx", "cvar_audio", "音效音量", "音效音量，0 到 1。", "Sound effects volume", "Sound effects volume, 0 to 1.", num(0, 1, [0.5, 1]))
sv("sound_without_focus", "cvar_audio", "切出游戏时继续播放声音", "窗口失去焦点（切到别的程序）时是否继续播放声音。", "Play sound in background", "Whether sound keeps playing when the game window loses focus.", OFFON())
# 鼠标 / 手柄
sv("mouse_sensitivity", "cvar_input", "鼠标灵敏度", "鼠标灵敏度（对应游戏内的鼠标灵敏度滑条）。", "Mouse sensitivity", "Mouse sensitivity (the in-game mouse sensitivity slider).", num(0.1, 20, [1, 1.5, 2, 3]))
sv("m_acceleration", "cvar_input", "鼠标加速", "鼠标加速开关，大多数玩家建议关闭。", "Mouse acceleration", "Mouse acceleration on/off; most players keep it off.", OFFON())
sv("mouse_use_per_scope_sensitivity_scalars", "cvar_input", "按倍镜单独设置灵敏度", "开启后每种倍镜可以用下面的倍率单独调灵敏度。", "Per-scope ADS sensitivity", "When on, each optic uses its own sensitivity multiplier (below).", OFFON())
for i, (zh, en) in enumerate([("1 倍", "1x"), ("2 倍", "2x"), ("3 倍", "3x"), ("4 倍", "4x"), ("6 倍", "6x"), ("8 倍", "8x"), ("10 倍", "10x"), ("其他", "other")]):
    sv("mouse_zoomed_sensitivity_scalar_%d" % i, "cvar_input", "开镜灵敏度倍率 %d" % i, "第 %d 档开镜灵敏度倍率（按 0 到 7 的顺序对应游戏内的倍镜列表，社区一般认为 0 是 1 倍镜）。" % i,
       "ADS sensitivity multiplier %d" % i, "ADS sensitivity multiplier slot %d (slots 0–7 follow the in-game optic list; the community usually treats 0 as 1x)." % i,
       num(0.1, 5, [1]), tier="expert", nz="需要先开启“按倍镜单独设置灵敏度”。槽位和倍镜的对应关系没有官方说明。", ne="Requires per-scope ADS sensitivity to be on. The slot-to-optic mapping isn't documented.")
sv("gamepad_aim_speed", "cvar_input", "手柄瞄准速度", "手柄视角转动速度档位（对应游戏内的瞄准灵敏度）。", "Controller look sensitivity", "Controller look-sensitivity level (the in-game look sensitivity).", num(0, 7, [3, 4]))
# 界面
sv("colorblind_mode", "cvar_hud", "色盲模式", "色盲辅助模式。", "Colorblind mode", "Colorblind assist mode.",
   {"kind": "enum", "choices": [{"value": 0, "label_zh": "关", "label_en": "Off"}, {"value": 1, "label_zh": "红色盲", "label_en": "Protanopia"},
                                {"value": 2, "label_zh": "绿色盲", "label_en": "Deuteranopia"}, {"value": 3, "label_zh": "蓝色盲", "label_en": "Tritanopia"}]},
   nz="数值和模式的对应按游戏内选项顺序推断。", ne="Value-to-mode mapping inferred from the in-game option order.")
sv("hud_setting_damageIndicatorStyle", "cvar_hud", "伤害数字样式", "命中时伤害数字的显示样式（对应游戏内“伤害数字”选项）。", "Damage number style", "How hit damage numbers are shown (the in-game Damage Numbers option).", num(0, 3, [0, 1, 2]),
   nz="各数值对应哪种样式没有资料。", ne="Which value maps to which style is undocumented.")
sv("hud_setting_showTips", "cvar_hud", "显示按键提示", "是否显示界面上的按键 / 操作提示。", "Show button hints", "Whether on-screen button / action hints are shown.", OFFON())
sv("hud_setting_pingAlpha", "cvar_hud", "标记透明度", "队友标记（ping）的不透明度，0 到 1。", "Ping opacity", "Opacity of team pings, 0 to 1.", num(0, 1, [0.5, 1]))
sv("hud_setting_showMeter", "cvar_hud", "显示测距", "是否显示瞄准点距离（米）。", "Show range meter", "Whether the distance (meters) to your aim point is shown.", OFFON())
sv("hud_setting_showLevelUp", "cvar_hud", "显示升级提示", "是否显示升级提示。", "Show level-up notices", "Whether level-up notices are shown.", OFFON())
sv("hud_setting_compactOverHeadNames", "cvar_hud", "紧凑的头顶名字", "队友头顶名字用紧凑样式。", "Compact overhead names", "Use the compact style for teammates' overhead names.", OFFON())
sv("hud_setting_streamerMode", "cvar_hud", "主播模式", "隐藏玩家名等信息的主播模式（具体档位按名称推断）。", "Streamer mode", "Streamer mode that hides player names and similar (levels inferred from the name).", num(0, 2, [0, 1]))
sv("hud_setting_accessibleChat", "cvar_hud", "无障碍聊天", "语音转文字 / 文字转语音相关的无障碍聊天选项。", "Accessible chat", "Accessibility chat option (speech-to-text / text-to-speech).", num(0, 3, [0]))
sv("hud_setting_adsDof", "cvar_hud", "开镜景深模糊", "开镜时背景是否模糊。", "ADS depth of field", "Whether the background blurs while aiming down sights.", OFFON())
sv("player_setting_damage_closes_deathbox_menu", "cvar_hud", "受伤时关闭死亡箱菜单", "搜死亡箱时被打是否自动关掉菜单。", "Close deathbox menu on damage", "Whether taking damage closes the deathbox menu.", OFFON())
# 性能 / 画质（对应游戏内图形设置，一般放在 videoconfig.txt 里）
for name, zh, en, dzh, den, val in [
    ("fps_max_vsync", "开垂直同步时的帧数上限", "FPS cap with V-Sync", "开启垂直同步时的帧数上限。", "Frame-rate cap used when V-Sync is on.", num()),
    ("fps_absolute_max", "帧数绝对上限", "Absolute FPS max", "引擎允许的最高帧数（名称推断）。", "Highest frame rate the engine allows (inferred from the name).", num()),
    ("dvs_enable", "动态分辨率", "Dynamic resolution", "自适应分辨率（对应游戏内“自适应分辨率 FPS 目标”）。", "Adaptive resolution (the in-game Adaptive Resolution FPS Target).", OFFON()),
    ("dvs_gpuframetime_min", "动态分辨率帧时间下限", "Dynamic res frame-time min", "动态分辨率的 GPU 帧时间下限（微秒）。", "Dynamic resolution GPU frame-time minimum (microseconds).", num()),
    ("dvs_gpuframetime_max", "动态分辨率帧时间上限", "Dynamic res frame-time max", "动态分辨率的 GPU 帧时间上限（微秒）。", "Dynamic resolution GPU frame-time maximum (microseconds).", num()),
    ("stream_memory", "纹理流式预算", "Texture streaming budget", "纹理流式加载的显存预算（KB，对应游戏内“纹理流式预算”）。", "VRAM budget for texture streaming (KB; the in-game Texture Streaming Budget).", num(0, None, [0])),
    ("csm_enabled", "太阳阴影", "Sun shadows", "是否开启太阳（级联）阴影。", "Sun (cascaded) shadows on/off.", OFFON()),
    ("csm_coverage", "太阳阴影范围", "Sun shadow coverage", "太阳阴影覆盖范围（对应游戏内“太阳阴影范围”）。", "Sun shadow coverage (the in-game Sun Shadow Coverage).", num(0, 2, [1])),
    ("csm_cascade_res", "太阳阴影精度", "Sun shadow detail", "太阳阴影分辨率。", "Sun shadow resolution.", num(0, None, [512, 1024])),
    ("shadow_enable", "动态阴影", "Dynamic shadows", "是否开启动态阴影。", "Dynamic shadows on/off.", OFFON()),
    ("shadow_depth_dimen_min", "点光源阴影精度下限", "Spot shadow detail min", "动态点光源阴影的最小分辨率。", "Minimum resolution for dynamic spot shadows.", num()),
    ("shadow_depth_upres_factor_max", "点光源阴影精度倍率", "Spot shadow upres factor", "动态点光源阴影的最大放大倍率。", "Maximum upres factor for dynamic spot shadows.", num()),
    ("shadow_maxdynamic", "动态阴影数量", "Max dynamic shadows", "同时显示的动态阴影数量上限。", "Maximum number of dynamic shadows.", num()),
    ("ssao_enabled", "环境光遮蔽", "Ambient occlusion", "环境光遮蔽（SSAO）开关。", "Ambient occlusion (SSAO) on/off.", OFFON()),
    ("particle_cpu_level", "特效细节", "Effects detail", "粒子特效细节等级（对应游戏内“特效细节”）。", "Particle effects detail level (the in-game Effects Detail).", num(0, 2, [0, 1, 2])),
    ("noise_filter_scale", "噪点过滤", "Noise filter", "画面噪点过滤强度。", "Image noise filter strength.", num()),
    ("mat_global_lighting", "全局光照", "Global lighting", "全局光照开关（名称推断）。", "Global lighting on/off (inferred from the name).", OFFON()),
    ("mat_mip_linear", "纹理过滤（Mip 线性）", "Mip linear filtering", "Mip 贴图线性过滤开关。", "Linear mipmap filtering on/off.", OFFON()),
]:
    sv(name, "cvar_perf", zh, dzh, en, den, val, tier="expert",
       nz="对应游戏内图形设置，建议直接在游戏里改。", ne="Matches an in-game graphics setting; changing it in game is recommended.")

# 会改变可见度 / 听声辨位的变量：程序里有，但属于作弊性质，正式服一般锁定。只用于导入时提醒。
for name, zh, en in [("mat_fullbright", "全亮模式", "Fullbright"), ("fog_enable", "雾效开关", "Fog toggle"),
                     ("r_drawparticles", "绘制粒子", "Draw particles"), ("r_dynamic", "动态光照", "Dynamic lighting"),
                     ("mat_picmip", "纹理降级", "Texture mip bias"), ("miles_occlusion", "声音遮挡", "Sound occlusion"),
                     ("miles_occlusion_force", "强制声音遮挡", "Force sound occlusion")]:
    add("+" + name, zh, "改变画面可见度或声音遮挡的变量。", "cvar_perf", "untested", "hidden", ["steam_binary_scan"],
        value={"kind": "number"}, risk="high", confidence="low",
        risk_note="会影响可见度或听声辨位，属于作弊性质的改动。正式服通常锁定这类变量，强行修改可能被反作弊标记。不要使用。",
        note="Steam 正式版程序里存在。App 不提供勾选，只在导入时提醒删除。",
        name_en=en, desc_en="Changes visibility or sound occlusion.",
        note_en="Exists in the Steam binary. Not selectable; the importer only warns you to remove it.")
    find("+" + name)["risk"]["note_en"] = ("Affects visibility or sound positioning, which counts as cheating. Retail servers usually lock these; "
                                           "forcing them may get flagged by anti-cheat. Don't use.")
SOURCES.append({"id": "user_report_reticle", "type": "community", "publisher": "本项目作者实测反馈",
    "title": "+reticle 2147483648 启动后准星有变化（未记录具体效果）", "url": None, "date": "2026-12-02"})
add("+reticle", "准星（reticle）", "社区流传的准星启动项，常见写法是 +reticle 2147483648。",
    "display", "disputed", "advanced", ["user_report_reticle", "ea_forum_reticle_bug", "steam_binary_scan"],
    value={"kind": "int", "examples": [2147483648]}, confidence="low",
    note="没有找到任何公开资料说明它的作用，但实测启动后准星确实有变化。奇怪的是，Steam 正式版程序里搜不到 reticle 这个单独的变量名（只有 reticle_color），"
         "所以生效的原理不明，可能是游戏把它匹配到了别的变量。2147483648 正好是 2 的 31 次方，EA 论坛有玩家报告准星颜色被重置成 -2147483648 的 bug，可能有关。"
         "效果和副作用都没有验证，不想要了删掉即可恢复。",
    name_en="Reticle", desc_en="A community reticle launch option, usually written as +reticle 2147483648.",
    note_en="No public documentation of what it does, but in testing the reticle does change after launch. Oddly, the Steam binary has no standalone variable named reticle "
            "(only reticle_color), so why it works is unknown; the game may match it to another variable. 2147483648 is exactly 2^31, and EA forum players have reported "
            "a bug where the reticle color resets to -2147483648, which may be related. Effect and side effects are unverified; remove it to go back.")
upd("+cl_showpos", status="community_working", confidence="medium")
for o in opts:
    if o["category"].startswith("cvar") and SCAN_SRC not in o["sources"] and o["flag"][1:] in BIN:
        o["sources"].append(SCAN_SRC)

# 程序里有、但上面没单独整理的启动开关：全部记录为隐藏项，保证“全”
UNCURATED = """-allowdebug -allowstalezip -autoquit -autoreport_and_disableallpopups -cheaptrack_filter_datatype
-cheaptrack_filter_feature -dangerousJustLogAssertsDoNotRunThisByDefault -debugbreak -defaultgamedir
-dev_telemetry_use_staging -dllinfo -doSingleSubmitPerContext -dumpvidmemstats -dvddev -emulate_streaming_install
-exit -exitOnScriptErrors -forceSendTable -force_mp -force_pve -forceallmips -fs_target -game -gameinfo -gen3 -gen4
-hijack -hud_event_handler_typed -ignoreBuildTextFile -localPatchPlaylists -maxplayers -multiple -noPassiveMilesdump
-noSendTable -noasync -nogamedll -norebuildaudio -noshaderapi -playlistFile -playlistPatchFile -playlistfrommap
-quitonservershutdown -random_invariant -reflectionTextureSize -reslistdir -samplesFile -samplesPerMix
-script_debugger_connect_ui -servertime -settingsDir -skipSignIn -slowconsole -slowconsolelogfile -small -startmap
-startstage -steam -steamPartySession -steam_not_use_jwt -steam_use_jwt -sv_benchmark -swapcores -tempcontent
-textmessagedebug -timeload -toconsole -tools -unbuffered_io -useThinclientWatchdog -vguifocus -vguimessages
-vproject -vxconsole -waitfordebugger -waitfordebuggertoattach -writeNetProtoBuild -xboxreslist -algs -filmgrain -vfog""".split()
known = {o["flag"] for o in opts} | {a for o in opts for a in o["aliases"]}
for f in UNCURATED:
    if f in known:
        continue
    add(f, f, "正式版程序里存在的启动开关，没有公开资料说明用途（开发、测试、平台或调试用途居多）。",
        "devtools", "untested", "hidden", [SCAN_SRC], confidence="low",
        note="只证明参数名存在，不知道效果，不建议提供给普通玩家。")

# 每个选项标记：正式版程序里能不能找到这个名字
for o in opts:
    name = o["flag"]
    probe = name if name.startswith("-") else name[1:]
    if name == "+twitch_prime_linked1":
        probe = "twitch_prime_linked"
    if name == "-anticheat_settings":
        probe = "-anticheat_settings"
    o["found_in_s30_binary"] = probe in BIN
    o["found_in_steam_binary"] = probe in STEAM
    if SCAN_STEAM not in o["sources"] and (probe in STEAM or o["status"] in ("no_effect", "removed")) and o["category"] != "not_apex":
        o["sources"].append(SCAN_STEAM)

# 检查 id 唯一
ids = [o["id"] for o in opts]
dups = {i for i in ids if ids.count(i) > 1}
assert not dups, dups
cat_ids = {c for c, _ in CATEGORIES}
src_ids = {s["id"] for s in SOURCES}
for o in opts:
    assert o["category"] in cat_ids, o
    assert o["status"] in STATUS, o
    assert o["ui_tier"] in UI_TIER, o
    for s in o["sources"]:
        assert s in src_ids, (o["flag"], s)

STEAM_SW = sorted(o["flag"] for o in opts if o["flag"].startswith("-") and o["found_in_steam_binary"])
STEAM_COUNT = len(STEAM_SW)

doc = {
    "schema_version": "1.0",
    "game": "Apex Legends",
    "platform": "Steam (Windows PC)",
    "steam_app_id": 1172470,
    "executable": "r5apex_dx12.exe",
    "compiled_at": "2026-11-30",
    "compiled_note_zh": "整理了公开资料，并对游戏程序的只读副本做了字符串扫描。没有启动游戏、没有读取游戏内存、没有修改游戏文件。",
    "context_zh": {
        "renderer": "2025 年起只有 DirectX 12，DX11 已于 2025-03-25 补丁移除，任何 DX11 参数都已失效。",
        "anticheat": "PC 版 2026-09-29 起从 Easy Anti-Cheat 换成 EA Javelin Anticheat（目前不要求 Secure Boot）。所有 EAC 相关参数都已失效。",
        "linux_steam_deck": "2024 年起 Linux / Steam Deck（SteamOS）无法游玩，没有任何启动项能改变这一点。",
        "how_to_apply_steam": "Steam 库 > 右键 Apex Legends > 属性 > 通用 > 启动选项，把参数用空格隔开填进去。",
        "how_to_apply_ea_app": "EA App 库 > Apex 卡片的“…”> 查看属性 > 高级启动选项。",
        "prefix_rule": "- 开头是引擎启动开关；+ 开头是在启动时执行的控制台命令 / 变量（+名称 值）。",
    },
    "status_legend_zh": STATUS,
    "ui_tier_legend_zh": UI_TIER,
    "risk_legend_zh": {
        "low": "最坏情况是没效果，删掉即可恢复",
        "medium": "可能导致卡顿、崩溃、无法匹配等，需要用户知情",
        "high": "与反作弊 / 安全有关，不要在 App 中提供",
    },
    "binary_scan": {
        "what_zh": "把 Steam 正式版的 r5apex_dx12.exe 只读复制出来，用 strings 扫描程序里出现的启动开关和变量名，再和 R5R S30 客户端的程序对照。没有启动游戏，也没有修改或写入 Steam 目录。",
        "build": "Steam 正式版：R5pc_r5-310_J40_CL11775409（v3.0.2.40，2026-11-18，第 31 赛季）",
        "compared_with": "R5R S30 客户端：R5pc_r5-301_J28_CL11570498（v3.0.1.28，2026-09-16）",
        "diff_zh": "两个版本里有意义的启动开关完全一致，唯一的区别是 Steam 正式版删除了 -EOS_FORCE_ANTICHEATCLIENTNULL。",
        "steam_switch_count": STEAM_COUNT,
        "steam_switches": STEAM_SW,
        "caveats_zh": [
            "游戏以后每次更新都可能增删参数，更新后重新扫描一次即可（tools/build_launch_options.py）。",
            "“程序里有这个名字”只说明游戏可能会读它，不代表在正式服有效果，也不代表安全。",
            "“程序里没有这个名字”基本可以确定游戏不读它（-refresh、-forcenovsync、-preload、-threads、-dxlevel 等老指南常见参数都属于这种）。",
            "正式版去掉了所有控制台变量的帮助文字，所以变量的含义只能靠名称和社区资料推断。",
        ],
        "short_flags_note_zh": "-w、-h 这种两个字符的写法在程序里到处都是碎片，扫描无法判断，所以不算“已确认”也不算“不存在”。",
        "key_bind_commands_excluded": "-attack、-forward、-jump、-duck、-zoom 等是按键绑定命令（+attack 的松开动作），不是启动参数，已排除。",
        "claimed_but_absent": ["-refresh", "-freq", "-forcenovsync", "-preload", "-cl_forcepreload", "-threads", "-dxlevel",
                               "-console", "-condebug", "-heapsize", "-novideo", "-language",
                               "-eac_launcher_settings", "-anticheat_settings", "-d3d11", "+r_dx11", "+m_rawinput",
                               "+mat_queue_mode", "+cl_forcepreload", "+sv_forcepreload", "+cl_ragdoll_collide",
                               "+setting_dvs_enable", "+twitch_prime_linked1"],
    },
    "community_sdk_only_flags": {
        "note_zh": "这些参数只存在于 R5R 社区客户端的 client_s30.dll / loader.dll 里，正式 Steam 版没有。App 不要把它们提供给 Steam 版。",
        "flags": [f for f in ["-agentlink", "-d3d12debug", "-d3d12gbv", "-developer", "-devsdk", "-dred", "-hd_textures", "-imgui_theme",
                  "-local_boot", "-local_cheats", "-local_map", "-local_playlist", "-local_tickrate", "-logfiles",
                  "-modsystem_disable", "-noagentlink", "-nopresence", "-offline", "-offlinename", "-plugin_dev",
                  "-plugin_quarantine_reset", "-plugins_unsigned", "-pluginsystem_disable", "-replay", "-replay_seek",
                  "-s30_netdiag", "-s30_nettrace", "-s30_noconsole", "-s30_nodatatables", "-s30_nolevelstep",
                  "-s30_noloc", "-s30_nopreload", "-s30_nores", "-s30_nosettings", "-s30_noweaponkv", "-s30_overlay",
                  "-s30_rpakscripts", "-s30_selftest", "-s30_stock_mod_names", "-s30_stockframetime",
                  "-sdk_allow_discord_overlay", "-sdk_allow_hw_survey", "-sdk_allow_igo", "-sdk_miles_stock",
                  "-world_extent_stock", "-noserverdll", "-showdevmenu", "-wconsole", "-ansicolor", "-fnf",
                  "-sdk_pdef_expand"] if f not in BIN],
    },
    "categories": [{"id": c, "name_zh": n} for c, n in CATEGORIES],
    "options": opts,
    "sources": SOURCES,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)

from collections import Counter
print(len(opts), "options")
print(Counter(o["ui_tier"] for o in opts))
print(Counter(o["status"] for o in opts))
