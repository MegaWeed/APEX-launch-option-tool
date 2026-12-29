# Windows 桌面版构建 / Windows desktop builds

## 原生 C++ 版 / ApexLaunchHelper.Native.exe

在 Windows x64 构建机上安装 Visual Studio 2022 或更新版的“使用 C++ 的桌面开发”工具、Windows 10/11 SDK（含 C++/WinRT 头文件）以及 Node.js 18 或更新版。可使用 Visual Studio Build Tools。在仓库根目录运行以下命令。

```powershell
.\desktop\native\build.cmd test
.\desktop\native\build.cmd
```

第一条执行离线测试，覆盖参数校验、导入顺序、互斥、预设、Steam 配置解析和设置恢复。第二条生成单文件 `dist\ApexLaunchHelper.Native.exe`。两个命令都把中间文件放在 `.tmp\native\`，不会改动 `ApexLaunchHelper.exe`。

`native/resources.js` 在构建时将 `data/apex_launch_options.json`、`js/i18n.js` 和 `desktop/icon.png` 编入资源。更新这些文件后需重新构建。界面使用 Win32、Direct2D 和 DirectWrite，数据由系统的 Windows.Data.Json 解析。MSVC 使用 `/MT` 静态链接运行库，运行时不需要 Node.js、.NET、WebView2 或单独安装 VC++ 运行库。设置保存在 EXE 同目录的 `.storage\native.json`。测试保存功能时请将 EXE 放在可写目录。

## Neutralino 版 / ApexLaunchHelper.exe

打包工具：Neutralino 6.10.0（二进制）+ neu CLI 11.8.0。exe 里内嵌了网页资源，单文件即可运行，依赖 Windows 自带的 WebView2。

1. 新建一个目录，放入：
   - `neutralino.config.json`（本目录）
   - `bin/neutralino-win_x64.exe`（来自 neutralinojs v6.10.0 发布包）
   - `resources/`：复制上一级的 `index.html`、`css/`、`js/`、`data/options.js`，再加入本目录的 `icon.png`、`desktop.js`（放到 `resources/js/`），以及 `@neutralinojs/lib@6.10.0` 的 `dist/neutralino.js`（放到 `resources/js/`）
   - 在 `resources/index.html` 的 `data/options.js` 那行前面加：
     ```html
     <script src="js/neutralino.js" defer></script>
     <script src="js/desktop.js" defer></script>
     ```
2. 运行 `npx @neutralinojs/neu@11.8.0 build --embed-resources`
3. 注意：不要在页面里加载 `__neutralino_globals.js`。窗口模式会自动注入令牌，重复加载会导致 NE_CL_IVCTOKN 错误。
4. 生成的 `dist/ApexLaunchHelper/ApexLaunchHelper-win_x64.exe` 就是成品，改名为 `ApexLaunchHelper.exe`。

设置保存在 exe 同目录的 `.storage` 文件夹里。

## 验证从 Steam 读取

两个版本都只在点击按钮后查询当前用户的 `SteamPath` 和 `ActiveProcess\ActiveUser`。原生版使用 `RegGetValueW` 和只读文件流，Neutralino 版使用 `os.execCommand` 执行两条固定的注册表查询，再通过 `filesystem.readFile` 读取文件。两者都从 `<Steam>/userdata/<活动账号数字 ID>/config/localconfig.vdf` 中提取 `UserLocalConfigStore/Software/Valve/Steam/apps/1172470/LaunchOptions`。不要将配置内容或输入框文本拼到命令中。

打包后登录 Steam，点击“从 Steam 读取”，将输入框原文与 Steam 中 Apex 的“启动选项”对照。检查未设置时的提示和已有选择是否保留。直接打开仓库根目录的 `index.html` 时不应出现此按钮。
