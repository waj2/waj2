; ==========================================================
;  VB Quick Menu - Inno Setup installer script
;  Requires: Inno Setup 6+ (https://jrsoftware.org/isdl.php)
;  Build with:  iscc build_tools\installer.iss
; ==========================================================

#define MyAppName       "VB Quick Menu"
#define MyAppShortName  "VBQuickMenu"
#define MyAppVersion    "1.0.0"
#define MyAppPublisher  "VB Quick Menu"
#define MyAppExeName    "VBQuickMenu.exe"
#define MyAppURL        ""

[Setup]
AppId={{7C4B0C6E-1B95-4C11-9CDE-2D6E45E7A101}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppShortName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=..\dist_installer
OutputBaseFilename=VBQuickMenu-Setup-{#MyAppVersion}
SetupIconFile=..\resources\icons\app.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesInstallIn64BitMode=x64
MinVersion=10.0

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "arabic";  MessagesFile: "compiler:Languages\Arabic.isl"

[Tasks]
Name: "desktopicon";  Description: "Create a &desktop shortcut"; GroupDescription: "Additional shortcuts:"
Name: "quicklaunchicon"; Description: "Create a &Quick Launch shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked
Name: "startmenu";    Description: "Create a &Start Menu shortcut"; GroupDescription: "Additional shortcuts:"

[Files]
; Adjust the source below depending on onefile vs folder build.
; ONEFILE:
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
; FOLDER build (uncomment if using ONEFILE=False in the spec):
; Source: "..\dist\VBQuickMenu\*";  DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: startmenu
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: quicklaunchicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; User data (%APPDATA%\VBQuickMenu) is intentionally preserved on uninstall.
; If you want to remove it too, uncomment the next line.
; Type: filesandordirs; Name: "{userappdata}\VBQuickMenu"
