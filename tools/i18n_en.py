# -*- coding: utf-8 -*-
"""English (and fixed Chinese display-name) layer for apex_launch_options.json.

Usage: python3 -I i18n_en.py <in.json> <out.json>
Adds name_en / description_en / notes_en / risk.note_en / value label_en and legend translations.
Fails loudly if any option is left without English text.
"""
import json, sys

src, dst = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding="utf-8"))

S30 = "Found in the retail game binary."
ABSENT = ("Not found in the retail Steam binary (2026-11-18 build) or the R5R S30 client binary (2026-09-16 build), "
          "so the game almost certainly ignores it.")

# flag: (name_en, description_en, notes_en, risk_note_en)
EN = {
# ── FPS ──
"+fps_max": ("Max FPS", "Caps the in-game frame rate. EA's help page tells players to put +fps_max <frame rate> in Steam's launch options.",
  "EA only says 'enter a frame rate'. 0 = unlimited is a community claim. Sources disagree on the default cap (144 vs. about 300). With G-Sync/FreeSync the community suggests about 3 FPS below your refresh rate. EA warns that a cap your PC can't reach may cause performance issues. An old ProSettings article writes '+fps max' with a space; that is a typo, the underscore is correct. Also in the binary: fps_max_vsync, fps_max_use_refresh, fps_absolute_max.", None),
"+lobby_max_fps": ("Lobby FPS cap", "Caps the frame rate in the lobby and menus (default 60).",
  "apexdb says it appeared in March 2025 patch notes that EA later took down; EA's help page doesn't list it. The variable lobby_max_fps does exist in the retail binary, so the name is right; the effect is community-reported only.", None),
"+cl_showfps": ("Show FPS counter", "Draws a frame-rate (and frame-time) counter on screen.",
  "Not documented by EA. EA's documented way is Settings > Gameplay > Performance Display. Sources use 1 or 4; what each value shows is not officially documented. cl_showfps and cl_showfps_altframetime both exist in the binary.", None),
"+fps_max_use_refresh": ("FPS cap follows refresh rate", "Guessed from the name: makes the FPS cap follow your monitor's refresh rate.",
  "Exists in the retail binary, right next to the string 300.0 (possibly a default FPS value, unconfirmed). Purpose is inferred from the name only.", None),
# ── Display ──
"-fullscreen": ("Force fullscreen (exclusive)", "Starts the game in exclusive fullscreen.",
  "Useful when Windows keeps switching the game to borderless. The in-game Display Mode setting does the same. Alias -full also exists in the binary.", None),
"-windowed": ("Force windowed", "Starts the game in a window.",
  "-windowed, -window and -sw all exist in the retail binary.", None),
"-noborder": ("Borderless window", "Starts the game in a borderless window.",
  "Present in the binary and listed as 'usable by normal players' by a Sept 2026 binary analysis, but no hands-on test found. Usually combined with -windowed.", None),
"-forceborder": ("Force window border", "Forces a window border in windowed mode.", S30, None),
"-width": ("Startup width", "Sets the horizontal resolution at startup.",
  "-width is confirmed in the retail binary. -w is only two characters; such fragments appear everywhere in the binary, so the scan can't tell. Use -width. The in-game resolution setting overrides it.", None),
"-height": ("Startup height", "Sets the vertical resolution at startup.",
  "-height is confirmed in the retail binary. -h can't be verified for the same reason; use -height.", None),
"-adapter": ("GPU adapter index", "Picks which GPU to use on multi-GPU systems (starts at 0).",
  "On laptops it's more reliable to assign the high-performance GPU to r5apex_dx12.exe in Windows Graphics settings.", None),
"-mat_vsync": ("V-Sync at startup", "Sets V-Sync at startup (numeric).", "The in-game V-Sync setting is more reliable.", None),
"-mat_antialias_mode": ("Anti-aliasing mode at startup", "Sets the anti-aliasing mode at startup (numeric).", "No documentation on what each value means.", None),
"-resizing": ("Allow small window", "Lets you resize the window smaller than normal.", S30, None),
"-handheld": ("Handheld profile", "Forces the hardware/config profile for PC handhelds (ROG Ally, Legion Go, etc.).", S30, None),
"-startwindowed": ("Start windowed", "Starts in windowed mode (may only affect the first launch).",
  "Exists in the binary. How it differs from -windowed is undocumented (purpose inferred from the name).", None),
"-safe": ("Safe mode", "Guessed from the name: starts with safe default display settings, e.g. after a bad setting causes a black screen.",
  "Exists in the binary; purpose inferred from the name only.", None),
"-refresh": ("Refresh rate (old)", "Old Source flag to force a monitor refresh rate.",
  "GamerTagZero (Dec 2024) said 'the settings manage this, so it doesn't work'. " + ABSENT + " -freq is missing too. Use the in-game refresh-rate setting.", None),
"-forcenovsync": ("Force V-Sync off (old)", "Old flag to force V-Sync off.",
  "GamerTagZero says the game settings manage this; apexdb notes the in-game V-Sync setting does the same job. " + ABSENT, None),
# ── Startup ──
"-novid": ("Skip intro videos", "Skips the EA / Respawn intro videos at launch.",
  "Several 2026 sources (binary analysis, FpsTweak, GhostCFG) say it works; GamerTagZero (Dec 2024) and a 2021 Steam guide author said it didn't; apexdb mentions a 2019 report of it blocking launch after a patch. -novid is confirmed in the retail binary (-novideo is not). Harmless: worst case it does nothing.", None),
"-dev": ("Developer mode (skips intro)", "Skips the intro and goes straight to the 'click to continue' screen.",
  "-novid is usually enough. The old claim that it fixes crashes on low-end GPUs has no official basis. Confirmed in the binary.",
  "Some players reported random crashes in matches with it (2021); GamerTagZero's author doesn't recommend it."),
"-nomenuvid": ("Disable menu background video", "Doesn't play the menu background video.", S30, None),
"-endgamevid": ("Use EndGameVids list", "Uses the EndGameVids video list (development).", S30, None),
"-recapvid": ("Use RecapVids list", "Uses the RecapVids video list (development).", S30, None),
# ── CPU ──
"-high": ("High process priority", "Asks Windows to run the game at High process priority.",
  "GhostCFG calls it 'harmless, frequently overstated'. Confirmed in the binary (so is -low).",
  "Background apps (voice chat, streaming) may stutter; weaker PCs may become unstable; one report of an update error popping up."),
"-low": ("Low process priority", "Runs the game at Low process priority (opposite of -high).",
  "Exists in the binary. Normal players don't need it; it can lower FPS.", None),
"-no_render_on_input_thread": ("Don't render on the input thread", "Moves rendering off the input thread.",
  "Per patch notes quoted by a player (June 2025): default for CPUs with 8+ cores; can be added manually on fewer cores. The Sept 2026 binary-analysis author warns not to treat it as an 'input lag fix'. The official post (on X) could not be opened to double-check.", None),
"-render_on_input_thread": ("Render on the input thread (turns the above off)", "Restores the old behavior and turns -no_render_on_input_thread off.",
  "Try it if an 8+ core CPU stutters more after that change. Pick one of the two.", None),
"-numworkerthreads": ("Worker thread count", "Forces the number of game worker threads.",
  "The old -threads reportedly does nothing; this is the name that actually exists in the 2026 binary. Measure frame times.",
  "Overrides the game's own scheduling; 1% lows and frame times can get worse."),
"-numreservedcores": ("Reserved cores", "Reserves some cores away from the job system.", None, "Same as above: frame-time stability may drop."),
"-disableECores": ("Don't use E-cores", "On Intel 12th gen+ hybrid CPUs, keeps game threads off efficiency cores.", None, "Same as above."),
"-forcedAffinity": ("Forced CPU affinity", "Forces CPU affinity.", None, "The value format is undocumented; not recommended."),
"-numPSOThreads": ("PSO compile threads", "Worker threads used to create DX12 pipeline states (shaders).", None, "Shader compilation may become uneven and cause stutter."),
"-singlethreaded": ("Single-threaded mode", "Forces single-threaded operation.", S30, "Severely lowers performance; debug only."),
"-threads": ("Thread count (old)", "Old Source thread-count flag.",
  "GamerTagZero: 'does not work since the game controls this'. " + ABSENT + " The 2026 equivalent is -numworkerthreads.", None),
# ── Input ──
"-nojoy": ("Disable controller", "Turns off the gamepad/joystick subsystem.", "For keyboard-and-mouse players only. Don't use it if you play on a controller.", None),
"-gamepad_ignore_local": ("Ignore local gamepads", "Ignores gamepads connected to this PC.", S30, None),
"-nomouse": ("Disable mouse", "Turns off mouse input.", "Not for normal play.", None),
"+m_rawinput": ("Raw mouse input (old)", "Old Source variable for raw mouse input.",
  "Only mentioned by a Steam guide that was taken down. The variable m_rawinput does not exist in the retail binary (Apex already uses raw input).", None),
# ── Audio ──
"-nosound": ("Disable sound", "Turns the sound system off completely.", "Pointless in a competitive game; only for troubleshooting.", None),
"-channels": ("Output channels", "Overrides the number of Miles/XAudio output channels.", S30, None),
"-binkchannels": ("Video audio channels", "Audio channels for Bink videos.", S30, None),
"-rate": ("Audio rate", "Referenced near Miles/XAudio init; not the old Source network rate.", S30, None),
"-milesdump": ("Miles audio dump", "Audio diagnostics.", S30, None),
"-milesrecord": ("Miles audio record", "Audio diagnostics.", S30, None),
"+miles_language": ("Voice language", "Changes only the spoken-voice (character lines) language; on-screen text is unaffected.",
  "The binary contains the variable and its list of allowed values (the 10 above). The community uses it to keep text in one language and voices in another, but no written source was found this time. A wrong value may leave you with no voice lines; remove the option to restore.", None),
# ── Config ──
"+exec": ("Run a config file at launch", "Runs a config file from the cfg folder at launch (usually autoexec.cfg).",
  "Write +exec autoexec without .cfg. Steam path: Steam\\steamapps\\common\\Apex Legends\\cfg\\autoexec.cfg (you may need to create the folder). apexdb says Respawn restricted exec in Feb 2024 (chaining during a match is blocked); GhostCFG (Aug 2026) still recommends it. This app only builds the launch-option text; it never writes to the game folder.", None),
"-autoconfig": ("Reset video settings", "Resets video/performance settings to defaults for the detected hardware; ignores cfg files while present.",
  "Generic Valve flag; XtendedView notes Apex isn't a Valve game. Confirmed in the binary. Remove it afterwards or it resets every launch.", None),
# ── Integration ──
"-nodiscord": ("Disable Discord integration", "Turns off Discord integration / Rich Presence.", S30, None),
# ── Legacy / removed ──
"-eac_launcher_settings": ("DX12 beta switch (old)", "Season 15 (2022) official DX12 beta flag: -eac_launcher_settings SettingsDX12.json.",
  "DX12 became the only renderer in 2025, and on 2026-09-29 PC switched from Easy Anti-Cheat to EA Javelin, so this EAC flag is meaningless. Older guides still show it. If it's still in your launch options, remove it. " + ABSENT, None),
"-anticheat_settings": ("DX11 anti-cheat config (old)", "Used during the DX11 transition: -anticheat_settings=SettingsDX11.json.",
  "DX11 was removed in the 2025-03-25 patch (per a player relaying the official notice); later PC moved to EA Javelin. " + ABSENT, None),
"+r_dx11": ("Force DX11 (old)", "Old way to switch to DX11.", "Since May 2025 there is no way back to DX11.", None),
"-d3d11": ("Force DX11 (old)", "Old way to switch to DX11.", "Same as above. Steam's 'Play Apex Legends (DirectX 11)' launch choice no longer works either. " + ABSENT, None),
"-dxlevel": ("DirectX level (old Source)", "Old Source DirectX level flag, usually -dxlevel 95.",
  "Apex is DX12-only. The 'launch in DX9 to save resources' claim is false (inferred). " + ABSENT, None),
"-console": ("Developer console (old)", "Old Source flag that opens the developer console at launch.", "GamerTagZero: the developer console is disabled in public builds. " + ABSENT, None),
"-preload": ("Preload assets (old)", "Preloads textures and map assets before a match.",
  "GamerTagZero calls it obsolete (the game handles preloading); GhostCFG says it can help early-game stutter. " + ABSENT + " The cl_forcepreload / sv_forcepreload variables don't exist either.",
  "A Steam guide author said it can cause lag and freezes in Battle Royale."),
"+twitch_prime_linked1": ("Twitch Prime perks (fake)", "Claimed to unlock Twitch Prime member perks for free.",
  "Only mentioned by one 2022 article; no evidence it ever worked. No twitch_prime_linked variable exists in the binary.",
  "Even if it worked, it would bypass paid perks and could violate the user agreement."),
"+gfx_nvnUseLowLatency": ("NVIDIA low latency (fake)", "Claimed to enable NVIDIA low latency.",
  "Only from a 2021 reader comment. The variable name exists in the binary, but NVN is the Nintendo Switch graphics API, so it almost certainly does nothing on PC (inferred). Use the in-game NVIDIA Reflex setting.", None),
"+mat_queue_mode": ("Multithreaded rendering mode (old Source)", "Old Source multithreaded rendering switch, often recommended by old guides.", "The variable does not exist in the retail binary.", None),
"-condebug": ("Log console to console.log (old)", "Old Source flag that logs console output to console.log.", ABSENT, None),
"-heapsize": ("Heap size in KB (old)", "Old Source heap-size flag.", "Generic Valve flag for old 32-bit games; meaningless for 64-bit Apex (inferred). " + ABSENT, None),
"-nocrashdialog": ("No crash dialog", "Suppresses some 'memory could not be read' error boxes.", S30, None),
# ── Not Apex ──
"-login": ("Steam client login flag", "A Steam client flag, not an Apex flag.", None, "-login puts your account and password in plain text in the launch options; dangerous on shared PCs."),
"-tcp": ("Steam client network flag", "A Steam client flag, not an Apex flag.", None, None),
"-silent": ("Steam client silent start", "A Steam client flag, not an Apex flag.", None, None),
# ── Security (never offer) ──
"-insecure": ("Insecure mode (old Source flag)", "Old Source 'insecure' launch mode.",
  "The binary-analysis author: the name existing doesn't mean it works in the live game; -insecure does not mean anti-cheat can be turned off.", None),
"-EOS_FORCE_ANTICHEATCLIENTNULL": ("Null EOS anti-cheat client (internal test)", "Points the EOS anti-cheat client to a null/test path (internal testing).",
  "Present in the Sept 2026 S30 binary, removed from the Nov 2026 Steam build (after the switch to EA Javelin).", None),
"-netconpassword": ("Remote console password", "Password for the remote network console.", None, None),
"-netconport": ("Remote console port", "Port for the remote network console.", None, None),
"-defaultKey": ("Internal network key", "Internal network encryption/authentication.", None, None),
# ── Misc new ──
"-noupnp": ("Disable UPnP", "Doesn't use UPnP port mapping at startup.", "Exists in the binary; purpose inferred from the name.", None),
"-stablePowerState": ("GPU stable power state", "D3D12 'stable power state' that locks the GPU at base clocks for profiling.", None,
  "Inferred from the D3D12 feature of the same name: GPU clocks are locked low and FPS drops a lot. Never offer it."),
"-dev_telemetry_disabled": ("Disable dev telemetry", "Guessed from the name: turns off development-build telemetry.",
  "Exists in the binary but likely only matters for dev builds. Not offered, so it isn't mistaken for 'turn off data collection'.", None),
"-ip": ("Bind IP address", "IP address to bind to.", None, None),
}

