import os
import re
import shutil
import struct
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EDK2_DIR = ROOT / "edk2"
OUT_DIR = ROOT / "EDK-II"
PROPS_DIR = ROOT / "props"
RES_DIR = ROOT / "resources"

# Curated 100% x86_64 EDK2 libraries organized into Solution Folders
FOLDERS = [
    ("01 - Core & Base", [
        ("BaseLib", "MdePkg/Library/BaseLib/BaseLib.inf"),
        ("BaseCpuLib", "MdePkg/Library/BaseCpuLib/BaseCpuLib.inf"),
        ("BaseCacheMaintenanceLib", "MdePkg/Library/BaseCacheMaintenanceLib/BaseCacheMaintenanceLib.inf"),
        ("BaseMemoryLib", "MdePkg/Library/BaseMemoryLib/BaseMemoryLib.inf"),
        ("BaseMemoryLibRepStr", "MdePkg/Library/BaseMemoryLibRepStr/BaseMemoryLibRepStr.inf"),
        ("BaseMemoryLibOptDxe", "MdePkg/Library/BaseMemoryLibOptDxe/BaseMemoryLibOptDxe.inf"),
        ("BaseMemoryLibSse2", "MdePkg/Library/BaseMemoryLibSse2/BaseMemoryLibSse2.inf"),
        ("BaseSafeIntLib", "MdePkg/Library/BaseSafeIntLib/BaseSafeIntLib.inf"),
        ("BaseOrderedCollectionRedBlackTreeLib", "MdePkg/Library/BaseOrderedCollectionRedBlackTreeLib/BaseOrderedCollectionRedBlackTreeLib.inf"),
        ("BaseSynchronizationLib", "MdePkg/Library/BaseSynchronizationLib/BaseSynchronizationLib.inf"),
        ("BaseRngLib", "MdePkg/Library/BaseRngLib/BaseRngLib.inf"),
        ("BaseUefiDecompressLib", "MdePkg/Library/BaseUefiDecompressLib/BaseUefiDecompressLib.inf"),
        ("BasePeCoffLib", "MdePkg/Library/BasePeCoffLib/BasePeCoffLib.inf"),
        ("BasePeCoffGetEntryPointLib", "MdePkg/Library/BasePeCoffGetEntryPointLib/BasePeCoffGetEntryPointLib.inf"),
        ("BasePeCoffExtraActionLibNull", "MdePkg/Library/BasePeCoffExtraActionLibNull/BasePeCoffExtraActionLibNull.inf"),
        ("BaseExtractGuidedSectionLib", "MdePkg/Library/BaseExtractGuidedSectionLib/BaseExtractGuidedSectionLib.inf"),
        ("RegisterFilterLibNull", "MdePkg/Library/RegisterFilterLibNull/RegisterFilterLibNull.inf"),
        ("StackCheckLibNull", "MdePkg/Library/StackCheckLibNull/StackCheckLibNull.inf"),
        ("CcProbeLibNull", "MdePkg/Library/CcProbeLibNull/CcProbeLibNull.inf"),
        ("FvLib", "MdePkg/Library/FvLib/FvLib.inf"),
        ("TdxLib", "MdePkg/Library/TdxLib/TdxLib.inf"),
        ("JedecJep106Lib", "MdePkg/Library/JedecJep106Lib/JedecJep106Lib.inf"),
        ("LzmaCustomDecompressLib", "MdeModulePkg/Library/LzmaCustomDecompressLib/LzmaCustomDecompressLib.inf"),
    ]),
    ("02 - Hardware, PCI & IO", [
        ("BaseIoLibIntrinsic", "MdePkg/Library/BaseIoLibIntrinsic/BaseIoLibIntrinsic.inf"),
        ("BasePciCf8Lib", "MdePkg/Library/BasePciCf8Lib/BasePciCf8Lib.inf"),
        ("BasePciExpressLib", "MdePkg/Library/BasePciExpressLib/BasePciExpressLib.inf"),
        ("BasePciLibCf8", "MdePkg/Library/BasePciLibCf8/BasePciLibCf8.inf"),
        ("BasePciLibPciExpress", "MdePkg/Library/BasePciLibPciExpress/BasePciLibPciExpress.inf"),
        ("BasePciSegmentLibPci", "MdePkg/Library/BasePciSegmentLibPci/BasePciSegmentLibPci.inf"),
        ("UefiPciLibPciRootBridgeIo", "MdePkg/Library/UefiPciLibPciRootBridgeIo/UefiPciLibPciRootBridgeIo.inf"),
        ("UefiPciSegmentLibPciRootBridgeIo", "MdePkg/Library/UefiPciSegmentLibPciRootBridgeIo/UefiPciSegmentLibPciRootBridgeIo.inf"),
        ("BaseSerialPortLibNull", "MdePkg/Library/BaseSerialPortLibNull/BaseSerialPortLibNull.inf"),
        ("BaseSerialPortLib16550", "MdeModulePkg/Library/BaseSerialPortLib16550/BaseSerialPortLib16550.inf"),
        ("BaseSmbusLibNull", "MdePkg/Library/BaseSmbusLibNull/BaseSmbusLibNull.inf"),
        ("BaseTimerLibNullTemplate", "MdePkg/Library/BaseTimerLibNullTemplate/BaseTimerLibNullTemplate.inf"),
        ("SecPeiDxeTimerLibCpu", "MdePkg/Library/SecPeiDxeTimerLibCpu/SecPeiDxeTimerLibCpu.inf"),
        ("UefiScsiLib", "MdePkg/Library/UefiScsiLib/UefiScsiLib.inf"),
        ("UefiUsbLib", "MdePkg/Library/UefiUsbLib/UefiUsbLib.inf"),
        ("BaseS3IoLib", "MdePkg/Library/BaseS3IoLib/BaseS3IoLib.inf"),
        ("BaseS3PciLib", "MdePkg/Library/BaseS3PciLib/BaseS3PciLib.inf"),
        ("BaseS3PciSegmentLib", "MdePkg/Library/BaseS3PciSegmentLib/BaseS3PciSegmentLib.inf"),
        ("BaseS3SmbusLib", "MdePkg/Library/BaseS3SmbusLib/BaseS3SmbusLib.inf"),
        ("BaseS3StallLib", "MdePkg/Library/BaseS3StallLib/BaseS3StallLib.inf"),
    ]),
    ("03 - Debug & Print", [
        ("BasePrintLib", "MdePkg/Library/BasePrintLib/BasePrintLib.inf"),
        ("BaseDebugPrintErrorLevelLib", "MdePkg/Library/BaseDebugPrintErrorLevelLib/BaseDebugPrintErrorLevelLib.inf"),
        ("BaseDebugLibNull", "MdePkg/Library/BaseDebugLibNull/BaseDebugLibNull.inf"),
        ("BaseDebugLibSerialPort", "MdePkg/Library/BaseDebugLibSerialPort/BaseDebugLibSerialPort.inf"),
        ("UefiDebugLibConOut", "MdePkg/Library/UefiDebugLibConOut/UefiDebugLibConOut.inf"),
        ("UefiDebugLibStdErr", "MdePkg/Library/UefiDebugLibStdErr/UefiDebugLibStdErr.inf"),
        ("UefiDebugLibDebugPortProtocol", "MdePkg/Library/UefiDebugLibDebugPortProtocol/UefiDebugLibDebugPortProtocol.inf"),
        ("BasePostCodeLibPort80", "MdePkg/Library/BasePostCodeLibPort80/BasePostCodeLibPort80.inf"),
        ("BaseReportStatusCodeLibNull", "MdePkg/Library/BaseReportStatusCodeLibNull/BaseReportStatusCodeLibNull.inf"),
        ("BasePerformanceLibNull", "MdePkg/Library/BasePerformanceLibNull/BasePerformanceLibNull.inf"),
    ]),
    ("04 - UEFI Core & Services", [
        ("UefiLib", "MdePkg/Library/UefiLib/UefiLib.inf"),
        ("UefiBootServicesTableLib", "MdePkg/Library/UefiBootServicesTableLib/UefiBootServicesTableLib.inf"),
        ("UefiRuntimeServicesTableLib", "MdePkg/Library/UefiRuntimeServicesTableLib/UefiRuntimeServicesTableLib.inf"),
        ("UefiRuntimeLib", "MdePkg/Library/UefiRuntimeLib/UefiRuntimeLib.inf"),
        ("UefiMemoryLib", "MdePkg/Library/UefiMemoryLib/UefiMemoryLib.inf"),
        ("UefiMemoryAllocationLib", "MdePkg/Library/UefiMemoryAllocationLib/UefiMemoryAllocationLib.inf"),
        ("UefiDevicePathLib", "MdePkg/Library/UefiDevicePathLib/UefiDevicePathLib.inf"),
        ("UefiDevicePathLibDevicePathProtocol", "MdePkg/Library/UefiDevicePathLibDevicePathProtocol/UefiDevicePathLibDevicePathProtocol.inf"),
        ("UefiFileHandleLib", "MdePkg/Library/UefiFileHandleLib/UefiFileHandleLib.inf"),
        ("DxeServicesLib", "MdePkg/Library/DxeServicesLib/DxeServicesLib.inf"),
        ("DxeServicesTableLib", "MdePkg/Library/DxeServicesTableLib/DxeServicesTableLib.inf"),
        ("DxeHobLib", "MdePkg/Library/DxeHobLib/DxeHobLib.inf"),
        ("DxePcdLib", "MdePkg/Library/DxePcdLib/DxePcdLib.inf"),
        ("BasePcdLibNull", "MdePkg/Library/BasePcdLibNull/BasePcdLibNull.inf"),
        ("DxeHstiLib", "MdePkg/Library/DxeHstiLib/DxeHstiLib.inf"),
        ("DxeCrc32GuidedSectionExtractLib", "MdeModulePkg/Library/DxeCrc32GuidedSectionExtractLib/DxeCrc32GuidedSectionExtractLib.inf"),
        ("UefiBootManagerLib", "MdeModulePkg/Library/UefiBootManagerLib/UefiBootManagerLib.inf"),
        ("ImagePropertiesRecordLib", "MdeModulePkg/Library/ImagePropertiesRecordLib/ImagePropertiesRecordLib.inf"),
        ("DxeS3BootScriptLib", "MdeModulePkg/Library/PiDxeS3BootScriptLib/DxeS3BootScriptLib.inf"),
        ("DxeSecurityManagementLib", "MdeModulePkg/Library/DxeSecurityManagementLib/DxeSecurityManagementLib.inf"),
        ("BaseVariableFlashInfoLib", "MdeModulePkg/Library/BaseVariableFlashInfoLib/BaseVariableFlashInfoLib.inf"),
    ]),
    ("05 - Entry Points", [
        ("UefiApplicationEntryPoint", "MdePkg/Library/UefiApplicationEntryPoint/UefiApplicationEntryPoint.inf"),
        ("UefiDriverEntryPoint", "MdePkg/Library/UefiDriverEntryPoint/UefiDriverEntryPoint.inf"),
    ]),
    ("06 - UI, Graphics & HII", [
        ("UefiHiiLib", "MdeModulePkg/Library/UefiHiiLib/UefiHiiLib.inf"),
        ("UefiHiiServicesLib", "MdeModulePkg/Library/UefiHiiServicesLib/UefiHiiServicesLib.inf"),
        ("UefiSortLib", "MdeModulePkg/Library/UefiSortLib/UefiSortLib.inf"),
        ("BaseSortLib", "MdeModulePkg/Library/BaseSortLib/BaseSortLib.inf"),
        ("BaseBmpSupportLib", "MdeModulePkg/Library/BaseBmpSupportLib/BaseBmpSupportLib.inf"),
        ("FrameBufferBltLib", "MdeModulePkg/Library/FrameBufferBltLib/FrameBufferBltLib.inf"),
        ("BootLogoLib", "MdeModulePkg/Library/BootLogoLib/BootLogoLib.inf"),
        ("GptLib", "MdeModulePkg/Library/GptLib/GptLib.inf"),
        ("ResetUtilityLib", "MdeModulePkg/Library/ResetUtilityLib/ResetUtilityLib.inf"),
    ]),
    ("07 - Shell & Parsing", [
        ("UefiShellLib", "ShellPkg/Library/UefiShellLib/UefiShellLib.inf"),
        ("UefiShellCEntryLib", "ShellPkg/Library/UefiShellCEntryLib/UefiShellCEntryLib.inf"),
        ("UefiShellCommandLib", "ShellPkg/Library/UefiShellCommandLib/UefiShellCommandLib.inf"),
        ("UefiHandleParsingLib", "ShellPkg/Library/UefiHandleParsingLib/UefiHandleParsingLib.inf"),
        ("UefiShellAcpiViewCommandLib", "ShellPkg/Library/UefiShellAcpiViewCommandLib/UefiShellAcpiViewCommandLib.inf"),
        ("UefiShellBcfgCommandLib", "ShellPkg/Library/UefiShellBcfgCommandLib/UefiShellBcfgCommandLib.inf"),
        ("UefiShellDebug1CommandsLib", "ShellPkg/Library/UefiShellDebug1CommandsLib/UefiShellDebug1CommandsLib.inf"),
        ("UefiShellDriver1CommandsLib", "ShellPkg/Library/UefiShellDriver1CommandsLib/UefiShellDriver1CommandsLib.inf"),
        ("UefiShellInstall1CommandsLib", "ShellPkg/Library/UefiShellInstall1CommandsLib/UefiShellInstall1CommandsLib.inf"),
        ("UefiShellLevel1CommandsLib", "ShellPkg/Library/UefiShellLevel1CommandsLib/UefiShellLevel1CommandsLib.inf"),
        ("UefiShellLevel2CommandsLib", "ShellPkg/Library/UefiShellLevel2CommandsLib/UefiShellLevel2CommandsLib.inf"),
        ("UefiShellLevel3CommandsLib", "ShellPkg/Library/UefiShellLevel3CommandsLib/UefiShellLevel3CommandsLib.inf"),
        ("UefiShellNetwork1CommandsLib", "ShellPkg/Library/UefiShellNetwork1CommandsLib/UefiShellNetwork1CommandsLib.inf"),
        ("UefiShellNetwork2CommandsLib", "ShellPkg/Library/UefiShellNetwork2CommandsLib/UefiShellNetwork2CommandsLib.inf"),
    ]),
    ("08 - Crypto & OpenSSL", [
        ("IntrinsicLib", "CryptoPkg/Library/IntrinsicLib/IntrinsicLib.inf"),
        ("OpensslLib", "CryptoPkg/Library/OpensslLib/OpensslLibCrypto.inf"),
        ("BaseCryptLib", "CryptoPkg/Library/BaseCryptLib/BaseCryptLib.inf"),
        ("RuntimeCryptLib", "CryptoPkg/Library/BaseCryptLib/RuntimeCryptLib.inf"),
        ("PeiCryptLib", "CryptoPkg/Library/BaseCryptLib/PeiCryptLib.inf"),
        ("SecCryptLib", "CryptoPkg/Library/BaseCryptLib/SecCryptLib.inf"),
        ("SmmCryptLib", "CryptoPkg/Library/BaseCryptLib/SmmCryptLib.inf"),
        ("BaseHashApiLib", "CryptoPkg/Library/BaseHashApiLib/BaseHashApiLib.inf"),
        ("TlsLib", "CryptoPkg/Library/TlsLib/TlsLib.inf"),
    ]),
    ("09 - Glue & Compatibility", [
        ("GlueLib", None),  # Custom VisualUefiEx project
    ]),
    ("10 - PEI & SEC", [
        ("PeiCoreEntryPoint", "MdePkg/Library/PeiCoreEntryPoint/PeiCoreEntryPoint.inf"),
        ("PeimEntryPoint", "MdePkg/Library/PeimEntryPoint/PeimEntryPoint.inf"),
        ("PeiServicesLib", "MdePkg/Library/PeiServicesLib/PeiServicesLib.inf"),
        ("PeiServicesTablePointerLib", "MdePkg/Library/PeiServicesTablePointerLib/PeiServicesTablePointerLib.inf"),
        ("PeiServicesTablePointerLibIdt", "MdePkg/Library/PeiServicesTablePointerLibIdt/PeiServicesTablePointerLibIdt.inf"),
        ("PeiHobLib", "MdePkg/Library/PeiHobLib/PeiHobLib.inf"),
        ("PeiMemoryLib", "MdePkg/Library/PeiMemoryLib/PeiMemoryLib.inf"),
        ("PeiMemoryAllocationLib", "MdePkg/Library/PeiMemoryAllocationLib/PeiMemoryAllocationLib.inf"),
        ("PeiPcdLib", "MdePkg/Library/PeiPcdLib/PeiPcdLib.inf"),
        ("PeiIoLibCpuIo", "MdePkg/Library/PeiIoLibCpuIo/PeiIoLibCpuIo.inf"),
        ("PeiPciLibPciCfg2", "MdePkg/Library/PeiPciLibPciCfg2/PeiPciLibPciCfg2.inf"),
        ("PeiPciSegmentLibPciCfg2", "MdePkg/Library/PeiPciSegmentLibPciCfg2/PeiPciSegmentLibPciCfg2.inf"),
        ("PeiResourcePublicationLib", "MdePkg/Library/PeiResourcePublicationLib/PeiResourcePublicationLib.inf"),
        ("PeiRngLib", "MdePkg/Library/PeiRngLib/PeiRngLib.inf"),
        ("PeiExtractGuidedSectionLib", "MdePkg/Library/PeiExtractGuidedSectionLib/PeiExtractGuidedSectionLib.inf"),
        ("PeiSmbusLibSmbus2Ppi", "MdePkg/Library/PeiSmbusLibSmbus2Ppi/PeiSmbusLibSmbus2Ppi.inf"),
        ("PeiPerformanceLib", "MdeModulePkg/Library/PeiPerformanceLib/PeiPerformanceLib.inf"),
        ("PeiReportStatusCodeLib", "MdeModulePkg/Library/PeiReportStatusCodeLib/PeiReportStatusCodeLib.inf"),
        ("PeiResetSystemLib", "MdeModulePkg/Library/PeiResetSystemLib/PeiResetSystemLib.inf"),
        ("PeiDebugLibDebugPpi", "MdeModulePkg/Library/PeiDebugLibDebugPpi/PeiDebugLibDebugPpi.inf"),
        ("PeiDebugPrintHobLib", "MdeModulePkg/Library/PeiDebugPrintHobLib/PeiDebugPrintHobLib.inf"),
        ("BaseMemoryLibOptPei", "MdePkg/Library/BaseMemoryLibOptPei/BaseMemoryLibOptPei.inf"),
        ("PeiCrc32GuidedSectionExtractLib", "MdeModulePkg/Library/PeiCrc32GuidedSectionExtractLib/PeiCrc32GuidedSectionExtractLib.inf"),
        ("SmmLockBoxPeiLib", "MdeModulePkg/Library/SmmLockBoxLib/SmmLockBoxPeiLib.inf"),
    ]),
    ("11 - DXE Core & Runtime", [
        ("DxeCoreEntryPoint", "MdePkg/Library/DxeCoreEntryPoint/DxeCoreEntryPoint.inf"),
        ("DxeCoreHobLib", "MdePkg/Library/DxeCoreHobLib/DxeCoreHobLib.inf"),
        ("DxeCoreMemoryAllocationLib", "MdeModulePkg/Library/DxeCoreMemoryAllocationLib/DxeCoreMemoryAllocationLib.inf"),
        ("DxeCorePerformanceLib", "MdeModulePkg/Library/DxeCorePerformanceLib/DxeCorePerformanceLib.inf"),
        ("DxeExtractGuidedSectionLib", "MdePkg/Library/DxeExtractGuidedSectionLib/DxeExtractGuidedSectionLib.inf"),
        ("DxeIoLibCpuIo2", "MdePkg/Library/DxeIoLibCpuIo2/DxeIoLibCpuIo2.inf"),
        ("DxeRngLib", "MdePkg/Library/DxeRngLib/DxeRngLib.inf"),
        ("DxeSmbusLib", "MdePkg/Library/DxeSmbusLib/DxeSmbusLib.inf"),
        ("DxePerformanceLib", "MdeModulePkg/Library/DxePerformanceLib/DxePerformanceLib.inf"),
        ("DxeReportStatusCodeLib", "MdeModulePkg/Library/DxeReportStatusCodeLib/DxeReportStatusCodeLib.inf"),
        ("DxeResetSystemLib", "MdeModulePkg/Library/DxeResetSystemLib/DxeResetSystemLib.inf"),
        ("DxeRuntimeDebugLibSerialPort", "MdePkg/Library/DxeRuntimeDebugLibSerialPort/DxeRuntimeDebugLibSerialPort.inf"),
        ("DxeRuntimePciExpressLib", "MdePkg/Library/DxeRuntimePciExpressLib/DxeRuntimePciExpressLib.inf"),
        ("RuntimeDxeReportStatusCodeLib", "MdeModulePkg/Library/RuntimeDxeReportStatusCodeLib/RuntimeDxeReportStatusCodeLib.inf"),
        ("RuntimeResetSystemLib", "MdeModulePkg/Library/RuntimeResetSystemLib/RuntimeResetSystemLib.inf"),
        ("SmmLockBoxDxeLib", "MdeModulePkg/Library/SmmLockBoxLib/SmmLockBoxDxeLib.inf"),
    ]),
    ("12 - SMM & Standalone MM", [
        ("SmmServicesTableLib", "MdePkg/Library/SmmServicesTableLib/SmmServicesTableLib.inf"),
        ("SmmIoLib", "MdePkg/Library/SmmIoLib/SmmIoLib.inf"),
        ("SmmIoLibSmmCpuIo2", "MdePkg/Library/SmmIoLibSmmCpuIo2/SmmIoLibSmmCpuIo2.inf"),
        ("SmmMemLib", "MdePkg/Library/SmmMemLib/SmmMemLib.inf"),
        ("SmmMemoryAllocationLib", "MdePkg/Library/SmmMemoryAllocationLib/SmmMemoryAllocationLib.inf"),
        ("SmmPciExpressLib", "MdePkg/Library/SmmPciExpressLib/SmmPciExpressLib.inf"),
        ("SmmPciLibPciRootBridgeIo", "MdePkg/Library/SmmPciLibPciRootBridgeIo/SmmPciLibPciRootBridgeIo.inf"),
        ("SmmPeriodicSmiLib", "MdePkg/Library/SmmPeriodicSmiLib/SmmPeriodicSmiLib.inf"),
        ("SmmPerformanceLib", "MdeModulePkg/Library/SmmPerformanceLib/SmmPerformanceLib.inf"),
        ("SmmReportStatusCodeLib", "MdeModulePkg/Library/SmmReportStatusCodeLib/SmmReportStatusCodeLib.inf"),
        ("SmmCorePerformanceLib", "MdeModulePkg/Library/SmmCorePerformanceLib/SmmCorePerformanceLib.inf"),
        ("SmmSmiHandlerProfileLib", "MdeModulePkg/Library/SmmSmiHandlerProfileLib/SmmSmiHandlerProfileLib.inf"),
        ("MmServicesTableLib", "MdePkg/Library/MmServicesTableLib/MmServicesTableLib.inf"),
        ("StandaloneMmCoreEntryPoint", "MdePkg/Library/StandaloneMmCoreEntryPoint/StandaloneMmCoreEntryPoint.inf"),
        ("StandaloneMmDriverEntryPoint", "MdePkg/Library/StandaloneMmDriverEntryPoint/StandaloneMmDriverEntryPoint.inf"),
        ("StandaloneMmServicesTableLib", "MdePkg/Library/StandaloneMmServicesTableLib/StandaloneMmServicesTableLib.inf"),
        ("SmmLockBoxSmmLib", "MdeModulePkg/Library/SmmLockBoxLib/SmmLockBoxSmmLib.inf"),
        ("SmmLockBoxStandaloneMmLib", "MdeModulePkg/Library/SmmLockBoxLib/SmmLockBoxStandaloneMmLib.inf"),
    ]),
    ("13 - Network", [
        ("DxeDpcLib", "NetworkPkg/Library/DxeDpcLib/DxeDpcLib.inf"),
        ("DxeHttpIoLib", "NetworkPkg/Library/DxeHttpIoLib/DxeHttpIoLib.inf"),
        ("DxeHttpLib", "NetworkPkg/Library/DxeHttpLib/DxeHttpLib.inf"),
        ("DxeIpIoLib", "NetworkPkg/Library/DxeIpIoLib/DxeIpIoLib.inf"),
        ("DxeNetLib", "NetworkPkg/Library/DxeNetLib/DxeNetLib.inf"),
        ("DxeTcpIoLib", "NetworkPkg/Library/DxeTcpIoLib/DxeTcpIoLib.inf"),
        ("DxeUdpIoLib", "NetworkPkg/Library/DxeUdpIoLib/DxeUdpIoLib.inf"),
    ]),
    ("14 - Security & TPM", [
        ("Tpm2CommandLib", "SecurityPkg/Library/Tpm2CommandLib/Tpm2CommandLib.inf"),
        ("Tpm2HelpLib", "SecurityPkg/Library/Tpm2HelpLib/Tpm2HelpLib.inf"),
        ("Tpm2DeviceLibTcg2", "SecurityPkg/Library/Tpm2DeviceLibTcg2/Tpm2DeviceLibTcg2.inf"),
        ("Tpm2DeviceLibDTpm", "SecurityPkg/Library/Tpm2DeviceLibDTpm/Tpm2DeviceLibDTpm.inf"),
        ("Tpm12CommandLib", "SecurityPkg/Library/Tpm12CommandLib/Tpm12CommandLib.inf"),
        ("Tpm12DeviceLibTcg", "SecurityPkg/Library/Tpm12DeviceLibTcg/Tpm12DeviceLibTcg.inf"),
        ("Tpm12DeviceLibDTpm", "SecurityPkg/Library/Tpm12DeviceLibDTpm/Tpm12DeviceLibDTpm.inf"),
        ("TpmCommLib", "SecurityPkg/Library/TpmCommLib/TpmCommLib.inf"),
        ("TcgStorageCoreLib", "SecurityPkg/Library/TcgStorageCoreLib/TcgStorageCoreLib.inf"),
        ("TcgStorageOpalLib", "SecurityPkg/Library/TcgStorageOpalLib/TcgStorageOpalLib.inf"),
        ("TcgEventLogRecordLib", "SecurityPkg/Library/TcgEventLogRecordLib/TcgEventLogRecordLib.inf"),
        ("SecureBootVariableLib", "SecurityPkg/Library/SecureBootVariableLib/SecureBootVariableLib.inf"),
        ("SecureBootVariableProvisionLib", "SecurityPkg/Library/SecureBootVariableProvisionLib/SecureBootVariableProvisionLib.inf"),
    ]),
    ("15 - CPU & APIC", [
        ("BaseXApicLib", "UefiCpuPkg/Library/BaseXApicLib/BaseXApicLib.inf"),
        ("BaseXApicX2ApicLib", "UefiCpuPkg/Library/BaseXApicX2ApicLib/BaseXApicX2ApicLib.inf"),
        ("MtrrLib", "UefiCpuPkg/Library/MtrrLib/MtrrLib.inf"),
        ("CpuPageTableLib", "UefiCpuPkg/Library/CpuPageTableLib/CpuPageTableLib.inf"),
        ("MicrocodeLib", "UefiCpuPkg/Library/MicrocodeLib/MicrocodeLib.inf"),
        ("DxeCpuCacheInfoLib", "UefiCpuPkg/Library/CpuCacheInfoLib/DxeCpuCacheInfoLib.inf"),
        ("PeiCpuCacheInfoLib", "UefiCpuPkg/Library/CpuCacheInfoLib/PeiCpuCacheInfoLib.inf"),
        ("DxeMpInitLib", "UefiCpuPkg/Library/MpInitLib/DxeMpInitLib.inf"),
        ("PeiMpInitLib", "UefiCpuPkg/Library/MpInitLib/PeiMpInitLib.inf"),
        ("MpInitLibUp", "UefiCpuPkg/Library/MpInitLibUp/MpInitLibUp.inf"),
        ("DxeCpuExceptionHandlerLib", "UefiCpuPkg/Library/CpuExceptionHandlerLib/DxeCpuExceptionHandlerLib.inf"),
        ("PeiCpuExceptionHandlerLib", "UefiCpuPkg/Library/CpuExceptionHandlerLib/PeiCpuExceptionHandlerLib.inf"),
        ("SecPeiCpuExceptionHandlerLib", "UefiCpuPkg/Library/CpuExceptionHandlerLib/SecPeiCpuExceptionHandlerLib.inf"),
        ("SmmCpuExceptionHandlerLib", "UefiCpuPkg/Library/CpuExceptionHandlerLib/SmmCpuExceptionHandlerLib.inf"),
        ("CpuCommonFeaturesLib", "UefiCpuPkg/Library/CpuCommonFeaturesLib/CpuCommonFeaturesLib.inf"),
        ("DxeRegisterCpuFeaturesLib", "UefiCpuPkg/Library/RegisterCpuFeaturesLib/DxeRegisterCpuFeaturesLib.inf"),
        ("PeiRegisterCpuFeaturesLib", "UefiCpuPkg/Library/RegisterCpuFeaturesLib/PeiRegisterCpuFeaturesLib.inf"),
        ("SecPeiDxeTimerLibUefiCpu", "UefiCpuPkg/Library/SecPeiDxeTimerLibUefiCpu/SecPeiDxeTimerLibUefiCpu.inf"),
        ("SmmCpuFeaturesLib", "UefiCpuPkg/Library/SmmCpuFeaturesLib/SmmCpuFeaturesLib.inf"),
        ("SmmCpuRendezvousLib", "UefiCpuPkg/Library/SmmCpuRendezvousLib/SmmCpuRendezvousLib.inf"),
        ("SmmCpuSyncLib", "UefiCpuPkg/Library/SmmCpuSyncLib/SmmCpuSyncLib.inf"),
        ("SmmRelocationLib", "UefiCpuPkg/Library/SmmRelocationLib/SmmRelocationLib.inf"),
        ("IntelMmSaveStateLib", "UefiCpuPkg/Library/MmSaveStateLib/IntelMmSaveStateLib.inf"),
        ("AmdMmSaveStateLib", "UefiCpuPkg/Library/MmSaveStateLib/AmdMmSaveStateLib.inf"),
        ("MmUnblockMemoryLib", "UefiCpuPkg/Library/MmUnblockMemoryLib/MmUnblockMemoryLib.inf"),
    ]),
]

