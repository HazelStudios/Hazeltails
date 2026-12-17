; Compile with: ISCC /DAppVersion=0.1.0 installer\hazeltails.iss
; Needs the PyInstaller output in dist\Hazeltails

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{EE6BF65E-7F9E-49C7-9502-F6D14C4D01EF}
AppName=Hazeltails
AppVersion={#AppVersion}
AppPublisher=HazelStudios
AppPublisherURL=https://github.com/HazelStudios/Hazeltails
VersionInfoVersion={#AppVersion}
DefaultDirName={autopf}\Hazeltails
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=..\LICENSE
SetupIconFile=hazeltails.ico
UninstallDisplayIcon={app}\Hazeltails.exe
OutputDir=..\dist
; The web page links to this name
OutputBaseFilename=HazeltailsSetup
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; Files that a newer version no longer has
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "..\dist\Hazeltails\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs
Source: "..\LICENSE"; DestDir: "{app}"; DestName: "LICENSE.txt"; Flags: ignoreversion
Source: "..\LICENSE-ASSETS"; DestDir: "{app}"; DestName: "LICENSE-ASSETS.txt"; Flags: ignoreversion
Source: "..\THIRD_PARTY_NOTICES.md"; DestDir: "{app}"; DestName: "THIRD_PARTY_NOTICES.txt"; Flags: ignoreversion
Source: "LGPL-2.1.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Hazeltails"; Filename: "{app}\Hazeltails.exe"
Name: "{autodesktop}\Hazeltails"; Filename: "{app}\Hazeltails.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Hazeltails.exe"; Description: "{cm:LaunchProgram,Hazeltails}"; Flags: nowait postinstall skipifsilent
