# VisualUefiEx2

> **Modern, complete, 100% automated x86_64 UEFI development environment for Visual Studio 2022 using the latest EDK2 + OpenSSL 3.5.7.**

`VisualUefiEx2` is the evolution of **VisualUefiEx**, rebuilt from the ground up for the latest `tianocore/edk2` (and its tracked **OpenSSL 3.5.7** submodule), organized into **12 clean Solution Folders** with **134 x86_64 `.lib` libraries** — zero ARM/RISC-V/IA32 clutter.

It uses its own environment variable (`VISUALUEFI_ROOT_2`) so it can coexist side-by-side with `VisualUefiEx` (`VISUALUEFI_ROOT`) with zero conflicts.

## Highlights vs. VisualUefiEx

- **Latest EDK2 + OpenSSL 3.5.7:** OpenSSL is pulled from EDK2's own submodule (`CryptoPkg/Library/OpensslLib/openssl`) guaranteeing exact version compatibility.
- **134 x86_64 `.lib` Libraries (vs. 26):** Organized into 12 Solution Folders:
  1. `01 - Core & Base` (19 libs, including `BaseLib`, `BaseMemoryLibRepStr`, `BaseMemoryLibOptDxe`, `BaseMemoryLibSse2`, `BasePeCoffLib`, `BaseRngLib`, `BaseSafeIntLib`, `BaseUefiDecompressLib`, `StackCheckLibNull`, ...)
  2. `02 - Hardware, PCI & IO` (15 libs, including `BaseIoLibIntrinsic`, `BasePciExpressLib`, `BasePciSegmentLibPci`, `BaseSerialPortLib16550`, `SecPeiDxeTimerLibCpu`, `UefiScsiLib`, `UefiUsbLib`, ...)
  3. `03 - Debug & Print` (10 libs, including `BasePrintLib`, `BaseDebugLibSerialPort`, `UefiDebugLibConOut`, `UefiDebugLibStdErr`, `BasePostCodeLibPort80`, ...)
  4. `04 - UEFI Core & Services` (15 libs, including `UefiLib`, `UefiRuntimeLib`, `UefiDevicePathLib`, `UefiFileHandleLib`, `DxeServicesLib`, `DxeHobLib`, `DxeHstiLib`, ...)
  5. `05 - Entry Points` (`UefiApplicationEntryPoint`, `UefiDriverEntryPoint`)
  6. `06 - UI, Graphics & HII` (`UefiHiiLib`, `UefiHiiServicesLib`, `UefiSortLib`, `BaseSortLib`, `BaseBmpSupportLib`, `FrameBufferBltLib`, `BootLogoLib`, `GptLib`, `ResetUtilityLib`)
  7. `07 - Shell & Parsing` (`UefiShellLib`, `UefiShellCEntryLib`)
  8. `08 - Crypto & OpenSSL` (`IntrinsicLib`, `OpensslLib`, `BaseCryptLib`, `RuntimeCryptLib`, `PeiCryptLib`, `SecCryptLib`, `SmmCryptLib`, `BaseHashApiLib`)
  9. `09 - Glue & Compatibility` (`GlueLib` with modern EDK2 PCDs, GUIDs, and `vshacks.h`)
  10. `10 - PEI & SEC` (22 libs: `PeiCoreEntryPoint`, `PeimEntryPoint`, `PeiServicesLib`, `PeiHobLib`, `PeiMemoryLib`, `PeiPciLibPciCfg2`, `BaseMemoryLibOptPei`, ...)
  11. `11 - DXE Core & Runtime` (15 libs: `DxeCoreEntryPoint`, `DxeCoreHobLib`, `DxeIoLibCpuIo2`, `DxeRngLib`, `DxeSmbusLib`, `DxeResetSystemLib`, `RuntimeResetSystemLib`, ...)
  12. `12 - SMM & Standalone MM` (16 libs: `SmmServicesTableLib`, `SmmIoLib`, `SmmMemLib`, `SmmPciExpressLib`, `MmServicesTableLib`, `StandaloneMmCoreEntryPoint`, `StandaloneMmDriverEntryPoint`, ...)
- **Non-conflicting env var:** Uses `VISUALUEFI_ROOT_2` instead of `VISUALUEFI_ROOT`.
- **Two ready-to-use C++17 Project Templates:** `UEFI Application` and `UEFI Driver`.
- **Clean centralized property sheets:** `props\VisualUefi.default.props` and `props\VisualUefi.props`.
- **Smart `Setup.bat`:** Auto-detects `NASM_PREFIX`, initializes missing submodules (`edk2` + `openssl`), compiles all 74 libraries in parallel (`/m`), sets `VISUALUEFI_ROOT_2`, and installs both VS 2022 templates.

## Directory Structure

```text
VisualUefiEx2/
├── .gitignore
├── .gitmodules
├── README.md
├── Setup.bat
├── debugger/                  # QEMU + OVMF + UefiShell.iso
├── edk2/                      # Submodule: tianocore/edk2 (includes OpenSSL 3.5.7)
├── EDK-II/
│   ├── EDK-II.sln             # 74 x86_64 projects in 9 Solution Folders
│   ├── edk2.default.props
│   ├── edk2.props
│   ├── GlueLib/               # initlib.c, guid.c, pcd.c, vshacks.h
│   ├── MSBuild/               # nasm.props, nasm.targets, nasm.xml
│   └── <74 library folders>/
├── props/
│   ├── VisualUefi.default.props
│   └── VisualUefi.props
└── templates/
    ├── UEFI Application.zip
    └── UEFI Driver.zip
```

## Prerequisites

- **Git**
- **Python 3.x** (used by `Setup.bat` to generate `EDK-II.sln` and all 134 `.vcxproj` files)
- **Visual Studio 2022** with **Desktop development with C++**
- **NASM** (default path `C:\Program Files\NASM\` is auto-detected; otherwise set `NASM_PREFIX` with a trailing backslash)

## Quick Start

```cmd
git clone --recursive https://github.com/link1nk/VisualUefiEx2.git
cd VisualUefiEx2
.\Setup.bat
```

`Setup.bat` will automatically:
1. Initialize `edk2` and `edk2/CryptoPkg/Library/OpensslLib/openssl` (if not already cloned).
2. Generate `EDK-II\EDK-II.sln` and all 134 x86_64 `.vcxproj` projects via `scripts\generate_edk2_sln.py`.
3. Compile all 134 x86_64 libraries in `EDK-II\EDK-II.sln` (`Release|x64`).
4. Set the persistent user environment variable `VISUALUEFI_ROOT_2`.
5. Install the `UEFI Application` and `UEFI Driver` templates into Visual Studio 2022.

## Usage

1. Restart **Visual Studio 2022**.
2. Click **Create a new project** and search for **UEFI**.
3. Pick **UEFI Application** or **UEFI Driver** and start coding in C++17!
4. Press **F5** to launch your compiled `.efi` inside the integrated QEMU/OVMF debugger.

## Notes

- `UefiHandleParsingLib` is intentionally omitted because it depends on EDK2's Python `StrGather` AutoGen tool to generate `STR_*` HII string tokens.
- `Thunk16.nasm` (legacy 16-bit real-mode thunk) is excluded from `BaseLib` because it requires C preprocessing (`cl /EP`) prior to NASM assembly.
