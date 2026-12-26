@echo off
setlocal EnableDelayedExpansion

:: ==========================================================
:: VisualUefiEx2 - Automated Setup Script (EDK2 + OpenSSL 3.5)
:: ==========================================================

:: 1. Admin Privilege Check & Request
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [*] Requesting administrative privileges...
    powershell -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

:: 2. Set Working Directory
cd /d "%~dp0"
set "CURRENT_DIR=%~dp0"
set "VISUALUEFI_ROOT_2=%CURRENT_DIR:~0,-1%"

echo ==========================================================
echo   VisualUefiEx2 Setup (x86_64)
echo   Root: %VISUALUEFI_ROOT_2%
echo ==========================================================
echo.

:: 3. Check / Auto-detect NASM_PREFIX
if not defined NASM_PREFIX (
    if exist "C:\Program Files\NASM\nasm.exe" (
        set "NASM_PREFIX=C:\Program Files\NASM\"
        echo [+] Auto-detected NASM at: !NASM_PREFIX!
        setx NASM_PREFIX "!NASM_PREFIX!" >nul
    ) else (
        echo [-] NASM_PREFIX is not set and C:\Program Files\NASM\nasm.exe was not found.
        echo     Install NASM and set NASM_PREFIX with a trailing backslash ^(e.g. C:\NASM\^).
        pause
        exit /b 1
    )
) else (
    echo [+] NASM_PREFIX: %NASM_PREFIX%
)

if not exist "%NASM_PREFIX%nasm.exe" (
    echo [-] nasm.exe not found at "%NASM_PREFIX%nasm.exe".
    echo     Ensure NASM_PREFIX ends with a trailing backslash.
    pause
    exit /b 1
)

:: 4. Clone EDK2 & initialize OpenSSL submodule if not present
if not exist "%VISUALUEFI_ROOT_2%\edk2\MdePkg\MdePkg.dec" (
    echo.
    echo [+] Cloning latest EDK2 repository...
    git clone --depth 1 https://github.com/tianocore/edk2.git "%VISUALUEFI_ROOT_2%\edk2"
    if errorlevel 1 (
        echo [-] Failed to clone edk2 repository.
        pause
        exit /b 1
    )
)

if not exist "%VISUALUEFI_ROOT_2%\edk2\CryptoPkg\Library\OpensslLib\openssl\VERSION.dat" (
    echo.
    echo [+] Initializing OpenSSL submodule inside edk2...
    git -C "%VISUALUEFI_ROOT_2%\edk2" submodule update --init --depth 1 CryptoPkg/Library/OpensslLib/openssl
    if errorlevel 1 (
        echo [-] Failed to initialize OpenSSL submodule.
        pause
        exit /b 1
    )
)

:: 5. Generate EDK-II.sln & 134 x86_64 vcxproj files
echo.
echo [+] Generating EDK-II.sln via Python...
where python >nul 2>&1
if errorlevel 1 (
    echo [-] Python not found in PATH. Please install Python 3.x.
    pause
    exit /b 1
)
python "%VISUALUEFI_ROOT_2%\scripts\generate_edk2_sln.py"
if errorlevel 1 (
    echo [-] Failed to generate EDK-II.sln.
    pause
    exit /b 1
)

:: 6. Locate MSBuild via vswhere
echo.
echo [+] Locating MSBuild via vswhere...

set "VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if not exist "!VSWHERE!" (
    echo [-] vswhere.exe not found. Please install Visual Studio 2022 with C++ workload.
    pause
    exit /b 1
)

for /f "usebackq delims=" %%i in (`powershell -NoProfile -Command "& $env:VSWHERE -latest -products * -requires Microsoft.Component.MSBuild -property installationPath"`) do set "VS_PATH=%%i"

if not defined VS_PATH (
  echo [-] Visual Studio with MSBuild not found.
  pause
  exit /b 1
)

set "MSBUILD=!VS_PATH!\MSBuild\Current\Bin\MSBuild.exe"
if not exist "!MSBUILD!" (
  echo [-] MSBuild not found at: !MSBUILD!
  pause
  exit /b 1
)

echo [+] MSBuild found at: !MSBUILD!

:: 6. Compile EDK-II.sln (Release|x64)
echo.
echo [+] Compiling EDK-II.sln (134 x86_64 libraries, parallel)...
"!MSBUILD!" "%VISUALUEFI_ROOT_2%\EDK-II\EDK-II.sln" /p:Configuration=Release /p:Platform=x64 /m /nologo /v:minimal

if errorlevel 1 (
  echo [-] Build failed.
  pause
  exit /b 1
)

echo [+] All EDK-II libraries built successfully!

:: 7. Create USER Environment Variable (VISUALUEFI_ROOT_2)
echo.
echo [+] Setting USER environment variable VISUALUEFI_ROOT_2...
setx VISUALUEFI_ROOT_2 "%VISUALUEFI_ROOT_2%" >nul
if errorlevel 1 (
    echo [-] Failed to create VISUALUEFI_ROOT_2 environment variable.
    pause
    exit /b 1
)
echo [+] VISUALUEFI_ROOT_2 = %VISUALUEFI_ROOT_2%

:: 8. Install Visual Studio 2022 Project Templates
echo.
echo [+] Installing Visual Studio Project Templates...

for /f "usebackq delims=" %%A in (`powershell -NoProfile -Command "[Environment]::GetFolderPath('MyDocuments')"`) do set "DOCS_PATH=%%A"
if not defined DOCS_PATH (
    echo [-] Failed to locate Documents folder.
    pause
    exit /b 1
)

set "TEMPLATES_DIR=%DOCS_PATH%\Visual Studio 2022\Templates\ProjectTemplates"
if not exist "%TEMPLATES_DIR%" (
    mkdir "%TEMPLATES_DIR%"
)

for %%T in ("UEFI Application.zip" "UEFI Driver.zip") do (
    if exist "%VISUALUEFI_ROOT_2%\templates\%%~T" (
        copy /y "%VISUALUEFI_ROOT_2%\templates\%%~T" "%TEMPLATES_DIR%\" >nul
        if errorlevel 1 (
            echo [-] Failed to copy %%~T
        ) else (
            echo [+] Installed template: %%~T
        )
    ) else (
        echo [-] Missing template: %VISUALUEFI_ROOT_2%\templates\%%~T
    )
)

echo.
echo ==========================================================
echo   [!] VisualUefiEx2 Setup COMPLETE!
echo   1. Restart Visual Studio 2022 to refresh templates.
echo   2. Create a new project and search for "UEFI".
echo   3. Choose "UEFI Application" or "UEFI Driver".
echo   Env var: VISUALUEFI_ROOT_2=%VISUALUEFI_ROOT_2%
echo ==========================================================
echo.

pause
endlocal