# Deterministic GUID generator
NAMESPACE = uuid.UUID("7DEFAA61-169C-48B9-95B8-410B5493033B")
def make_guid(name: str) -> str:
    return "{" + str(uuid.uuid5(NAMESPACE, f"VisualUefiEx:{name}")).upper() + "}"

def parse_inf(inf_path: Path):
    """Parse an EDK2 .inf file for X64/MSFT sources and DEFINE macros."""
    text = inf_path.read_text(encoding="utf-8", errors="ignore")
    section = None
    defines = {}
    sources_c = []
    sources_nasm = []
    seen = set()

    for raw_line in text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            continue

        sec_low = section.lower() if section else ""

        if sec_low == "defines":
            m = re.match(r"DEFINE\s+(\S+)\s*=\s*(.*)", line)
            if m:
                defines[m.group(1)] = m.group(2).strip()
            continue

        # Accept Sources, Sources.common, Sources.X64, or comma-separated lists containing common/x64
        sec_parts = [s.strip().lower() for s in section.split(",")] if section else []
        if any(sp in ("sources", "sources.common", "sources.x64") for sp in sec_parts):
            parts = [p.strip() for p in line.split("|")]
            src = parts[0]
            toolchain = parts[1].upper() if len(parts) > 1 else ""
            if toolchain and toolchain not in ("MSFT", "ALL"):
                continue
            # Expand $(VAR)
            for k, v in defines.items():
                src = src.replace(f"$({k})", v)
            full_path = (inf_path.parent / src).resolve()
            if not full_path.exists():
                continue
            # Exclude Thunk16.nasm (requires C preprocessing before NASM; legacy 16-bit real-mode thunk)
            if full_path.name.lower() == "thunk16.nasm":
                continue
            ext = full_path.suffix.lower()
            if ext not in (".c", ".nasm"):
                continue
            norm = str(full_path).lower()
            if norm in seen:
                continue
            seen.add(norm)
            rel_to_edk2 = full_path.relative_to(EDK2_DIR).as_posix().replace("/", "\\")
            edk_ref = f"$(EDK_PATH)\\{rel_to_edk2}"
            if ext == ".c":
                sources_c.append(edk_ref)
            elif ext == ".nasm":
                sources_nasm.append(edk_ref)

    return sources_c, sources_nasm

