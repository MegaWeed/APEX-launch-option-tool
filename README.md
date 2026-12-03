# Apex 启动项助手 · Apex Launch Options Helper

[中文](#中文) · [English](#english)

**在线使用 · Use online:** https://megaweed.github.io/APEX-launch-option-tool/

![screenshot](docs/screenshots/app-zh.png)

---

## 中文

一个给 **Steam 版 Apex Legends** 用的启动项选择工具。在菜单里勾选想要的启动项，填好参数（比如 `+fps_max` 填 `60`），然后一键复制，粘贴到 Steam 的“启动选项”里就行。

### 下载

**在线使用**：直接打开 https://megaweed.github.io/APEX-launch-option-tool/ ，在浏览器里用，不用下载。

到 [Releases](https://github.com/MegaWeed/APEX-launch-option-tool/releases/latest) 下载 `ApexLaunchHelper.exe`，双击就能运行，不用安装。

- 第一次运行时，Windows 可能提示“Windows 已保护你的电脑”。这是因为 exe 没有数字签名，点“更多信息”再点“仍要运行”即可。
- 程序界面用的是 Windows 自带的 WebView2（Win10 / Win11 一般都有）。如果窗口打不开，请安装微软的 [WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/)。
- 不想用 exe 的话，下载源码后双击 `index.html`，在浏览器里用也一样。

### 功能

- **勾选 + 填参数**：需要数值的选项会出现输入框，带取值范围检查和常用值按钮；有固定选项的直接下拉选择。
- **中文 / English 一键切换**：每个选项的名称、说明、备注和风险提示都有两种语言。
- **可信度标记**：每个选项都标明是“官方”“社区验证”“有争议”还是“未验证”，并附上资料来源。
- **互斥检查**：例如全屏和窗口化只能选一个，会自动替换。
- **导入已有启动项**：把你 Steam 里现有的启动项粘贴进来，能识别的自动勾选，已经失效、有风险或不属于 Apex 的参数会单独标出来。
- **LiveAPI**：收录了 Respawn 官方文档里的全部 LiveAPI 参数，给直播、赛事数据工具用。
- 你的选择和语言会自动保存，下次打开还在。

### 使用方法

1. 在左侧勾选想要的启动项，需要的话填好数值。
2. 右侧会实时生成启动项文字，点“复制”。
3. 打开 Steam 库，右键 Apex Legends，选“属性”，在“通用”页的“启动选项”里粘贴，关闭窗口即可。

### 安全说明

- 这个工具**只生成文字**。它不会启动、读取或修改游戏，也不会碰游戏文件和游戏内存。
- 启动选项本身是 Steam 和 EA 提供的正常功能，EA 官方帮助页就教玩家在这里填 `+fps_max`。
- 和反作弊、安全有关的参数（比如 `-insecure`）不提供勾选，导入时还会提醒你删掉。
- 即便如此，各个启动项的实际效果没法保证，使用风险由你自己承担。

### 可信度说明

| 标记 | 含义 |
|---|---|
| 官方 | EA / Respawn 的文档里写明了 |
| 社区验证 | 官方没写，但多个社区来源近期报告有效 |
| 有争议 | 不同来源说法互相矛盾 |
| 未验证 | 游戏程序里有这个参数名，但没有可靠的实测 |
| 无效 / 已移除 | 已经失效，只在“显示全部参数”里作为参考 |

目前官方明确写过的只有 `+fps_max` 和 LiveAPI 相关参数。2025 年起 Apex 只有 DirectX 12，所有 DX11 参数都已失效；2026 年 9 月 PC 版反作弊换成了 EA Javelin，旧的 EAC 参数也已失效。

### 数据从哪来

清单在 `data/apex_launch_options.json`，共 483 项。来源包括：

- EA 官方帮助页（`+fps_max`）
- Respawn 随游戏安装的 LiveAPI 说明文档
- 多个社区启动项清单，每一条都写明了出处和日期
- 对照 Steam 版游戏程序（v3.0.2.40，2026-11-18）里实际存在的参数名，用来剔除老攻略里已经不存在的参数（比如 `-refresh`、`-forcenovsync`、`-preload`）。只读取，不运行、不修改游戏。
- 再和 R5R 社区客户端（S30 赛季，2026-09-16 构建）的程序对照：两边的启动开关只差一个，Steam 版删掉了 `-EOS_FORCE_ANTICHEATCLIENTNULL`（换成 Javelin 反作弊之后的事）。只有 R5R 客户端才有的参数单独列在 JSON 的 `community_sdk_only_flags` 里，Steam 版用不了。
- 在 R5R S30 客户端离线运行时，只读导出了完整的控制台变量表（3921 个变量），包括每个变量的默认值、范围和标记。带 DEVELOPMENTONLY / CHEAT / HIDDEN 标记的变量在正式版里一般改不了，App 里会注明；没有被锁定、Steam 版程序里也有的设置类变量补进了实验项。原始数据在 `tools/runtime_s30_cvars.json`。

游戏更新后，可以用 `tools/` 里的脚本重新生成数据，步骤写在 `tools/build_launch_options.py` 开头（生成后再跑 `runtime_merge.py` 合并运行时数据）。

### 从源码运行或打包

- 网页版：直接打开 `index.html`，不需要任何构建步骤。推送到 main 后，GitHub Pages 会自动更新在线版。
- exe：用 [Neutralinojs](https://neutralino.js.org/) 打包，步骤见 [`desktop/BUILD.md`](desktop/BUILD.md)。

### 许可证

[MIT](LICENSE)。exe 里用到的第三方组件见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

### 免责声明

本项目与 Electronic Arts、Respawn Entertainment 和 Valve 没有任何关系。Apex Legends 是 Electronic Arts Inc. 的商标。

---

## English

A launch-option picker for **Apex Legends on Steam**. Tick the options you want in a menu, fill in values (for example `+fps_max` → `60`), copy the result, and paste it into Steam's Launch Options.

### Download

**Use online**: open https://megaweed.github.io/APEX-launch-option-tool/ in your browser. Nothing to download.

Get `ApexLaunchHelper.exe` from [Releases](https://github.com/MegaWeed/APEX-launch-option-tool/releases/latest) and double-click it. No install needed.

- On first run Windows may show "Windows protected your PC" because the exe isn't code-signed. Click "More info", then "Run anyway".
- The window uses Microsoft Edge WebView2, which ships with Windows 10/11. If it won't open, install the [WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).
- Prefer not to run an exe? Download the source and open `index.html` in your browser. It works the same.

### Features

- **Tick + fill in values**: options that take a value get an input box with range checks and common-value buttons; options with fixed choices use a drop-down.
- **One-click 中文 / English switch**: every option's name, description, notes and risk warning are in both languages.
- **Confidence labels**: each option is marked Official, Community-verified, Disputed or Untested, with its sources.
- **Conflict handling**: mutually exclusive options (e.g. fullscreen vs. windowed) are swapped automatically.
- **Import**: paste your current Steam launch options; known ones are ticked, and dead, risky or non-Apex options are flagged.
- **LiveAPI**: every LiveAPI option from Respawn's official documentation, for streaming and tournament data tools.
- Your selection and language are remembered between runs.

### How to use

1. Tick the options you want on the left and fill in values if needed.
2. The launch-option text is built on the right as you go. Click Copy.
3. In your Steam Library, right-click Apex Legends → Properties → General → Launch Options, paste, and close the window.

### Safety

- This tool **only builds text**. It never launches, reads or modifies the game, its files or its memory.
- Launch options are a normal Steam/EA feature; EA's own help page tells players to put `+fps_max` there.
- Anti-cheat or security related options (such as `-insecure`) can't be ticked, and the importer tells you to remove them.
- Even so, no option's effect is guaranteed. Use at your own risk.

### Confidence labels

| Label | Meaning |
|---|---|
| Official | Documented by EA / Respawn |
| Community-verified | Not official, but several recent community sources report it works |
| Disputed | Sources contradict each other |
| Untested | The name exists in the game binary, but there's no reliable test |
| No effect / Removed | Dead; only listed under "Show all options" for reference |

Only `+fps_max` and the LiveAPI options are officially documented today. Apex has been DirectX 12 only since 2025, so every DX11 option is dead; PC switched to EA Javelin anti-cheat in September 2026, so the old EAC options are dead too.

### Where the data comes from

The list lives in `data/apex_launch_options.json` (483 options). Sources:

- EA's help page (`+fps_max`)
- Respawn's LiveAPI documentation that ships with the game
- Several community launch-option lists, each entry citing its source and date
- A check against the option names present in the Steam game executable (v3.0.2.40, 2026-11-18), used to drop options that no longer exist (e.g. `-refresh`, `-forcenovsync`, `-preload`). Read-only; the game was never run or modified.
- A comparison with the R5R community client (Season 30, built 2026-09-16): the two have the same launch switches except one, `-EOS_FORCE_ANTICHEATCLIENTNULL`, which the Steam build dropped after the move to Javelin. Options that exist only in the R5R client are listed separately under `community_sdk_only_flags` in the JSON and don't work on Steam.
- A read-only dump of the full console-variable table (3921 cvars) from the R5R S30 client running offline, with each variable's default, range and flags. Variables flagged DEVELOPMENTONLY / CHEAT / HIDDEN normally can't be changed in retail and are marked as such; unlocked settings that also exist in the Steam binary were added as experimental options. Raw data: `tools/runtime_s30_cvars.json`.

After a game update, regenerate the data with the scripts in `tools/`; the steps are at the top of `tools/build_launch_options.py` (then run `runtime_merge.py` to merge the runtime data).

### Run or build from source

- Web version: open `index.html`. No build step. GitHub Pages updates the online version on every push to main.
- exe: packaged with [Neutralinojs](https://neutralino.js.org/); see [`desktop/BUILD.md`](desktop/BUILD.md).

### License

[MIT](LICENSE). Third-party components used in the exe are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

### Disclaimer

This project is not affiliated with Electronic Arts, Respawn Entertainment or Valve. Apex Legends is a trademark of Electronic Arts Inc.
