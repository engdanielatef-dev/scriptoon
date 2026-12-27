[Setup]
AppId={{6E0B7E0C-6B0B-4C39-9C2E-5C1F1F0A51D1}
AppName=Scriptoon
AppVersion=0.1
AppVerName=Scriptoon 0.1
DefaultDirName={autopf}\Scriptoon
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\Scriptoon.exe
LicenseFile=..\LICENSE
OutputDir=..\dist
OutputBaseFilename=Scriptoon-Windows-Setup
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern
[Tasks]
Name: desktopicon; Description: "{cm:CreateDesktopIcon}"
[Files]
Source: "..\dist\Scriptoon\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
[Icons]
Name: "{autoprograms}\Scriptoon"; Filename: "{app}\Scriptoon.exe"
Name: "{autodesktop}\Scriptoon"; Filename: "{app}\Scriptoon.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\Scriptoon.exe"; Description: "{cm:LaunchProgram,Scriptoon}"; Flags: nowait postinstall skipifsilent
