#define AppName "Holy War"
#define AppPublisher "Holy War Team"
#define AppExeName "HolyWar.exe"
#ifndef AppVersion
  #define AppVersion "0.0.2"
#endif

[Setup]
SetupIconFile=..\web_concept\holywar.ico
AppId={{9B11A38C-9033-4CF0-8F25-33E819E4BA7A}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={localappdata}\Programs\Holy War
DisableDirPage=no
DefaultGroupName=Holy War
UninstallDisplayIcon={app}\{#AppExeName}
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
Uninstallable=not IsPackageCheck
DisableProgramGroupPage=yes
OutputDir=dist
OutputBaseFilename=HolyWar-Setup-{#AppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "italian"; MessagesFile: "compiler:Languages\Italian.isl"

[Tasks]
Name: "desktopicon"; Description: "Crea un collegamento sul desktop"; GroupDescription: "Collegamenti aggiuntivi:"

[Files]
Source: "..\dist\release\HolyWar\_internal\certifi\cacert.pem"; DestDir: "{app}\_internal\certifi"; Flags: ignoreversion
Source: "..\dist\release\HolyWar\*"; Excludes: "eos.settings.json,*.pdb,*.log,*.key,*.pem,*.pfx,.env*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "vendor\MicrosoftEdgeWebview2Setup.exe"; DestDir: "{tmp}"; Flags: deleteafterinstall; Check: not IsWebView2Installed

[Icons]
Name: "{code:ShortcutFolder|start}\Holy War"; Filename: "{app}\{#AppExeName}"; WorkingDir: "{app}"; IconFilename: "{app}\{#AppExeName}"; IconIndex: 0; AppUserModelID: "HolyWar.Game.Windows"
Name: "{code:ShortcutFolder|desktop}\Holy War"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon; WorkingDir: "{app}"; IconFilename: "{app}\{#AppExeName}"; IconIndex: 0; AppUserModelID: "HolyWar.Game.Windows"

[Run]
Filename: "{tmp}\MicrosoftEdgeWebview2Setup.exe"; Parameters: "/silent /install"; StatusMsg: "Installazione di Microsoft WebView2..."; Flags: waituntilterminated; Check: not IsWebView2Installed
Filename: "{app}\{#AppExeName}"; Description: "Avvia Holy War"; Flags: nowait postinstall skipifsilent; WorkingDir: "{app}"

Filename: "{app}\{#AppExeName}"; Flags: nowait skipifnotsilent; WorkingDir: "{app}"; Check: IsGameUpdate

[UninstallDelete]
Type: filesandordirs; Name: "{localappdata}\Temp\HolyWar"

[Code]
function IsPackageCheck: Boolean;
begin
  Result := ExpandConstant('{param:HOLYWARCHECK|0}') = '1';
end;

function ShortcutFolder(Kind: String): String;
begin
  if IsPackageCheck then
    Result := ExpandConstant('{app}') + '\check-links\' + Kind
  else if Kind = 'desktop' then
    Result := ExpandConstant('{autodesktop}')
  else
    Result := ExpandConstant('{autoprograms}');
end;

function IsGameUpdate: Boolean;
begin
  Result := not IsPackageCheck and (ExpandConstant('{param:HOLYWARUPDATE|0}') = '1');
end;

function IsWebView2Installed: Boolean;
var
  Version: String;
  RuntimeKey: String;
begin
  RuntimeKey := 'SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}';
  Result := IsPackageCheck or
    (RegQueryStringValue(HKLM32, RuntimeKey, 'pv', Version) and
      (Version <> '') and (Version <> '0.0.0.0')) or
    (RegQueryStringValue(HKCU, RuntimeKey, 'pv', Version) and
      (Version <> '') and (Version <> '0.0.0.0'));
end;