def extra_config_for(name: str):
    """Per-library extra include paths, preprocessor defines, warnings, and WPO overrides."""
    extra_inc = []
    extra_defs = []
    extra_opts = []
    undef_defs = []
    wpo = False
    use_nasm = False

    if name == "OpensslLib":
        extra_inc = [
            r"$(EDK_PATH)\CryptoPkg\Library\Include",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\OpensslGen",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\OpensslGen\include",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\OpensslGen\providers\common\include",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl\include",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl\crypto",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl\crypto\include",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl\crypto\modes",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl\providers",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl\providers\common\include",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl\providers\implementations\include",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl\providers\fips\include",
        ]
        extra_defs = [
            "L_ENDIAN",
            "OPENSSL_SMALL_FOOTPRINT",
            "_CRT_SECURE_NO_DEPRECATE",
            "_CRT_NONSTDC_NO_DEPRECATE",
            "EDK2_OPENSSL_NOEC=1",
            "OPENSSL_NO_ASM",
            "NDEBUG",
        ]
        undef_defs = ["_WIN32", "_WIN64", "_MSC_VER"]
        extra_opts = [
            "/wd4090 /wd4130 /wd4132 /wd4133 /wd4146 /wd4189 /wd4210",
            "/wd4244 /wd4245 /wd4267 /wd4305 /wd4306 /wd4310 /wd4311",
            "/wd4319 /wd4389 /wd4700 /wd4701 /wd4702 /wd4706 /wd4819",
        ]
    elif name in ("BaseCryptLib", "RuntimeCryptLib", "PeiCryptLib", "SecCryptLib", "SmmCryptLib"):
        extra_inc = [
            r"$(EDK_PATH)\CryptoPkg\Library\Include",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\OpensslGen\include",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl\include",
            r"$(EDK_PATH)\CryptoPkg\Library\BaseCryptLib",
        ]
        extra_opts = ["/Oi- /wd4090 /wd4133 /wd4244 /wd4267 /wd4306 /wd4701 /wd4706 /wd4819"]
    elif name == "BaseHashApiLib":
        extra_inc = [
            r"$(EDK_PATH)\CryptoPkg\Library\Include",
            r"$(EDK_PATH)\CryptoPkg\Include",
        ]
        extra_opts = ["/wd4100 /wd4189 /wd4244 /wd4267"]
    elif name == "IntrinsicLib":
        extra_opts = ["/Oi- /wd4244 /wd4267"]
    elif name in ("BaseLib", "BaseMemoryLib", "BaseMemoryLibRepStr", "BaseMemoryLibOptDxe", "BaseMemoryLibSse2", "BaseCpuLib", "BaseCacheMaintenanceLib", "BaseSynchronizationLib", "BaseIoLibIntrinsic", "BaseRngLib", "SecPeiDxeTimerLibCpu"):
        extra_opts = ["/wd4244 /wd4267 /wd4306 /wd4701 /wd4702 /wd4100 /wd4189"]
    else:
        extra_opts = ["/wd4100 /wd4189 /wd4244 /wd4267 /wd4306 /wd4701 /wd4702"]

    if name == "BaseLib":
        extra_inc.append(r"$(EDK_PATH)\MdePkg\Library\BaseLib")
    if name == "BaseSynchronizationLib":
        extra_inc.append(r"$(EDK_PATH)\MdePkg\Library\BaseSynchronizationLib")
    if name == "BaseRngLib":
        extra_inc.append(r"$(EDK_PATH)\MdePkg\Library\BaseRngLib")
    if name == "BaseMemoryLibOptPei":
        extra_inc.append(r"$(EDK_PATH)\MdePkg\Library\BaseMemoryLibOptPei")
    if name == "BaseMemoryLibOptDxe":
        extra_inc.append(r"$(EDK_PATH)\MdePkg\Library\BaseMemoryLibOptDxe")
    if name == "BaseMemoryLibRepStr":
        extra_inc.append(r"$(EDK_PATH)\MdePkg\Library\BaseMemoryLibRepStr")
    if name == "BaseMemoryLibSse2":
        extra_inc.append(r"$(EDK_PATH)\MdePkg\Library\BaseMemoryLibSse2")
    if name in ("UefiHiiLib", "UefiHiiServicesLib"):
        extra_inc.append(r"$(EDK_PATH)\MdeModulePkg\Include")
    if name == "BaseSerialPortLib16550":
        extra_inc.append(r"$(EDK_PATH)\MdeModulePkg\Include")
    if name == "UefiHandleParsingLib":
        extra_inc.extend([
            r"$(EDK_PATH)\ShellPkg\Include",
            r"$(EDK_PATH)\ShellPkg\Library\UefiHandleParsingLib",
        ])
    if name in (
        "UefiShellLib",
        "UefiShellCommandLib",
        "UefiShellAcpiViewCommandLib",
        "UefiShellBcfgCommandLib",
        "UefiShellDebug1CommandsLib",
        "UefiShellDriver1CommandsLib",
        "UefiShellInstall1CommandsLib",
        "UefiShellLevel1CommandsLib",
        "UefiShellLevel2CommandsLib",
        "UefiShellLevel3CommandsLib",
        "UefiShellNetwork1CommandsLib",
        "UefiShellNetwork2CommandsLib",
    ):
        extra_inc.append(r"$(EDK_PATH)\ShellPkg\Include")
        extra_inc.append(rf"$(EDK_PATH)\ShellPkg\Library\{name}")
    if name == "LzmaCustomDecompressLib":
        extra_inc.extend([
            r"$(EDK_PATH)\MdeModulePkg\Library\LzmaCustomDecompressLib",
            r"$(EDK_PATH)\MdeModulePkg\Library\LzmaCustomDecompressLib\Sdk\C",
        ])
    if name == "TlsLib":
        extra_inc.extend([
            r"$(EDK_PATH)\CryptoPkg\Library\Include",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\OpensslGen\include",
            r"$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl\include",
            r"$(EDK_PATH)\CryptoPkg\Library\TlsLib",
        ])
    if name in ("DxeCpuCacheInfoLib", "PeiCpuCacheInfoLib"):
        extra_inc.append(r"$(EDK_PATH)\UefiCpuPkg\Library\CpuCacheInfoLib")
    if name in ("DxeCpuExceptionHandlerLib", "PeiCpuExceptionHandlerLib", "SecPeiCpuExceptionHandlerLib", "SmmCpuExceptionHandlerLib"):
        extra_inc.extend([
            r"$(EDK_PATH)\UefiCpuPkg\Library\CpuExceptionHandlerLib",
            r"$(EDK_PATH)\UefiCpuPkg\Library\CpuExceptionHandlerLib\X64",
        ])
    if name in ("DxeMpInitLib", "PeiMpInitLib"):
        extra_inc.append(r"$(EDK_PATH)\UefiCpuPkg\Library\MpInitLib")
    if name == "SmmRelocationLib":
        extra_inc.append(r"$(EDK_PATH)\UefiCpuPkg\Library\SmmRelocationLib")

    return extra_inc, extra_defs, undef_defs, extra_opts, wpo

