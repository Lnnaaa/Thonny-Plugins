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
OutputBaseFilename=thonny-vscode-plugins-setup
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

[Types]
Name: "full"; Description: "Install All Plugins"
Name: "custom"; Description: "Custom Selection"; Flags: iscustom

[Components]
Name: "vscode_editing"; Description: "VS Code Editing Plugin"; Types: full custom
Name: "vscode_find"; Description: "VS Code Find Plugin"; Types: full custom
Name: "vscode_theme"; Description: "VS Code Theme Plugin"; Types: full custom
Name: "autosave"; Description: "Auto Save Plugin"; Types: full custom
Name: "discord_rpc"; Description: "Discord RPC Plugin (includes pypresence)"; Types: full custom
Name: "drag_and_drop"; Description: "Drag and Drop Plugin (includes tkinterdnd2)"; Types: full custom
Name: "minimap_vscode"; Description: "VS Code Minimap Plugin"; Types: full custom
Name: "shell_vscode"; Description: "VS Code Shell Plugin (CPython 3.14 x64 only; includes dependencies)"; Types: full custom; Check: IsShellSupported
Name: "thonny_linter"; Description: "Thonny Realtime Linter Plugin"; Types: full custom
Name: "codesnap"; Description: "CodeSnap Plugin"; Types: full custom
Name: "vscode_dup"; Description: "VS Code Duplicate Plugin"; Types: full custom

[Files]
Source: "src\plugins\vscode_editing\*"; DestDir: "{code:GetPluginDir}\thonnycontrib\vscode_editing"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: vscode_editing
Source: "src\plugins\vscode_find\*"; DestDir: "{code:GetPluginDir}\thonnycontrib\vscode_find"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: vscode_find
Source: "src\plugins\vscode_theme\*"; DestDir: "{code:GetPluginDir}\thonnycontrib\vscode_theme"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: vscode_theme
Source: "src\plugins\autosave\*"; DestDir: "{code:GetPluginDir}\thonnycontrib\autosave"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: autosave

Source: "src\plugins\discord_rpc\*"; DestDir: "{code:GetPluginDir}\thonnycontrib\discord_rpc"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: discord_rpc
Source: "depends\pypresence\*"; DestDir: "{code:GetPluginDir}\pypresence"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: discord_rpc
Source: "depends\pypresence-4.6.2.dist-info\*"; DestDir: "{code:GetPluginDir}\pypresence-4.6.2.dist-info"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: discord_rpc

Source: "src\plugins\drag-and-drop\*"; DestDir: "{code:GetPluginDir}\thonnycontrib\drag-and-drop"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: drag_and_drop
Source: "depends\tkinterdnd2\*"; DestDir: "{code:GetPluginDir}\tkinterdnd2"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: drag_and_drop
Source: "depends\tkinterdnd2-0.6.3.dist-info\*"; DestDir: "{code:GetPluginDir}\tkinterdnd2-0.6.3.dist-info"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: drag_and_drop

Source: "src\plugins\minimap_vscode\*"; DestDir: "{code:GetPluginDir}\thonnycontrib\minimap_vscode"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: minimap_vscode
Source: "src\plugins\shell-vscode\*"; DestDir: "{code:GetPluginDir}\thonnycontrib\shell-vscode"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: shell_vscode
Source: "depends\pyte\*"; DestDir: "{code:GetPluginDir}\pyte"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: shell_vscode
Source: "depends\pyte-0.8.2.dist-info\*"; DestDir: "{code:GetPluginDir}\pyte-0.8.2.dist-info"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: shell_vscode
Source: "depends\winpty\*"; DestDir: "{code:GetPluginDir}\winpty"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: shell_vscode
Source: "depends\pywinpty-3.0.5.dist-info\*"; DestDir: "{code:GetPluginDir}\pywinpty-3.0.5.dist-info"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: shell_vscode
Source: "depends\wcwidth\*"; DestDir: "{code:GetPluginDir}\wcwidth"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: shell_vscode
Source: "depends\wcwidth-0.9.2.dist-info\*"; DestDir: "{code:GetPluginDir}\wcwidth-0.9.2.dist-info"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: shell_vscode

Source: "src\plugins\thonny_linter\*"; DestDir: "{code:GetPluginDir}\thonnycontrib\thonny_linter"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: thonny_linter
Source: "src\plugins\codesnap\*"; DestDir: "{code:GetPluginDir}\thonnycontrib\codesnap"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: codesnap
Source: "src\plugins\vscode_dup\*"; DestDir: "{code:GetPluginDir}\thonnycontrib\vscode_dup"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*;*\__pycache__\*;*.pyc"; Components: vscode_dup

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
