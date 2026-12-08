[Setup]
AppName=Lana's Plugins for Thonny
AppVersion=1.0.0
AppPublisher=Lana
VersionInfoVersion=1.0.0.0
VersionInfoCompany=Lana
VersionInfoDescription=Lana's Plugins Installer for Thonny
VersionInfoProductName=Lana's Plugins
VersionInfoProductVersion=1.0.0
VersionInfoCopyright=Copyright (C) 2026 Lana
DefaultDirName={userappdata}\Thonny\plugins
DisableDirPage=yes
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputBaseFilename=thonny-vscode-suite-setup
SetupIconFile=logo.ico


[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "id"; MessagesFile: "compiler:Languages\Indonesian.isl"
[InstallDelete]
Type: filesandordirs; Name: "{code:GetPluginDir}\thonnycontrib\suite"
Type: filesandordirs; Name: "{code:GetPluginDir}\thonnycontrib\autosave"
Type: filesandordirs; Name: "{code:GetPluginDir}\thonnycontrib\codesnap"
Type: filesandordirs; Name: "{code:GetPluginDir}\thonnycontrib\discord_rpc"
Type: filesandordirs; Name: "{code:GetPluginDir}\thonnycontrib\drag-and-drop"
Type: filesandordirs; Name: "{code:GetPluginDir}\thonnycontrib\minimap_vscode"
Type: filesandordirs; Name: "{code:GetPluginDir}\thonnycontrib\shell-vscode"
Type: filesandordirs; Name: "{code:GetPluginDir}\thonnycontrib\thonny_linter"
Type: filesandordirs; Name: "{code:GetPluginDir}\thonnycontrib\vscode_dup"
Type: filesandordirs; Name: "{code:GetPluginDir}\thonnycontrib\vscode_editing"
Type: filesandordirs; Name: "{code:GetPluginDir}\thonnycontrib\vscode_find"
Type: filesandordirs; Name: "{code:GetPluginDir}\thonnycontrib\vscode_theme"

[Files]
; Paket gabungan Lana's Plugins (berisi semua plugin + UI Lana's Plugins)
Source: "src\suite\*"; DestDir: "{code:GetPluginDir}\thonnycontrib\suite"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"

; Dependensi Discord RPC
Source: "depends\pypresence\*"; DestDir: "{code:GetPluginDir}\pypresence"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"
Source: "depends\pypresence-4.6.2.dist-info\*"; DestDir: "{code:GetPluginDir}\pypresence-4.6.2.dist-info"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"

; Dependensi Drag and Drop
Source: "depends\tkinterdnd2\*"; DestDir: "{code:GetPluginDir}\tkinterdnd2"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"
Source: "depends\tkinterdnd2-0.6.3.dist-info\*"; DestDir: "{code:GetPluginDir}\tkinterdnd2-0.6.3.dist-info"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"

; Dependensi VS Code Terminal (khusus CPython 3.14 x64)
Source: "depends\pyte\*"; DestDir: "{code:GetPluginDir}\pyte"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Check: IsShellSupported
Source: "depends\pyte-0.8.2.dist-info\*"; DestDir: "{code:GetPluginDir}\pyte-0.8.2.dist-info"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Check: IsShellSupported
Source: "depends\winpty\*"; DestDir: "{code:GetPluginDir}\winpty"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Check: IsShellSupported
Source: "depends\pywinpty-3.0.5.dist-info\*"; DestDir: "{code:GetPluginDir}\pywinpty-3.0.5.dist-info"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Check: IsShellSupported
Source: "depends\wcwidth\*"; DestDir: "{code:GetPluginDir}\wcwidth"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Check: IsShellSupported
Source: "depends\wcwidth-0.9.2.dist-info\*"; DestDir: "{code:GetPluginDir}\wcwidth-0.9.2.dist-info"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Check: IsShellSupported

[Code]
function GetPluginPythonDir(): String;
var
  Base, BestName: String;
  FindRec: TFindRec;
  Best, Cur: Integer;
begin
  Base := ExpandConstant('{userappdata}\Thonny\plugins');
  BestName := 'Python314';
  Best := 0;
  if FindFirst(Base + '\Python*', FindRec) then
  begin
    try
      repeat
        if (FindRec.Attributes and FILE_ATTRIBUTE_DIRECTORY) <> 0 then
        begin
          Cur := StrToIntDef(Copy(FindRec.Name, 7, 10), 0);
          if Cur > Best then
          begin
            Best := Cur;
            BestName := FindRec.Name;
          end;
        end;
      until not FindNext(FindRec);
    finally
      FindClose(FindRec);
    end;
  end;
  Result := Base + '\' + BestName;
end;

function GetPluginDir(Param: String): String;
begin
  Result := GetPluginPythonDir() + '\site-packages';
end;

function IsShellSupported(): Boolean;
begin
  Result := IsWin64 and (ExtractFileName(GetPluginPythonDir()) = 'Python314');
end;

function InitializeSetup(): Boolean;
begin
  Result := True;
  if not DirExists(ExpandConstant('{userappdata}\Thonny')) then
    Result := MsgBox('Folder Thonny tidak ditemukan. Jalankan Thonny minimal sekali, lalu ulangi. Lanjutkan tetap?', mbConfirmation, MB_YESNO) = IDYES;
end;