# Group items created in loops (hidden): flag -> (name_en, desc_en)
GROUP = {
"-gpubuffer_capacity_mb": "GPU buffer pool capacity (MB)",
"-rhi_dx12_large_upload_buffer_size_kb": "DX12 large upload buffer size (KB)",
"-rhi_dx12_small_upload_buffer_size_kb": "DX12 small upload buffer size (KB)",
"-rhi_dx12_max_worker_threads_for_high_prio_copies": "DX12 max worker threads for high-priority copies",
"-rhi_dx12_uma_always_use_high_prio_copies": "UMA: always use high-priority copies",
"-new_pso_cache": "Use the new PSO cache implementation",
"-no_pso_caching": "Disable PSO caching (not recommended)",
"-pso_hash_scramble": "Scramble the PSO cache hash (testing)",
"-dx12_instrumented": "DX12 instrumented path",
"-dxdebug": "DirectX debugging",
"-gpuhang_dred": "Diagnose GPU hangs with DRED",
"-renderdoc": "RenderDoc capture path",
"-ref": "Reference rasterizer (debug renderer)",
"-conclearlog": "Delete console.log at startup",
"-logflush": "Flush logs actively (more disk I/O)",
"-logtofile": "Write logs to a file",
"-logtostdout": "Write logs to standard output",
"-logtodebugoutput": "Write logs to Windows debug output",
"-fs_log": "File system access log",
"-fs_debug": "File system debugging",
"-reportbadopen": "Report problematic file opens/reads",
"-heapcheck": "Heap checking", "-leakcheck": "Memory leak checking", "-randomizememory": "Randomize memory contents",
"-memWaste": "Simulate low memory", "-noinitmemory": "Don't initialize memory", "-pakNoVirtAlloc": "Don't use virtual allocation for paks",
"-port": "Network port", "-netspike": "Network spike diagnostics", "-reuse": "Socket reuse",
"-nodns": "Don't use DNS", "-noip": "Don't use IP", "-NoQueuedPacketThread": "No queued packet thread", "-noearlynet": "Don't initialize networking early",
"-origin": "Use the Origin platform", "-noorigin": "Don't use the Origin platform", "-origin_use_jwt": "Origin: use JWT",
"-origin_not_use_jwt": "Origin: don't use JWT", "-originForceUpToDate": "Force Origin up to date", "-noplatform": "Don't use the platform layer",
"-nocrossplay": "Disable crossplay",
"-buildcubemaps": "Build cubemaps", "-navanalyze": "Navmesh analysis", "-navforceanalyze": "Force navmesh analysis",
"-makereslists": "Make resource lists", "-makedevshots": "Make dev screenshots", "-profileinit": "Profile initialization",
"-profilemapload": "Profile map loading", "-run_headless": "Run headless", "-allowmultiple": "Allow multiple instances",
"-prerelease_test": "Pre-release test",
}
GROUP_NOTES = {
"render_internal": "For rendering development and failure analysis, not for players. Raising buffer values won't raise FPS.",
"debug_log": "Development/diagnostics only.",
"memory": "For development and verification; it doesn't save memory.",
"network": "Not a ping-improvement setting.",
"platform": "Not something normal players should change. Use the in-game setting for crossplay.",
"devtools": "Development / QA tool, not a hidden optimization.",
}
GROUP_RISK = {
"platform": "May stop you from signing in or matchmaking.",
"security": "Anti-cheat / security related. Even 'just trying it' may stop you from joining matches or get you flagged. Never offer it in the app.",
}

