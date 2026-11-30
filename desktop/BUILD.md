# 重新打包 ApexLaunchHelper.exe / Rebuild the .exe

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
