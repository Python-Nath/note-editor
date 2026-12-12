# Note Editor

Note Editor creates, opens, edits, previews, and exports portable `.note` documents on Windows, macOS, and Linux. The desktop interface is available in English, French, and Italian. Format text with color swatches, background colors, font sizes, centered alignment, lists, and tables; add callout boxes; and edit code with live syntax highlighting. The project also provides an embeddable JavaScript block editor and Python validation and rendering package.

## Install the desktop application

Download the latest platform archive from [GitHub Releases](https://github.com/Python-Nath/note-editor/releases/latest). On Windows, extract the ZIP and run `install.ps1`. On macOS or Linux, extract the archive and run `./install.sh`. The app supports New, Open, Save, Save As, Preview, and Export PDF. PDF output uses portrait pages and the same rendered document content and styles as Preview. Pages use A4 by default. Launch with `--paper letter` for Letter pages, or pass a `.note` file path to open it. When you close, replace, or open a document with unsaved changes, the app asks before discarding them.

## The `.note` format

A note is UTF-8 JSON with version 1 and an ordered block list. Text blocks support Markdown and Note Editor formatting marks, code blocks contain a Pygments language alias, and images are embedded as sanitized WebP data URLs. Formatting marks preserve selected text color, background color, font size, and alignment when saved.

```json
{"version":1,"blocks":[{"type":"heading","text":"Project notes","width":"full"},{"type":"text","text":"A **portable** document.","width":"full"},{"type":"code","text":"print('hello')","language":"python","width":"full"}]}
```

The validator accepts at most 80 blocks, 12 images, and 12 MiB per document. Validate untrusted input before saving or rendering it.

## Python API

Install the package and optional desktop dependencies with `python -m pip install 'noteshare-note-editor[desktop]'`.

```python
from pathlib import Path
from note_editor import read_note, render_document

document = read_note(Path("project.note").read_bytes())
html_fragment = render_document(document)
```

## Embed the web editor

Serve `note_editor/assets/editor.js`, `editor.css`, and `syntax.css` from your application. Include the markup in `note_editor/assets/embed.html`, plus a JSON script element with the initial document. Then mount the editor with asynchronous `preview`, `highlight`, and `save` callbacks. Pass a `translate(message)` callback to localize editor controls and messages; the desktop interface includes English, French, and Italian dictionaries:

```javascript
const initial = JSON.parse(document.querySelector("#note-data").textContent);
const editor = NoteEditor.mount(document, {
  document: initial,
  status: message => statusNode.textContent = message,
  preview: async note => (await fetchPreview(note)).html,
  highlight: async (text, language) => (await fetchHighlight(text, language)).html,
  save: async note => saveNote(note)
});
```

Use the Python `read_note` validator on server input and `render_document` to produce preview HTML. Do not accept client supplied HTML. Add authentication, CSRF protection, request limits, and persistence in the host application.

## NoteShare+ integration

NoteShare+ uses the same versioned format and its ownership and revision controls. Run `python scripts/sync_note_editor.py --ref <release-tag>` from the NoteShare+ checkout to update its vendor snapshot and browser assets from this repository. Review and commit the resulting dependency and asset changes.

## Build from source

Python 3.10 or later is required. Install with `python -m pip install -e '.[desktop]'` and run `python -m note_editor.desktop`. GitHub Actions builds x64 Linux, Apple Silicon macOS, and x64 Windows release archives for version tags.

## License

MIT. See [LICENSE](LICENSE).
