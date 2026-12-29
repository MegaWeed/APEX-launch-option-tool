# Apex Launch Options Helper

[中文](README.md) · **English** · [Use online](https://megaweed.github.io/APEX-launch-option-tool/)

A launch-option picker for **Apex Legends on Steam**. Select option cards, set any values (for example `+fps_max` → `60`), copy the result, and paste it into Steam's Launch Options.

![Apex Launch Options Helper in English](docs/screenshots/app-en.png)

## Download

**Use online**: open https://megaweed.github.io/APEX-launch-option-tool/ in your browser. Nothing to download.

- **Native Windows** — Get `ApexLaunchHelper.Native.exe` for Windows 10/11 x64 from [Releases](https://github.com/MegaWeed/APEX-launch-option-tool/releases/latest) (v1.4.0 and later), or [build it yourself](desktop/BUILD.md). The single executable requires no separate WebView2, .NET or Visual C++ runtime installation. [Preview the native interface](docs/screenshots/native-zh.png).
- **Original desktop app** — Get `ApexLaunchHelper.exe` from [Releases](https://github.com/MegaWeed/APEX-launch-option-tool/releases/latest). It requires the [WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).
- Both executables can share a folder. The native app stores selections, language and theme separately in `.storage/native.json` and starts without importing the original app’s preferences.
- Windows may warn about unsigned executables on first launch. Check the source of the file before running it.
- Prefer not to run an exe? Download the source and open `index.html` in your browser. It works the same.

## Features

- **Option cards**: Popular options come first, with the rest grouped by function. Click a switch like `-novid` to turn it on or off. For options that take a value, enter it in the dialog or pick a preset. Click the card again to edit or remove it.
- **One-click 中文 / English switch**: every option's name, description, notes and risk warning are in both languages.
- **Details and sources**: Set values on the left and scroll through details and sources on the right. On narrow screens, the native app uses tabs and the web app shows details below the settings. For switches, hover over the card or focus it with the keyboard to reveal the ⓘ button.
- **Conflict handling**: mutually exclusive options (e.g. fullscreen vs. windowed) are swapped automatically.
- **Import**: Paste your Steam launch options, then click outside the box or press Tab to import them automatically. The report lists obsolete options first, followed by other items that need attention, then imported options.
- **Read from Steam (Windows EXE only)**: Sign in to Steam and click **Read from Steam** next to **Import existing launch options**. The app fills in the active account’s locally saved Apex options and imports them using the same rules. Existing selections stay in place unless an imported option replaces the same option or a conflicting one. An empty or failed read leaves your input and selections unchanged.
- **LiveAPI**: every LiveAPI option from Respawn's official documentation, for streaming and tournament data tools.
- Your selection and language are remembered between runs.

## How to use

1. Click an option card. If a dialog opens, enter or select a value and click **Add option**. To discard edits, click outside the dialog, click **Cancel**, or press Esc.
2. The launch-option text is built on the right as you go. Click Copy.
3. In your Steam Library, right-click Apex Legends → Properties → General → Launch Options, paste, and close the window.

## Safety

- This tool generates text and never launches, reads or modifies the game. Only when you click **Read from Steam** does the EXE look up the Steam installation and active account and extract Apex launch options from that account’s `localconfig.vdf`. It never writes to Steam settings. The web version supports manual input only.
- Launch options are a normal Steam/EA feature; EA's own help page tells players to put `+fps_max` there.
- Anti-cheat or security related options (such as `-insecure`) can't be ticked, and the importer tells you to remove them.
- Even so, no option's effect is guaranteed. Use at your own risk.

## Confidence labels

| Label | Meaning |
|---|---|
| Official | Documented by EA / Respawn |
| Community-verified | Not official, but several recent community sources report it works |
| Disputed | Sources contradict each other |
| Untested | The name exists in the game binary, but there's no reliable test |
| No effect / Removed | Dead; only listed under "Show all options" for reference |

Only `+fps_max` and the LiveAPI options are officially documented today. Apex has been DirectX 12 only since 2025, so every DX11 option is dead; PC switched to EA Javelin anti-cheat in September 2026, so the old EAC options are dead too.

## Where the data comes from

The list lives in `data/apex_launch_options.json` (483 options). Sources:

- EA's help page (`+fps_max`)
- Respawn's LiveAPI documentation that ships with the game
- Several community launch-option lists, each entry citing its source and date
- A check against the option names present in the Steam game executable (v3.0.2.40, 2026-11-18), used to drop options that no longer exist (e.g. `-refresh`, `-forcenovsync`, `-preload`). Read-only; the game was never run or modified.
- A comparison with the R5R community client (Season 30, built 2026-09-16): the two have the same launch switches except one, `-EOS_FORCE_ANTICHEATCLIENTNULL`, which the Steam build dropped after the move to Javelin. Options that exist only in the R5R client are listed separately under `community_sdk_only_flags` in the JSON and don't work on Steam.
- A read-only dump of the full console-variable table (3921 cvars) from the R5R S30 client running offline, with each variable's default, range and flags. Variables flagged DEVELOPMENTONLY / CHEAT / HIDDEN normally can't be changed in retail and are marked as such; unlocked settings that also exist in the Steam binary were added as experimental options. Raw data: `tools/runtime_s30_cvars.json`.

After a game update, regenerate the data with the scripts in `tools/`; the steps are at the top of `tools/build_launch_options.py` (then run `runtime_merge.py` to merge the runtime data).

## Run or build from source

- Web version: open `index.html`. No build step. GitHub Pages updates the online version on every push to main.
- Windows builds for native C++ and Neutralino are documented in [`desktop/BUILD.md`](desktop/BUILD.md).

## License

[MIT](LICENSE). Third-party components used in the exe are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Disclaimer

This project is not affiliated with Electronic Arts, Respawn Entertainment or Valve. Apex Legends is a trademark of Electronic Arts Inc.