# cvars: flag -> (zh display name, en display name, en description, en extra note)
CV = {
"+cl_showfps_altframetime": ("帧时间显示（另一种）", "Alt frame-time display", "Alternate frame-time display for the FPS counter.", None),
"+cl_checkForFrametimeHitch": ("帧时间卡顿检测", "Frame-time hitch check", "Checks for frame-time hitches.", None),
"+cl_drawhud": ("绘制 HUD", "Draw HUD", "Whether the HUD is drawn.", "Setting it to 0 hides the whole HUD."),
"+cl_safearea": ("界面安全区域", "UI safe area", "UI safe-area margin.", None),
"+cl_showClanTags": ("显示战队标签", "Show clan tags", "Shows clan tags.", None),
"+cl_deathhints_enabled": ("死亡提示", "Death hints", "Death hints.", None),
"+cl_prevent_weapon_text_hints": ("屏蔽武器文字提示", "Hide weapon text hints", "Hides weapon text hints.", None),
"+cl_showpausedimage": ("暂停画面显示", "Show pause image", "Pause-screen image.", None),
"+cl_showpos": ("显示坐标和速度", "Show position & speed", "Shows position, speed and view angles (+cl_showpos 1).", "Listed by ProSettings, ApexSeasons and GamerTagZero; reported working."),
"+cl_mouseenable": ("启用鼠标", "Enable mouse", "Enables the mouse.", None),
"+cl_use_raw_input_buffer": ("原始输入缓冲", "Raw input buffer", "Uses the raw input buffer.", None),
"+cl_anglespeedkey": ("按键转向速度倍率", "Key turn-speed multiplier", "Turn-speed multiplier for key turning.", None),
"+cl_idealpitchscale": ("理想俯仰缩放", "Ideal pitch scale", "Ideal pitch scale.", None),
"+cl_async_bone_setup": ("异步骨骼计算", "Async bone setup", "Asynchronous bone setup.", None),
"+cl_updatedirty_async": ("异步更新脏数据", "Async dirty update", "Asynchronous dirty-data update.", None),
"+cl_cull_weapon_fx": ("剔除武器特效", "Cull weapon FX", "Culls weapon effects.", None),
"+cl_model_fx_gib_cull_radius": ("碎块特效剔除半径", "Gib FX cull radius", "Cull radius for gib effects.", None),
"+cl_retire_low_priority_lights": ("淘汰低优先级光源", "Retire low-priority lights", "Retires low-priority lights.", None),
"+cl_show_splashes": ("显示水花效果", "Show splashes", "Shows water splash effects.", None),
"+cl_precache_root_lgnd_skins": ("预缓存传奇皮肤", "Precache legend skins", "Precaches legend skins.", "Turning it off may move loading into the match and cause stutter."),
"+cl_precache_use_pso_threads": ("预缓存使用 PSO 线程", "Precache uses PSO threads", "Precache uses PSO threads.", "Same as above."),
"+cl_anim_detail_dist": ("动画细节距离", "Animation detail distance", "Animation detail distance.", None),
"+cl_anim_face_dist": ("面部动画距离", "Face animation distance", "Facial animation distance.", None),
"+cl_anim_blend_transition_dist": ("动画混合过渡距离", "Anim blend transition distance", "Animation blend transition distance.", None),
"+cl_anim_attachment_sound_enabled": ("动画附件音效", "Animation attachment sounds", "Animation attachment sounds.", None),
"+cl_anim_sequence_transition_full_weight_optimization": ("动画序列过渡优化", "Anim sequence transition optimization", "Animation sequence transition optimization.", None),
"+cl_anim_sounds_seek": ("动画音效定位", "Animation sound seek", "Animation sound seeking.", None),
"+cl_disable_ragdolls": ("关闭布娃娃物理", "Disable ragdolls", "Disables ragdoll physics.", None),
"+cl_ragdoll_maxcount": ("布娃娃最大数量", "Max ragdolls", "Maximum number of ragdolls.", None),
"+cl_ragdoll_self_collision": ("布娃娃自碰撞", "Ragdoll self-collision", "Ragdoll self-collision.", None),
"+cl_ragdoll_force_fade_time": ("布娃娃淡出时间", "Ragdoll fade time", "Ragdoll forced fade time (seconds).", None),
"+cl_ragdoll_force_fade_time_local_view_player": ("自己视角布娃娃淡出时间", "Own ragdoll fade time", "Ragdoll fade time from your own view (seconds).", None),
"+cl_approx_footstep_origin": ("近似脚步声位置", "Approximate footstep origin", "Approximates footstep sound positions.", "Footstep-related; changing it may affect sound positioning."),
"+cl_footstep_event_max_dist": ("脚步声最大距离", "Footstep max distance", "Maximum footstep event distance.", "Server-side limits may still apply."),
"+cl_footstep_event_max_dist_titan": ("泰坦脚步声最大距离", "Titan footstep max distance", "Titan footstep max distance (Titanfall leftover).", None),
"+cl_viewmodel_audio_seek_correction": ("第一人称模型音频校正", "Viewmodel audio seek correction", "Viewmodel audio seek correction.", None),
"+cl_voicein_normalize": ("语音输入归一化", "Voice input normalize", "Normalizes voice input.", None),
"+cl_voice_lvl_blocks": ("语音电平块数", "Voice level blocks", "Number of voice level blocks.", None),
"+cl_voice_lvl_samples_per_block": ("每块语音电平采样数", "Voice samples per block", "Voice level samples per block.", None),
"+hud_setting_minimapRotate": ("小地图跟随旋转", "Rotating minimap", "Minimap rotates with your view.", "Mentioned by a Steam guide; exists in the binary. There's also an in-game setting."),
"+mat_screen_blur_enabled": ("界面背景模糊", "UI background blur", "UI background blur (off = more transparent HUD backgrounds).", "Mentioned by a Steam guide; exists in the binary."),
"+mat_letterbox_aspect_goal": ("黑边目标宽高比", "Letterbox aspect goal", "Target aspect ratio for letterboxing (tweaked by stretched-res players).", "Mentioned by GhostCFG; exists in the binary."),
"+r_lod_switch_scale": ("模型细节切换距离倍率", "LOD switch scale", "Multiplier for model level-of-detail switch distance.", "A Steam guide warns that 0 'turns the game into Minecraft'. Exists in the binary."),
"+cl_fovScale": ("视野缩放", "FOV scale", "Field-of-view scale (the variable behind the in-game FOV slider).", "Use the in-game FOV slider; a launch-option value may be overwritten by settings."),
"+cl_interpolate": ("插值开关", "Interpolation", "Interpolation on/off.", None),
"+cl_interp_all": ("全部插值", "Interpolate all", "Interpolate everything.", None),
"+cl_interpolation_before_prediction": ("预测前插值", "Interpolation before prediction", "Interpolation before prediction.", None),
"+cl_lagcompensation": ("延迟补偿", "Lag compensation", "Lag compensation.", None),
"+cl_updaterate_mp": ("多人更新频率", "MP update rate", "Multiplayer update rate.", None),
"+cl_updaterate_mp_override": ("更新频率覆盖", "Update rate override", "Update rate override.", None),
"+cl_resend": ("重发间隔", "Resend interval", "Resend interval (seconds).", None),
"+cl_resend_timeout": ("重发超时", "Resend timeout", "Resend timeout.", None),
"+cl_forceAdjustTime": ("强制调整时间", "Force adjust time", "Force time adjustment.", None),
"+cl_restoreSimulationTimeBase": ("恢复模拟时间基准", "Restore simulation time base", "Restore simulation time base.", None),
"+cl_snapshot_draw": ("绘制快照信息", "Draw snapshot info", "Draw snapshot info.", None),
"+cl_phys_maxticks": ("物理最大 tick", "Physics max ticks", "Physics max ticks.", None),
"+cl_phys_timescale": ("物理时间缩放", "Physics timescale", "Physics timescale.", None),
"+cl_phys_show_active": ("显示活跃物理对象", "Show active physics", "Shows active physics objects.", None),
"+cl_physicsshadowupdate_render": ("物理阴影渲染更新", "Physics shadow render update", "Physics shadow render update.", None),
"+cl_allowABSCalculationDuringSnapshotScriptCalls": ("快照脚本期间 ABS 计算", "ABS calc during snapshot scripts", "Allow ABS calculation during snapshot script calls.", None),
"+cl_allowABSDuringSnapshotScriptCalls": ("快照脚本期间允许 ABS", "ABS during snapshot scripts", "Allow ABS during snapshot script calls.", None),
"+cl_entCreateDeleteDebug": ("实体创建删除调试", "Entity create/delete debug", "Entity create/delete debugging.", None),
"+cl_release_children_on_release": ("释放时释放子对象", "Release children on release", "Release child objects on release.", None),
}
CVAR_NOTE_EN = ("Confirmed in the game binary; can be written as +name value in launch options. "
                "Caveat from the binary analysis: injectable ≠ changeable in retail ≠ value kept.")
