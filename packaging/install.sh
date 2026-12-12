#!/bin/sh
set -eu
SOURCE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
DATA_HOME=${XDG_DATA_HOME:-"$HOME/.local/share"}
BIN_HOME=${XDG_BIN_HOME:-"$HOME/.local/bin"}
APP_HOME="$DATA_HOME/note-editor"
ICON_HOME="$DATA_HOME/icons/hicolor/512x512/apps"
MIME_HOME="$DATA_HOME/mime/packages"
APP_ENTRY="$DATA_HOME/applications/note-editor.desktop"
mkdir -p "$APP_HOME" "$BIN_HOME" "$ICON_HOME" "$MIME_HOME" "$(dirname "$APP_ENTRY")"
install -m 755 "$SOURCE/note-editor" "$APP_HOME/note-editor"
install -m 644 "$SOURCE/icon.png" "$ICON_HOME/note-editor.png"
ln -sfn "$APP_HOME/note-editor" "$BIN_HOME/note-editor"
EXEC_PATH=$(printf '%s' "$APP_HOME/note-editor" | sed 's/\\/\\\\/g; s/"/\\"/g')
cat > "$APP_ENTRY" <<EOF
[Desktop Entry]
Type=Application
Name=Note Editor
Comment=Open and edit .note documents
Exec="$EXEC_PATH" %f
Icon=note-editor
Terminal=false
Categories=Office;WordProcessor;
MimeType=application/vnd.python-nath.note+json;
StartupWMClass=note-editor
EOF
cat > "$MIME_HOME/note-editor.xml" <<'EOF'
<?xml version="1.0"?>
<mime-info xmlns="http://www.freedesktop.org/standards/shared-mime-info">
  <mime-type type="application/vnd.python-nath.note+json">
    <comment>Note Editor document</comment>
    <sub-class-of type="application/json"/>
    <glob pattern="*.note"/>
  </mime-type>
</mime-info>
EOF
if command -v update-mime-database >/dev/null 2>&1; then update-mime-database "$DATA_HOME/mime" || true; fi
if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database "$DATA_HOME/applications" || true; fi
cat > "$BIN_HOME/note-editor-uninstall" <<EOF
#!/bin/sh
set -eu
rm -rf "$APP_HOME"
rm -f "$APP_ENTRY" "$BIN_HOME/note-editor" "$ICON_HOME/note-editor.png" "$MIME_HOME/note-editor.xml" "$BIN_HOME/note-editor-uninstall"
if command -v update-mime-database >/dev/null 2>&1; then update-mime-database "$DATA_HOME/mime" || true; fi
if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database "$DATA_HOME/applications" || true; fi
EOF
chmod 755 "$BIN_HOME/note-editor-uninstall"
printf 'Note Editor is installed. Launch it from your applications menu or run %s/note-editor.\n' "$BIN_HOME"
