@echo off
setlocal
pushd "%~dp0..\.."
for /f "tokens=*" %%i in ('"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath') do set "VSROOT=%%i"
if not defined VSROOT goto :fail
call "%VSROOT%\VC\Auxiliary\Build\vcvars64.bat" || goto :fail
if not exist ".tmp\native" mkdir ".tmp\native"
if not exist "dist" mkdir "dist"
node desktop\native\resources.js || goto :fail
rc /nologo /fo .tmp\native\app.res .tmp\native\app.rc || goto :fail
set "CXX=/nologo /std:c++20 /permissive- /utf-8 /EHsc /W4 /MT /O2 /DNOMINMAX /DUNICODE /D_UNICODE /Fo.tmp\native\\"
if /i "%~1"=="test" (
  cl %CXX% desktop\native\tests.cpp .tmp\native\app.res /Fe.tmp\native\tests.exe /link windowsapp.lib advapi32.lib || goto :fail
  .tmp\native\tests.exe || goto :fail
) else (
  cl %CXX% desktop\native\main.cpp .tmp\native\app.res /Fedist\ApexLaunchHelper.Native.exe /link /SUBSYSTEM:WINDOWS /OPT:REF /OPT:ICF windowsapp.lib user32.lib gdi32.lib d2d1.lib dwrite.lib advapi32.lib shell32.lib dwmapi.lib comctl32.lib || goto :fail
)
popd
exit /b 0
:fail
popd
exit /b 1