def _decode_uni_text(raw: bytes) -> str:
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        return raw.decode("utf-16", errors="ignore")
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw.decode("utf-8-sig", errors="ignore")
    if b"\x00" in raw[:100]:
        return raw.decode("utf-16-le", errors="ignore")
    return raw.decode("utf-8", errors="ignore")

def _unescape_uni_str(s: str) -> str:
    out = []
    i = 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            nxt = s[i + 1]
            if nxt == "n":
                out.append("\n")
            elif nxt == "r":
                out.append("\r")
            elif nxt == "t":
                out.append("\t")
            elif nxt == '"':
                out.append('"')
            elif nxt == "\\":
                out.append("\\")
            else:
                out.append(nxt)
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)

def parse_uni_files(uni_paths: list) -> list:
    """Return ordered list of (token_name, en_us_string) from .uni files."""
    entries = {}
    order = []
    str_re = re.compile(r'^\s*#string\s+(\S+)\s+#language\s+(\S+)\s+(.*)$')
    lang_re = re.compile(r'^\s*#language\s+(\S+)\s+(.*)$')
    cur_token = None
    cur_lang = None
    cur_chunks = []

    def flush():
        nonlocal cur_token, cur_lang, cur_chunks
        if cur_token and cur_lang and cur_lang.lower() in ("en-us", "eng", "en"):
            val = _unescape_uni_str("".join(cur_chunks))
            if cur_token not in entries:
                order.append(cur_token)
            entries[cur_token] = val
        cur_chunks = []

    for up in uni_paths:
        text = _decode_uni_text(up.read_bytes())
        for raw_line in text.splitlines():
            line = ""
            in_q = False
            esc = False
            idx = 0
            while idx < len(raw_line):
                ch = raw_line[idx]
                if esc:
                    line += ch
                    esc = False
                elif ch == "\\" and in_q:
                    line += ch
                    esc = True
                elif ch == '"':
                    in_q = not in_q
                    line += ch
                elif not in_q and raw_line[idx:idx+2] == "//":
                    break
                else:
                    line += ch
                idx += 1
            line = line.strip()
            if not line or line.startswith("/=#") or line.startswith("#langdef"):
                continue

            m = str_re.match(line)
            if m:
                flush()
                cur_token, cur_lang, rest = m.group(1), m.group(2), m.group(3).strip()
                if rest.startswith('"') and rest.endswith('"') and len(rest) >= 2:
                    cur_chunks.append(rest[1:-1])
                continue

            m2 = lang_re.match(line)
            if m2 and cur_token:
                flush()
                cur_lang, rest = m2.group(1), m2.group(2).strip()
                if rest.startswith('"') and rest.endswith('"') and len(rest) >= 2:
                    cur_chunks.append(rest[1:-1])
                continue

            if cur_token and line.startswith('"') and line.endswith('"') and len(line) >= 2:
                cur_chunks.append(line[1:-1])

        flush()
        cur_token = None
        cur_lang = None

    return [(tok, entries[tok]) for tok in order]

