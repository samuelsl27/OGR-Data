; SPDX-License-Identifier: AGPL-3.0-or-later
; Inno Setup script of the OGR Data installer (spec 044). Run it through
; packaging/build.py, which passes the version and the folders:
;   ISCC /DAppVersion=0.1.1 /DSourceDir=<staged program folder>
;        /DOutputDir=<build\release> /DOutputName=<file name without .exe>
;        /DIconFile=<ogr-data.ico> /DWizardImages=<bmp,…> /DWizardSmallImages=<bmp,…>
;        ogr-data.iss
; The staged folder is the one of the portable .zip (spec 043): the program,
; LICENSE.txt, THIRD-PARTY-NOTICES.md and README.txt.

#ifndef AppVersion
  #error AppVersion is not defined: run packaging/build.py
#endif
#ifndef SourceDir
  #error SourceDir is not defined: run packaging/build.py
#endif
#ifndef OutputDir
  #error OutputDir is not defined: run packaging/build.py
#endif
#ifndef OutputName
  #error OutputName is not defined: run packaging/build.py
#endif
#ifndef IconFile
  #error IconFile is not defined: run packaging/build.py
#endif
#ifndef WizardImages
  #error WizardImages is not defined: run packaging/build.py
#endif
#ifndef WizardSmallImages
  #error WizardSmallImages is not defined: run packaging/build.py
#endif

#define AppName "OGR Data"
#define ExeName "OGR Data.exe"
; Never change it: it is how a new version finds the installed one (RF-9).
#define AppGuid "7F47095F-B48B-4D33-B275-3B3369294EB4"
#define ProgId "OGRData.Project"

[Setup]
AppId={{{#AppGuid}}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=Samuel Sáez López (UPCT)
AppPublisherURL=https://opengeorock.org
AppSupportURL=https://github.com/samuelsl27/OGR-Data/issues
AppUpdatesURL=https://github.com/samuelsl27/OGR-Data/releases
AppCopyright=© 2026 Samuel Sáez López — AGPL-3.0-or-later
VersionInfoVersion={#AppVersion}
UninstallDisplayName={#AppName}
UninstallDisplayIcon={app}\{#ExeName}
; spec 044 RF-2: the wizard asks "all users" (asks for elevation) or "only me"
; (does not); a silent install is for all users unless /CURRENTUSER (RF-12).
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog commandline
DefaultDirName={autopf}\{#AppName}
DisableProgramGroupPage=yes
; spec 044 RF-3: Windows' interface language picks the wizard's, English by default
ShowLanguageDialog=no
LanguageDetectionMethod=uilanguage
; spec 044 RF-14: the AGPL in the wizard
LicenseFile={#SourceDir}\LICENSE.txt
ChangesAssociations=yes
CloseApplications=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
WizardStyle=modern
SetupIconFile={#IconFile}
; spec 045: the OGR Data icon in the wizard, one file per screen scale (Inno picks it)
WizardImageFile={#WizardImages}
WizardSmallImageFile={#WizardSmallImages}
OutputDir={#OutputDir}
OutputBaseFilename={#OutputName}
Compression=lzma2/max
SolidCompression=yes

; English first: it is the language when Windows' is neither of the two (RF-3)
[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[CustomMessages]
en.ProjectFileType=OGR Data project
es.ProjectFileType=Proyecto de OGR Data
en.NewerInstalled=OGR Data %1 is already installed, newer than this installer (%2). Uninstall it first to install an older version.
es.NewerInstalled=Ya está instalado OGR Data %1, más nuevo que este instalador (%2). Desinstálelo antes para instalar una versión anterior.

; spec 044 RF-5: the desktop shortcut only when asked for
[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

; spec 044 RF-4
[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#ExeName}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#ExeName}"; Tasks: desktopicon

; spec 044 RF-6: .ogrdata opens with the program; HKA follows the install mode
; (HKLM for all users, HKCU for the current one), and uninstalling removes it (RF-11)
[Registry]
Root: HKA; Subkey: "Software\Classes\.ogrdata"; ValueType: string; ValueName: ""; ValueData: "{#ProgId}"; Flags: uninsdeletevalue
Root: HKA; Subkey: "Software\Classes\.ogrdata\OpenWithProgids"; ValueType: string; ValueName: "{#ProgId}"; ValueData: ""; Flags: uninsdeletevalue
Root: HKA; Subkey: "Software\Classes\{#ProgId}"; ValueType: string; ValueName: ""; ValueData: "{cm:ProjectFileType}"; Flags: uninsdeletekey
Root: HKA; Subkey: "Software\Classes\{#ProgId}\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\{#ExeName},0"
Root: HKA; Subkey: "Software\Classes\{#ProgId}\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#ExeName}"" ""%1"""
Root: HKA; Subkey: "Software\Classes\Applications\{#ExeName}\SupportedTypes"; ValueType: string; ValueName: ".ogrdata"; ValueData: ""; Flags: uninsdeletekey

[Run]
Filename: "{app}\{#ExeName}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[Code]
// spec 044 RF-10: never install over a newer version (of either install mode).
const
  UninstallKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{{#AppGuid}}_is1';

function NewerVersionIn(RootKey: Integer; var Found: String): Boolean;
var
  Installed, Mine: Int64;
begin
  Result := False;
  if RegQueryStringValue(RootKey, UninstallKey, 'DisplayVersion', Found) then
    if StrToVersion(Found, Installed) and StrToVersion('{#AppVersion}', Mine) then
      Result := ComparePackedVersion(Installed, Mine) > 0;
end;

function InitializeSetup(): Boolean;
var
  Found: String;
begin
  Result := True;
  if NewerVersionIn(HKLM64, Found) or NewerVersionIn(HKCU, Found) then
  begin
    SuppressibleMsgBox(FmtMessage(CustomMessage('NewerInstalled'), [Found, '{#AppVersion}']),
      mbError, MB_OK, IDOK);
    Result := False;
  end;
end;