NET_RISK_EN = ("Binary-analysis author: copying Source-engine network advice (interp 0, higher updaterate, etc.) is 'dangerous'; "
               "server-side limits still apply.")
LIVEAPI_EN = {
"+cl_liveapi_enabled": "Enable LiveAPI", "+cl_liveapi_config_file": "LiveAPI config file", "+cl_liveapi_dir": "LiveAPI folder",
"+cl_liveapi_allow_requests": "Allow LiveAPI requests", "+cl_liveapi_allow_stdout": "LiveAPI to stdout", "+cl_liveapi_pretty_print_log": "LiveAPI pretty log",
"+cl_liveapi_requests_psk": "LiveAPI request pre-shared key", "+cl_liveapi_requests_psk_tries": "PSK attempts",
"+cl_liveapi_session_name": "LiveAPI session name", "+cl_liveapi_spectator_only": "Spectator only",
}
LIVEAPI_ZH = {
"+cl_liveapi_enabled": "启用 LiveAPI", "+cl_liveapi_config_file": "LiveAPI 配置文件", "+cl_liveapi_dir": "LiveAPI 目录",
"+cl_liveapi_allow_requests": "允许 LiveAPI 请求", "+cl_liveapi_allow_stdout": "LiveAPI 输出到标准输出", "+cl_liveapi_pretty_print_log": "LiveAPI 日志美化",
"+cl_liveapi_requests_psk": "LiveAPI 预共享密钥", "+cl_liveapi_requests_psk_tries": "PSK 尝试次数",
"+cl_liveapi_session_name": "LiveAPI 会话名", "+cl_liveapi_spectator_only": "仅观战者启用",
}