def generate_uni_autogen(name: str, inf_path: Path, proj_dir: Path):
    """Generate AutoGenStr.h and AutoGenStr.c for libraries with .uni files."""
    uni_paths = sorted(inf_path.parent.rglob("*.uni"))
    if not uni_paths:
        return False
    tokens = parse_uni_files(uni_paths)
    if not tokens:
        return False

    lang_ascii = b"en-US\x00"
    hdr_size = 4 + 4 + 4 + 32 + 2 + len(lang_ascii)  # 52 bytes
    blocks = bytearray()
    blocks.append(0x14)  # EFI_HII_SIBT_STRING_UCS2
    blocks.extend("English\x00".encode("utf-16-le"))
    for _, text in tokens:
        blocks.append(0x14)  # EFI_HII_SIBT_STRING_UCS2
        blocks.extend((text + "\x00").encode("utf-16-le"))
    blocks.append(0x00)  # EFI_HII_SIBT_END

    pkg_len = hdr_size + len(blocks)
    pkg = bytearray()
    pkg.extend(struct.pack("<I", 4 + pkg_len))
    pkg.extend(struct.pack("<I", (pkg_len & 0x00FFFFFF) | (0x04 << 24)))
    pkg.extend(struct.pack("<I", hdr_size))
    pkg.extend(struct.pack("<I", hdr_size))
    pkg.extend(b"\x00" * 32)
    pkg.extend(struct.pack("<H", 1))
    pkg.extend(lang_ascii)
    pkg.extend(blocks)

    h_lines = [
        "#pragma once",
        "#ifndef STRING_TOKEN",
        "#define STRING_TOKEN(t) t",
        "#endif",
        f"extern UINT8 {name}Strings[];",
    ]
    # Emit extern EFI_GUID declarations from [Guids] and [Protocols] in the .inf
    inf_text = inf_path.read_text(encoding="utf-8", errors="ignore")
    sec = None
    seen_guids = set()
    for raw_line in inf_text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            sec = line[1:-1].strip().lower()
            continue
        if sec in ("guids", "protocols"):
            gname = line.split("|", 1)[0].strip()
            if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", gname) and gname not in seen_guids:
                seen_guids.add(gname)
                h_lines.append(f"extern EFI_GUID {gname};")
    for idx, (tok, _) in enumerate(tokens, start=2):
        h_lines.append(f"#define {tok} 0x{idx:04X}")
    (proj_dir / "AutoGenStr.h").write_text("\n".join(h_lines) + "\n", encoding="utf-8")

    c_lines = [
        "#include <Uefi.h>",
        f"UINT8 {name}Strings[] = {{",
    ]
    for i in range(0, len(pkg), 16):
        chunk = ", ".join(f"0x{b:02X}" for b in pkg[i:i+16])
        c_lines.append(f"  {chunk},")
    c_lines.append("};")
    (proj_dir / "AutoGenStr.c").write_text("\n".join(c_lines) + "\n", encoding="utf-8")
    return True

