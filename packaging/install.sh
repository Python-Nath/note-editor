#!/bin/sh
set -eu
SOURCE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
DESTINATION="${XDG_BIN_HOME:-$HOME/.local/bin}"
mkdir -p "$DESTINATION"
install -m 755 "$SOURCE/note-editor" "$DESTINATION/note-editor"
printf 'Installed note-editor in %s\n' "$DESTINATION"
case ":${PATH}:" in *":${DESTINATION}:"*) ;; *) printf 'Add %s to PATH to run note-editor.\n' "$DESTINATION" ;; esac
