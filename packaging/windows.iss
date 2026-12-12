#ifndef AppVersion
  #define AppVersion "1.1.7"
#endif

[Setup]
AppId={{8F9AF622-3A3C-478E-8946-6C8852A824D7}
AppName=Note Editor
AppVersion={#AppVersion}
AppPublisher=Python-Nath
VersionInfoVersion={#AppVersion}.0
VersionInfoCompany=Python-Nath
VersionInfoDescription=Portable .note document editor
VersionInfoProductName=Note Editor
DefaultDirName={localappdata}\Programs\Note Editor
DefaultGroupName=Note Editor
UninstallDisplayIcon={app}\note-editor.exe
SetupIconFile=..\note_editor\assets\icon.ico
OutputDir=..\dist
OutputBaseFilename=note-editor-setup-windows-x86_64
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
ChangesAssociations=yes
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
Source: "..\dist\note-editor.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Note Editor"; Filename: "{app}\note-editor.exe"
Name: "{autodesktop}\Note Editor"; Filename: "{app}\note-editor.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Registry]
Root: HKCU; Subkey: "Software\Classes\.note"; ValueType: string; ValueName: ""; ValueData: "NoteEditor.Document"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\NoteEditor.Document"; ValueType: string; ValueName: ""; ValueData: "Note Editor document"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\NoteEditor.Document\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\note-editor.exe,0"
Root: HKCU; Subkey: "Software\Classes\NoteEditor.Document\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\note-editor.exe"" ""%1"""

[Run]
Filename: "{app}\note-editor.exe"; Description: "Launch Note Editor"; Flags: postinstall nowait skipifsilent