def write_vcxproj(name: str, proj_guid: str, sources_c: list, sources_nasm: list, inf_path: Path = None):
    proj_dir = OUT_DIR / name
    proj_dir.mkdir(parents=True, exist_ok=True)
    has_uni = generate_uni_autogen(name, inf_path, proj_dir) if inf_path is not None else False
    if has_uni:
        sources_c = list(sources_c) + ["AutoGenStr.c"]
    extra_inc, extra_defs, undef_defs, extra_opts, wpo = extra_config_for(name)
    has_nasm = len(sources_nasm) > 0

    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<Project DefaultTargets="Build" ToolsVersion="14.0" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">',
        '  <ItemGroup Label="ProjectConfigurations">',
        '    <ProjectConfiguration Include="Release|x64">',
        '      <Configuration>Release</Configuration>',
        '      <Platform>x64</Platform>',
        '    </ProjectConfiguration>',
        '  </ItemGroup>',
        '  <PropertyGroup Label="Globals">',
        '    <Keyword>Win32Proj</Keyword>',
        f'    <ProjectGuid>{proj_guid}</ProjectGuid>',
        '    <WindowsTargetPlatformVersion>10.0</WindowsTargetPlatformVersion>',
        f'    <ProjectName>{name}</ProjectName>',
        '  </PropertyGroup>',
        '  <Import Project="$(VCTargetsPath)\\Microsoft.Cpp.Default.props" />',
        '  <Import Project="$(SolutionDir)edk2.default.props" />',
        '  <Import Project="$(VCTargetsPath)\\Microsoft.Cpp.props" />',
    ]
    if has_nasm:
        lines.append('  <Import Project="$(SolutionDir)MSBuild\\nasm.props" />')
    lines.extend([
        '  <Import Project="$(SolutionDir)edk2.props" />',
        '  <Import Project="$(VCTargetsPath)\\Microsoft.Cpp.targets" />',
    ])
    if has_nasm:
        lines.append('  <Import Project="$(SolutionDir)MSBuild\\nasm.targets" />')

    if extra_inc:
        inc_str = ";".join(extra_inc) + ";$(IncludePath)"
        lines.extend([
            '  <PropertyGroup>',
            f'    <IncludePath>{inc_str}</IncludePath>',
            '  </PropertyGroup>',
        ])

    lines.append('  <ItemDefinitionGroup Condition="\'$(Configuration)|$(Platform)\'==\'Release|x64\'">')
    lines.append('    <ClCompile>')
    lines.append(f'      <WholeProgramOptimization>{"true" if wpo else "false"}</WholeProgramOptimization>')
    if name in ("BaseCryptLib", "RuntimeCryptLib", "PeiCryptLib", "SecCryptLib", "SmmCryptLib", "IntrinsicLib"):
        lines.append('      <IntrinsicFunctions>false</IntrinsicFunctions>')
    if name in ("BaseCryptLib", "PeiCryptLib", "SmmCryptLib", "SmmIoLib", "SmmMemLib", "MmUnblockMemoryLib", "SecureBootVariableProvisionLib", "SmmCpuFeaturesLib", "DxeMpInitLib", "PeiMpInitLib", "DxeCpuExceptionHandlerLib", "PeiCpuExceptionHandlerLib", "SecPeiCpuExceptionHandlerLib", "SmmCpuExceptionHandlerLib", "SmmRelocationLib"):
        lines.append('      <ForcedIncludeFiles>$(SolutionDir)GlueLib\\vshacks.h;$(EDK_PATH)\\MdePkg\\Include\\Pi\\PiDxeCis.h;$(EDK_PATH)\\MdePkg\\Include\\Pi\\PiPeiCis.h;$(EDK_PATH)\\MdePkg\\Include\\Pi\\PiMmCis.h;$(EDK_PATH)\\MdePkg\\Include\\Pi\\PiStatusCode.h</ForcedIncludeFiles>')
    elif name == "PeiReportStatusCodeLib":
        lines.append('      <ForcedIncludeFiles>$(SolutionDir)GlueLib\\vshacks.h;$(EDK_PATH)\\MdePkg\\Include\\PiPei.h</ForcedIncludeFiles>')
    elif has_uni:
        lines.append('      <ForcedIncludeFiles>$(SolutionDir)GlueLib\\vshacks.h;$(ProjectDir)AutoGenStr.h</ForcedIncludeFiles>')
    if extra_defs:
        lines.append(f'      <PreprocessorDefinitions>{";".join(extra_defs)};%(PreprocessorDefinitions)</PreprocessorDefinitions>')
    if undef_defs:
        lines.append(f'      <UndefinePreprocessorDefinitions>{";".join(undef_defs)}</UndefinePreprocessorDefinitions>')
    if extra_opts:
        lines.append(f'      <AdditionalOptions>{" ".join(extra_opts)} %(AdditionalOptions)</AdditionalOptions>')
    lines.append('    </ClCompile>')
    if has_nasm:
        lines.extend([
            '    <NASM>',
            '      <IncludePaths>$(EDK_PATH)\\MdePkg\\Include;$(EDK_PATH)\\MdePkg\\Include\\X64;$(EDK_PATH)\\MdePkg\\Library\\BaseLib\\X64;$(EDK_PATH)\\UefiCpuPkg\\Include;$(EDK_PATH)\\UefiCpuPkg\\Library\\MpInitLib;$(EDK_PATH)\\UefiCpuPkg\\Library\\MpInitLib\\X64;$(EDK_PATH)\\UefiCpuPkg\\Library\\SmmRelocationLib\\X64;%(IncludePaths)</IncludePaths>',
            '      <PreprocessorDefinitions>%(PreprocessorDefinitions)</PreprocessorDefinitions>',
            '    </NASM>',
        ])
    lines.append('  </ItemDefinitionGroup>')

    if sources_c:
        stem_counts = {}
        for s in sources_c:
            st = Path(s).stem.lower()
            stem_counts[st] = stem_counts.get(st, 0) + 1
        seen_stems = set()
        lines.append('  <ItemGroup>')
        for idx, s in enumerate(sources_c):
            st = Path(s).stem.lower()
            if stem_counts[st] > 1 and st in seen_stems:
                lines.append(f'    <ClCompile Include="{s}">')
                lines.append(f'      <ObjectFileName>$(IntDir){idx}_{Path(s).stem}.obj</ObjectFileName>')
                lines.append('    </ClCompile>')
            else:
                seen_stems.add(st)
                lines.append(f'    <ClCompile Include="{s}" />')
        lines.append('  </ItemGroup>')

    if sources_nasm:
        lines.append('  <ItemGroup>')
        for s in sources_nasm:
            lines.append(f'    <NASM Include="{s}" />')
        lines.append('  </ItemGroup>')

    lines.append('</Project>')
    (proj_dir / f"{name}.vcxproj").write_text("\n".join(lines) + "\n", encoding="utf-8")