CHOICE_EN = {"关闭": "Off", "关": "Off", "开": "On", "简单帧数": "Simple FPS", "详细（社区最常用）": "Detailed (most used)",
             "英语": "English", "普通话": "Mandarin", "日语": "Japanese", "韩语": "Korean", "法语": "French", "德语": "German",
             "意大利语": "Italian", "波兰语": "Polish", "俄语": "Russian", "西班牙语": "Spanish"}
SPECIAL_EN = {"0": "Unlimited (community claim; not in EA docs)",
              "unlimited": "Some players use 'unlimited' instead of 0; which one works is disputed"}

missing = []
for o in d["options"]:
    f, cat = o["flag"], o["category"]
    name_en = desc_en = note_en = risk_en = None
    if o.get("name_en"):
        name_en, desc_en, note_en = o["name_en"], o["description_en"], o["notes_en"]
    elif f in EN:
        name_en, desc_en, note_en, risk_en = EN[f]
    elif f in CV:
        zh_name, name_en, desc_en, extra = CV[f]
        o["name_zh"] = zh_name
        note_en = CVAR_NOTE_EN + (" " + extra if extra else "")
        if cat == "cvar_net":
            risk_en = NET_RISK_EN
    elif f in LIVEAPI_EN:
        o["name_zh"] = LIVEAPI_ZH[f]
        name_en = LIVEAPI_EN[f]
        desc_en = name_en + ". Used by tournament/spectator data tools."
        note_en = CVAR_NOTE_EN + " LiveAPI is Respawn's interface for tournament and spectator tools; normal matches don't need it."
    elif f in GROUP:
        name_en = GROUP[f]
        desc_en = name_en + "."
        note_en = GROUP_NOTES.get(cat)
        risk_en = GROUP_RISK.get(cat)
        if f == "-allowmultiple":
            risk_en = "Running multiple clients on live servers may violate the user agreement."
    elif cat == "devtools" and o["description_zh"].startswith("S30") or o["description_zh"].startswith("正式版程序里") or "程序里存在的启动开关" in o["description_zh"]:
        name_en = f
        desc_en = "A launch switch found in the game binary with no public documentation (mostly development, testing, platform or debugging)."
        note_en = "Only proves the name exists; the effect is unknown. Not recommended for normal players."
    else:
        missing.append(f)
        continue
    o["name_en"] = name_en
    o["description_en"] = desc_en
    o["notes_en"] = note_en
    if risk_en is None and cat == "security":
        risk_en = GROUP_RISK["security"]
    if o["risk"].get("note_zh") and not risk_en:
        missing.append(f + " (risk note)")
    if risk_en:
        o["risk"]["note_en"] = risk_en
    v = o["value"]
    for c in v.get("choices", []):
        c.setdefault("label_en", CHOICE_EN.get(c["label_zh"]))
        if not c["label_en"]:
            missing.append(f + " (choice label)")
    if "special" in v:
        v["special_en"] = {k: SPECIAL_EN[k] for k in v["special"]}
    # name_zh for raw uncurated switches equals the flag; give a readable zh name
    if o["name_zh"] == f and cat == "devtools":
        o["name_zh"] = f