def write_props():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # EDK-II/edk2.default.props
    (OUT_DIR / "edk2.default.props").write_text(r'''<?xml version="1.0" encoding="utf-8"?>
<Project ToolsVersion="4.0" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
  <ImportGroup Label="PropertySheets" />
  <PropertyGroup Label="UserMacros">
    <EDK_PATH>$(SolutionDir)..\edk2</EDK_PATH>
    <OPENSSL_PATH>$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl</OPENSSL_PATH>
  </PropertyGroup>
  <PropertyGroup>
    <IncludePath>$(EDK_PATH)\MdePkg\Include;$(EDK_PATH)\MdePkg\Include\X64;$(EDK_PATH)\MdeModulePkg\Include;$(EDK_PATH)\ShellPkg\Include;$(EDK_PATH)\CryptoPkg\Include;$(EDK_PATH)\NetworkPkg\Include;$(EDK_PATH)\SecurityPkg\Include;$(EDK_PATH)\UefiCpuPkg\Include;$(OPENSSL_PATH)\include</IncludePath>
  </PropertyGroup>
  <PropertyGroup Label="Configuration">
    <ConfigurationType>StaticLibrary</ConfigurationType>
    <UseDebugLibraries>false</UseDebugLibraries>
    <PlatformToolset>$(DefaultPlatformToolset)</PlatformToolset>
    <WholeProgramOptimization>false</WholeProgramOptimization>
    <CharacterSet>Unicode</CharacterSet>
  </PropertyGroup>
  <ItemGroup>
    <BuildMacro Include="EDK_PATH">
      <Value>$(EDK_PATH)</Value>
      <EnvironmentVariable>true</EnvironmentVariable>
    </BuildMacro>
    <BuildMacro Include="OPENSSL_PATH">
      <Value>$(OPENSSL_PATH)</Value>
      <EnvironmentVariable>true</EnvironmentVariable>
    </BuildMacro>
  </ItemGroup>
  <ItemDefinitionGroup>
    <ClCompile>
      <PreprocessorDefinitions>MDEPKG_NDEBUG;%(PreprocessorDefinitions)</PreprocessorDefinitions>
      <DebugInformationFormat>None</DebugInformationFormat>
    </ClCompile>
  </ItemDefinitionGroup>
</Project>
''', encoding="utf-8")

    # EDK-II/edk2.props
    (OUT_DIR / "edk2.props").write_text(r'''<?xml version="1.0" encoding="utf-8"?>
<Project ToolsVersion="4.0" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
  <ImportGroup Label="PropertySheets" />
  <PropertyGroup>
    <GenerateManifest />
    <IntDir>$(SolutionDir)$(Platform)\$(Configuration)\obj\$(TargetName)\</IntDir>
    <OutDir>$(SolutionDir)$(Platform)\$(Configuration)\</OutDir>
  </PropertyGroup>
  <ItemDefinitionGroup>
    <ClCompile>
      <WholeProgramOptimization>false</WholeProgramOptimization>
      <WarningLevel>Level4</WarningLevel>
      <TreatWarningAsError>false</TreatWarningAsError>
      <MultiProcessorCompilation>true</MultiProcessorCompilation>
      <Optimization>MinSpace</Optimization>
      <IntrinsicFunctions>true</IntrinsicFunctions>
      <OmitFramePointers>true</OmitFramePointers>
      <InlineFunctionExpansion>AnySuitable</InlineFunctionExpansion>
      <ExceptionHandling>SyncCThrow</ExceptionHandling>
      <BufferSecurityCheck>false</BufferSecurityCheck>
      <ControlFlowGuard>false</ControlFlowGuard>
      <FunctionLevelLinking>true</FunctionLevelLinking>
      <ForcedIncludeFiles>$(SolutionDir)GlueLib\vshacks.h</ForcedIncludeFiles>
      <CallingConvention />
      <TreatWChar_tAsBuiltInType>false</TreatWChar_tAsBuiltInType>
      <StringPooling>true</StringPooling>
      <RuntimeTypeInfo>false</RuntimeTypeInfo>
      <ForceConformanceInForLoopScope />
      <AdditionalOptions>/Gs32768 %(AdditionalOptions)</AdditionalOptions>
      <ErrorReporting />
      <FloatingPointModel />
      <PreprocessorDefinitions>MDEPKG_NDEBUG;%(PreprocessorDefinitions)</PreprocessorDefinitions>
      <DebugInformationFormat>None</DebugInformationFormat>
    </ClCompile>
    <Link>
      <AdditionalDependencies />
      <IgnoreAllDefaultLibraries>true</IgnoreAllDefaultLibraries>
      <GenerateDebugInformation>false</GenerateDebugInformation>
      <SubSystem>EFI Boot Service Driver</SubSystem>
      <Driver>Driver</Driver>
      <OptimizeReferences>true</OptimizeReferences>
      <EnableCOMDATFolding />
      <LinkTimeCodeGeneration>UseLinkTimeCodeGeneration</LinkTimeCodeGeneration>
      <BaseAddress>0</BaseAddress>
      <SectionAlignment>32</SectionAlignment>
      <ImageHasSafeExceptionHandlers>false</ImageHasSafeExceptionHandlers>
      <RegisterOutput>true</RegisterOutput>
      <RandomizedBaseAddress />
      <DataExecutionPrevention />
      <ManifestFile />
      <AllowIsolation />
      <EnableUAC />
      <UACExecutionLevel />
      <UACUIAccess />
      <TypeLibraryResourceID />
      <AdditionalOptions>/OPT:ICF /IGNORE:4001 /IGNORE:4254 /IGNORE:4281 %(AdditionalOptions)</AdditionalOptions>
      <MergeSections>.rdata=.data</MergeSections>
      <SpecifySectionAttributes>.pdata,D</SpecifySectionAttributes>
      <LinkErrorReporting />
      <ProfileGuidedDatabase />
    </Link>
  </ItemDefinitionGroup>
</Project>
''', encoding="utf-8")

    # props/VisualUefi.default.props (uses VISUALUEFI_ROOT)
    PROPS_DIR.mkdir(parents=True, exist_ok=True)
    (PROPS_DIR / "VisualUefi.default.props").write_text(r'''<?xml version="1.0" encoding="utf-8"?>
<Project ToolsVersion="4.0" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
  <ImportGroup Label="PropertySheets" />
  <PropertyGroup Label="UserMacros">
    <EDK_PATH>$(VISUALUEFI_ROOT)\edk2</EDK_PATH>
    <OPENSSL_PATH>$(EDK_PATH)\CryptoPkg\Library\OpensslLib\openssl</OPENSSL_PATH>
  </PropertyGroup>
  <PropertyGroup>
    <IncludePath>$(EDK_PATH)\MdePkg\Include;$(EDK_PATH)\MdePkg\Include\X64;$(EDK_PATH)\MdeModulePkg\Include;$(EDK_PATH)\ShellPkg\Include;$(EDK_PATH)\CryptoPkg\Include;$(EDK_PATH)\NetworkPkg\Include;$(EDK_PATH)\SecurityPkg\Include;$(EDK_PATH)\UefiCpuPkg\Include;$(OPENSSL_PATH)\include</IncludePath>
    <LibraryPath>$(VISUALUEFI_ROOT)\EDK-II\$(Platform)\$(Configuration)</LibraryPath>
  </PropertyGroup>
  <PropertyGroup Label="Configuration">
    <ConfigurationType>Application</ConfigurationType>
    <UseDebugLibraries>false</UseDebugLibraries>
    <PlatformToolset Condition="'$(PlatformToolset)' == ''">$(DefaultPlatformToolset)</PlatformToolset>
    <WholeProgramOptimization>true</WholeProgramOptimization>
    <CharacterSet>Unicode</CharacterSet>
  </PropertyGroup>
  <ItemGroup>
    <BuildMacro Include="EDK_PATH">
      <Value>$(EDK_PATH)</Value>
      <EnvironmentVariable>true</EnvironmentVariable>
    </BuildMacro>
    <BuildMacro Include="OPENSSL_PATH">
      <Value>$(OPENSSL_PATH)</Value>
      <EnvironmentVariable>true</EnvironmentVariable>
    </BuildMacro>
  </ItemGroup>
</Project>
''', encoding="utf-8")

    # props/VisualUefi.props (uses VISUALUEFI_ROOT)
    (PROPS_DIR / "VisualUefi.props").write_text(r'''<?xml version="1.0" encoding="utf-8"?>
<Project ToolsVersion="4.0" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
  <ImportGroup Label="PropertySheets" />
  <PropertyGroup>
    <GenerateManifest />
    <IntDir>$(SolutionDir)$(Platform)\$(Configuration)\obj\$(ProjectName)\</IntDir>
    <OutDir>$(SolutionDir)$(Platform)\$(Configuration)\</OutDir>
    <TargetExt>.efi</TargetExt>
  </PropertyGroup>
  <PropertyGroup>
    <LocalDebuggerCommand>$(VISUALUEFI_ROOT)\debugger\qemu.exe</LocalDebuggerCommand>
    <LocalDebuggerCommandArguments>-name "VisualUefiEx Debugger" -drive file=OVMF_CODE-need-smm.fd,if=pflash,format=raw,unit=0,readonly=on -drive file=OVMF_VARS-need-smm.fd,if=pflash,format=raw,unit=1 -drive file=fat:rw:$(SolutionDir)$(Platform)\$(Configuration)\,media=disk,if=virtio,format=raw -drive file=UefiShell.iso,format=raw -netdev user,id=net0 -device virtio-net-pci,netdev=net0 -m 512 -machine q35,smm=on -nodefaults -vga std -global driver=cfi.pflash01,property=secure,value=on -global ICH9-LPC.disable_s3=1</LocalDebuggerCommandArguments>
    <LocalDebuggerWorkingDirectory>$(VISUALUEFI_ROOT)\debugger</LocalDebuggerWorkingDirectory>
    <LocalDebuggerDebuggerType>Script</LocalDebuggerDebuggerType>
    <DebuggerFlavor>WindowsLocalDebugger</DebuggerFlavor>
  </PropertyGroup>
  <ItemDefinitionGroup>
    <ClCompile>
      <WholeProgramOptimization>true</WholeProgramOptimization>
      <WarningLevel>Level4</WarningLevel>
      <TreatWarningAsError>true</TreatWarningAsError>
      <MultiProcessorCompilation>true</MultiProcessorCompilation>
      <Optimization>MinSpace</Optimization>
      <IntrinsicFunctions>true</IntrinsicFunctions>
      <OmitFramePointers>true</OmitFramePointers>
      <InlineFunctionExpansion>AnySuitable</InlineFunctionExpansion>
      <ExceptionHandling>SyncCThrow</ExceptionHandling>
      <BufferSecurityCheck>false</BufferSecurityCheck>
      <ControlFlowGuard>false</ControlFlowGuard>
      <FunctionLevelLinking>true</FunctionLevelLinking>
      <ForcedIncludeFiles>$(VISUALUEFI_ROOT)\EDK-II\GlueLib\vshacks.h</ForcedIncludeFiles>
      <CallingConvention />
      <TreatWChar_tAsBuiltInType>false</TreatWChar_tAsBuiltInType>
      <StringPooling>true</StringPooling>
      <RuntimeTypeInfo>false</RuntimeTypeInfo>
      <ForceConformanceInForLoopScope />
      <AdditionalOptions Condition="'$(UseClangCl)'!='true'">/Gs32768 %(AdditionalOptions)</AdditionalOptions>
      <AdditionalOptions Condition="'$(UseClangCl)'=='true'">-mno-stack-arg-probe /Gs32768 %(AdditionalOptions)</AdditionalOptions>
      <ErrorReporting />
      <FloatingPointModel />
      <DebugInformationFormat Condition="'$(UseClangCl)'=='true'">OldStyle</DebugInformationFormat>
    </ClCompile>
    <Link>
      <IgnoreAllDefaultLibraries>true</IgnoreAllDefaultLibraries>
      <AdditionalDependencies>UefiHiiLib.lib;UefiHiiServicesLib.lib;UefiSortLib.lib;UefiShellLib.lib;GlueLib.lib;BaseLib.lib;BaseDebugPrintErrorLevelLib.lib;BasePrintLib.lib;UefiLib.lib;UefiBootServicesTableLib.lib;UefiRuntimeServicesTableLib.lib;UefiDevicePathLibDevicePathProtocol.lib;UefiDebugLibConOut.lib;UefiMemoryLib.lib;UefiMemoryAllocationLib.lib;BaseSynchronizationLib.lib;UefiFileHandleLib.lib</AdditionalDependencies>
      <GenerateDebugInformation Condition="'$(UseLldLink)'!='true'">DebugFastLink</GenerateDebugInformation>
      <GenerateDebugInformation Condition="'$(UseLldLink)'=='true'">DebugFull</GenerateDebugInformation>
      <SubSystem>EFI Boot Service Driver</SubSystem>
      <Driver>Driver</Driver>
      <OptimizeReferences>true</OptimizeReferences>
      <EnableCOMDATFolding />
      <LinkTimeCodeGeneration>UseFastLinkTimeCodeGeneration</LinkTimeCodeGeneration>
      <BaseAddress>0</BaseAddress>
      <SectionAlignment>32</SectionAlignment>
      <ImageHasSafeExceptionHandlers>false</ImageHasSafeExceptionHandlers>
      <RandomizedBaseAddress />
      <DataExecutionPrevention />
      <ManifestFile />
      <AllowIsolation />
      <EnableUAC />
      <UACExecutionLevel />
      <UACUIAccess />
      <TypeLibraryResourceID />
      <AdditionalOptions>/OPT:ICF=10 /IGNORE:4001 /IGNORE:4254 /IGNORE:4281 %(AdditionalOptions)</AdditionalOptions>
      <MergeSections>.rdata=.data</MergeSections>
      <SpecifySectionAttributes>.xdata,D</SpecifySectionAttributes>
      <LinkErrorReporting />
      <ProfileGuidedDatabase />
      <EntryPointSymbol>EfiMain</EntryPointSymbol>
    </Link>
  </ItemDefinitionGroup>
</Project>
''', encoding="utf-8")