if missing:
    sys.exit("missing English text: " + ", ".join(missing))

CAT_EN = {
"fps": "FPS & performance overlay", "display": "Display & window", "startup": "Startup & intro", "cpu": "CPU & threads",
"input": "Input", "audio": "Audio", "config": "Config files", "integration": "Integrations",
"render_internal": "DX12 / PSO internals (dev)", "debug_log": "Logging & debugging (dev)", "memory": "Memory (dev)",
"network": "Network (dev)", "platform": "Platform & sign-in (dev)", "security": "Anti-cheat & security (never offer)",
"devtools": "Dev / QA tools", "legacy": "Removed / legacy", "not_apex": "Not Apex options (keep out of Apex)",
"cvar_hud": "Console variables: HUD / UI", "cvar_perf": "Console variables: performance / rendering",
"cvar_anim": "Console variables: animation / ragdolls", "cvar_audio": "Console variables: sound",
"cvar_input": "Console variables: input", "cvar_net": "Console variables: network / interpolation",
"cvar_liveapi": "LiveAPI (official streaming / tournament data interface)",
}
for c in d["categories"]:
    c["name_en"] = CAT_EN[c["id"]]
d["status_legend_en"] = {
    "official": "Documented by EA / Respawn; safe to use",
    "community_working": "Not official, but several recent community sources report it works",
    "disputed": "Sources contradict each other; effect uncertain",
    "untested": "The name exists in the game binary (or is a generic Source flag), but no reliable test",
    "no_effect": "Reportedly does nothing now, or is handled by in-game settings",
    "removed": "Confirmed removed / no longer works",
}
d["ui_tier_legend_en"] = {
    "basic": "Main menu; normal players can tick it directly",
    "advanced": "'Advanced' section, with explanation",
    "expert": "'Experimental' section, needs a clear warning, hidden by default",
    "hidden": "Not offered in the UI; reference only (dev, debug, anti-cheat related or removed)",
}
d["risk_legend_en"] = {
    "low": "Worst case it does nothing; remove it to undo",
    "medium": "May cause stutter, crashes or matchmaking problems; the user should know",
    "high": "Anti-cheat / security related; never offer it in the app",
}
d["context_en"] = {
    "renderer": "DirectX 12 only since 2025; DX11 was removed in the 2025-03-25 patch, so every DX11 option is dead.",
    "anticheat": "Since 2026-09-29 PC uses EA Javelin Anticheat instead of Easy Anti-Cheat (Secure Boot not required for now). All EAC options are dead.",
    "linux_steam_deck": "Since 2024 Linux / Steam Deck (SteamOS) can't play; no launch option changes that.",
    "how_to_apply_steam": "Steam Library > right-click Apex Legends > Properties > General > Launch Options; separate options with spaces.",
    "how_to_apply_ea_app": "EA app Library > '...' on the Apex tile > View properties > Advanced launch options.",
    "prefix_rule": "'-' starts an engine switch; '+' runs a console command / sets a variable at startup (+name value).",
}

json.dump(d, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", len(d["options"]))