def write_gluelib(proj_guid: str):
    glue_dir = OUT_DIR / "GlueLib"
    glue_dir.mkdir(parents=True, exist_ok=True)

    # Copy MSBuild rules (nasm.props, nasm.targets, nasm.xml)
    msbuild_dst = OUT_DIR / "MSBuild"
    msbuild_dst.mkdir(parents=True, exist_ok=True)
    for f in (RES_DIR / "MSBuild").iterdir():
        if f.is_file():
            shutil.copy2(f, msbuild_dst / f.name)

    # Copy GlueLib C sources and vshacks.h from resources/GlueLib
    for f in ("initlib.c", "guid.c", "pcd.c", "vshacks.h"):
        shutil.copy2(RES_DIR / "GlueLib" / f, glue_dir / f)

    # Copy vshacks.nasm to BaseLib/vshacks.nasm for MSBuild/nasm.props
    baselib_dir = OUT_DIR / "BaseLib"
    baselib_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(RES_DIR / "GlueLib" / "vshacks.nasm", baselib_dir / "vshacks.nasm")

    # GlueLib.vcxproj
    (glue_dir / "GlueLib.vcxproj").write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<Project DefaultTargets="Build" ToolsVersion="14.0" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
  <ItemGroup Label="ProjectConfigurations">
    <ProjectConfiguration Include="Release|x64">
      <Configuration>Release</Configuration>
      <Platform>x64</Platform>
    </ProjectConfiguration>
  </ItemGroup>
  <PropertyGroup Label="Globals">
    <ProjectGuid>{proj_guid}</ProjectGuid>
    <Keyword>Win32Proj</Keyword>
    <WindowsTargetPlatformVersion>10.0</WindowsTargetPlatformVersion>
    <ProjectName>GlueLib</ProjectName>
  </PropertyGroup>
  <Import Project="$(VCTargetsPath)\\Microsoft.Cpp.Default.props" />
  <Import Project="$(SolutionDir)edk2.default.props" />
  <Import Project="$(VCTargetsPath)\\Microsoft.Cpp.props" />
  <Import Project="$(SolutionDir)edk2.props" />
  <Import Project="$(VCTargetsPath)\\Microsoft.Cpp.targets" />
  <ItemDefinitionGroup Condition="'$(Configuration)|$(Platform)'=='Release|x64'">
    <ClCompile>
      <WholeProgramOptimization>false</WholeProgramOptimization>
      <AdditionalOptions>/wd4100 /wd4189 /wd4244 /wd4267 %(AdditionalOptions)</AdditionalOptions>
    </ClCompile>
  </ItemDefinitionGroup>
  <ItemGroup>
    <ClCompile Include="initlib.c" />
    <ClCompile Include="guid.c" />
    <ClCompile Include="pcd.c" />
  </ItemGroup>
  <ItemGroup>
    <ClInclude Include="vshacks.h" />
  </ItemGroup>
</Project>
''', encoding="utf-8")

def main():
    write_props()

    folder_guid_type = "{2150E333-8FDC-42A3-9474-1A3956D46DE8}"
    cpp_guid_type = "{8BC9CEB8-8B4A-11D0-8D11-00A0C91BC942}"

    sln_projects = []
    sln_configs = []
    sln_nested = []

    skipped = []
    created = 0

    for folder_name, libs in FOLDERS:
        f_guid = make_guid(f"FOLDER:{folder_name}")
        sln_projects.append(f'Project("{folder_guid_type}") = "{folder_name}", "{folder_name}", "{f_guid}"\nEndProject')

        for lib_name, inf_rel in libs:
            p_guid = make_guid(lib_name)
            if inf_rel is None:
                write_gluelib(p_guid)
            else:
                inf_path = EDK2_DIR / inf_rel
                if not inf_path.exists():
                    skipped.append((lib_name, inf_rel))
                    continue
                sources_c, sources_nasm = parse_inf(inf_path)
                if not sources_c and not sources_nasm:
                    skipped.append((lib_name, f"{inf_rel} (no x64/MSFT sources)"))
                    continue
                write_vcxproj(lib_name, p_guid, sources_c, sources_nasm, inf_path)

            dep_section = ""
            if lib_name in ("BaseCryptLib", "RuntimeCryptLib", "PeiCryptLib", "SecCryptLib", "SmmCryptLib"):
                ossl_guid = make_guid("OpensslLib")
                dep_section = (
                    "\tProjectSection(ProjectDependencies) = postProject\n"
                    f"\t\t{ossl_guid} = {ossl_guid}\n"
                    "\tEndProjectSection\n"
                )
            sln_projects.append(
                f'Project("{cpp_guid_type}") = "{lib_name}", "{lib_name}\\{lib_name}.vcxproj", "{p_guid}"\n'
                f'{dep_section}EndProject'
            )
            sln_configs.append(f"\t\t{p_guid}.Release|x64.ActiveCfg = Release|x64")
            sln_configs.append(f"\t\t{p_guid}.Release|x64.Build.0 = Release|x64")
            sln_nested.append(f"\t\t{p_guid} = {f_guid}")
            created += 1

    sln_text = (
        "\nMicrosoft Visual Studio Solution File, Format Version 12.00\n"
        "# Visual Studio Version 17\n"
        "VisualStudioVersion = 17.0.31903.59\n"
        "MinimumVisualStudioVersion = 10.0.40219.1\n"
        + "\n".join(sln_projects) + "\n"
        "Global\n"
        "\tGlobalSection(SolutionConfigurationPlatforms) = preSolution\n"
        "\t\tRelease|x64 = Release|x64\n"
        "\tEndGlobalSection\n"
        "\tGlobalSection(ProjectConfigurationPlatforms) = postSolution\n"
        + "\n".join(sln_configs) + "\n"
        "\tEndGlobalSection\n"
        "\tGlobalSection(SolutionProperties) = preSolution\n"
        "\t\tHideSolutionNode = FALSE\n"
        "\tEndGlobalSection\n"
        "\tGlobalSection(NestedProjects) = preSolution\n"
        + "\n".join(sln_nested) + "\n"
        "\tEndGlobalSection\n"
        "EndGlobal\n"
    )
    (OUT_DIR / "EDK-II.sln").write_text(sln_text, encoding="utf-8")

    print(f"Generated {created} projects in EDK-II.sln!")
    if skipped:
        print("Skipped:")
        for s in skipped:
            print("  -", s)

if __name__ == "__main__":
    main()
