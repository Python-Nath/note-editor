"""Offline desktop application using Qt's embedded browser and native dialogs."""

import argparse
import json
import sys
from pathlib import Path

from PySide6.QtCore import QEvent, QIODevice, QObject, QSaveFile, QSettings, QTimer, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices, QKeySequence, QPageLayout, QPageSize, QShortcut
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication, QFileDialog, QMainWindow

from . import MAX_NOTE_BYTES, highlight_input, read_note, render_document
from .render import CODE_LANGUAGES

ASSETS = Path(__file__).resolve().with_name("assets")
EMPTY = {"version": 1, "blocks": []}


def write_file(path, data):
    target = QSaveFile(str(path))
    if not target.open(QIODevice.OpenModeFlag.WriteOnly):
        raise OSError(target.errorString())
    if target.write(data) != len(data):
        target.cancelWriting()
        raise OSError(target.errorString())
    if not target.commit():
        raise OSError(target.errorString())


def reply(value=None, *, error=None):
    return json.dumps({"value": value, "error": error}, ensure_ascii=False)


class LocalPage(QWebEnginePage):
    def acceptNavigationRequest(self, url, kind, is_main_frame):
        if is_main_frame and url.toLocalFile() == str(ASSETS / "desktop.html"):
            return True
        if is_main_frame and kind == self.NavigationType.NavigationTypeLinkClicked:
            if url.scheme() in {"https", "http", "mailto"}:
                QDesktopServices.openUrl(url)
        return False


class DesktopBridge(QObject):
    openRequested = Signal()
    pdfFinished = Signal(str, bool)

    def __init__(self, window, path):
        super().__init__(window)
        self.window = window
        self.path = None
        self.pending = path
        self.printing = False

    def set_path(self, path):
        self.path = path
        self.window.setWindowTitle(f"{path.name if path else 'Untitled'} — Note Editor")
        if path:
            self.window.settings.setValue("files/directory", str(path.parent))

    def location(self, suffix):
        if self.path:
            return str(self.path.with_suffix(suffix))
        directory = Path(self.window.settings.value("files/directory", str(Path.home())))
        return str(directory / ("Untitled" + suffix))

    def open_path(self, path):
        try:
            with Path(path).open("rb") as stream:
                note = json.loads(read_note(stream.read(MAX_NOTE_BYTES + 1)))
            # The editor uses trusted rendered Markdown to hydrate rich-text fields.
            from .render import note_blocks
            note["blocks"] = note_blocks(json.dumps(note))
            self.set_path(Path(path).absolute())
            return reply(note)
        except (OSError, ValueError) as error:
            return reply(error=str(error))

    @Slot(result=str)
    def languages(self):
        return reply(CODE_LANGUAGES)

    @Slot(result=str)
    def newNote(self):
        self.set_path(None)
        return reply(EMPTY)

    @Slot(result=str)
    def openPending(self):
        path, self.pending = self.pending, None
        return self.open_path(path) if path else reply()

    @Slot(result=str)
    def openNote(self):
        path, _ = QFileDialog.getOpenFileName(self.window, "Open note", self.location(".note"), "Note documents (*.note)")
        return self.open_path(path) if path else reply()

    @Slot(str, bool, result=str)
    def save(self, data, save_as):
        try:
            content = read_note(data.encode("utf-8"))
            path = self.path
            if save_as or path is None:
                name, _ = QFileDialog.getSaveFileName(
                    self.window, "Save note", self.location(".note"), "Note documents (*.note)"
                )
                if not name:
                    return reply(False)
                path = Path(name)
                if path.suffix.lower() != ".note":
                    path = path.with_name(path.name + ".note")
                    if path.exists():
                        from PySide6.QtWidgets import QMessageBox
                        if QMessageBox.question(self.window, "Replace note?", f"Replace {path.name}?") != QMessageBox.StandardButton.Yes:
                            return reply(False)
            write_file(path, content)
            self.set_path(path)
            return reply(True)
        except (OSError, ValueError) as error:
            return reply(error=str(error))

    @Slot(str, result=str)
    def preview(self, data):
        try:
            return reply(render_document(read_note(data.encode("utf-8"))))
        except ValueError as error:
            return reply(error=str(error))

    @Slot(str, str, result=str)
    def highlight(self, text, language):
        try:
            return reply(highlight_input(text, language))
        except ValueError as error:
            return reply(error=str(error))

    @Slot(result=str)
    def exportPdf(self):
        if self.printing:
            return reply()
        name, _ = QFileDialog.getSaveFileName(self.window, "Export PDF", self.location(".pdf"), "PDF documents (*.pdf)")
        if not name:
            return reply()
        path = Path(name)
        if path.suffix.lower() != ".pdf":
            path = path.with_name(path.name + ".pdf")
            if path.exists():
                from PySide6.QtWidgets import QMessageBox
                if QMessageBox.question(self.window, "Replace PDF?", f"Replace {path.name}?") != QMessageBox.StandardButton.Yes:
                    return reply()
        self.printing = True
        self.window.view.page().printToPdf(lambda data: self.finish_pdf(path, data), self.window.page_layout)
        return reply()

    def finish_pdf(self, path, data):
        self.printing = False
        try:
            if not data:
                raise OSError("PDF rendering failed.")
            write_file(path, data)
        except OSError as error:
            self.pdfFinished.emit(str(error), False)
        else:
            self.pdfFinished.emit(f"Exported {path.name}.", True)


class Window(QMainWindow):
    def __init__(self, path=None, paper="a4"):
        super().__init__()
        self.settings = QSettings()
        self.page_layout = QPageLayout()
        page_size = QPageSize.PageSizeId.Letter if paper == "letter" else QPageSize.PageSizeId.A4
        self.page_layout.setPageSize(QPageSize(page_size))
        self.page_layout.setOrientation(QPageLayout.Orientation.Portrait)
        from PySide6.QtCore import QMarginsF
        self.page_layout.setUnits(QPageLayout.Unit.Millimeter)
        self.page_layout.setMargins(QMarginsF(16, 16, 16, 16))
        self.view = QWebEngineView(self)
        self.setCentralWidget(self.view)
        page = LocalPage(self.view)
        self.view.setPage(page)
        settings = page.settings()
        for attribute in ("LocalContentCanAccessRemoteUrls", "JavascriptCanOpenWindows", "PluginsEnabled",
                          "NavigateOnDropEnabled"):
            settings.setAttribute(getattr(QWebEngineSettings.WebAttribute, attribute), False)
        self.channel = QWebChannel(page)
        self.bridge = DesktopBridge(self, path)
        self.channel.registerObject("desktop", self.bridge)
        page.setWebChannel(self.channel)
        self.bridge.set_path(None)
        self.resize(1100, 800)
        if geometry := self.settings.value("window/geometry"):
            self.restoreGeometry(geometry)
        self._closing = False
        self._allowed_to_close = False
        for key, target in [(QKeySequence.StandardKey.New, "new-note"), (QKeySequence.StandardKey.Open, "open-note"),
                            (QKeySequence.StandardKey.Save, None), (QKeySequence.StandardKey.SaveAs, "save-as")]:
            shortcut = QShortcut(QKeySequence(key), self)
            script = f"document.getElementById('{target}').click()" if target else "document.getElementById('note-editor').requestSubmit()"
            shortcut.activated.connect(lambda script=script: page.runJavaScript(script))
        self.view.load(QUrl.fromLocalFile(str(ASSETS / "desktop.html")))

    def closeEvent(self, event):
        if self._allowed_to_close:
            self.settings.setValue("window/geometry", self.saveGeometry())
            event.accept()
            return
        event.ignore()
        if not self._closing:
            self._closing = True
            self.view.page().runJavaScript("typeof noteMayClose !== 'function' || noteMayClose()", self.close_if_allowed)

    def close_if_allowed(self, allowed):
        self._closing = False
        if allowed:
            self._allowed_to_close = True
            QTimer.singleShot(0, self.close)


class Application(QApplication):
    window = None
    initial_path = None

    def event(self, event):
        if event.type() == QEvent.Type.FileOpen and event.file():
            path = Path(event.file())
            if self.window:
                self.window.bridge.pending = path
                self.window.bridge.openRequested.emit()
                self.window.raise_()
                self.window.activateWindow()
            else:
                self.initial_path = path
            return True
        return super().event(event)


def main():
    parser = argparse.ArgumentParser(description="Open or create a .note document.")
    parser.add_argument("file", type=Path, nargs="?")
    parser.add_argument("--paper", choices=("a4", "letter"), default="a4", help="PDF page size")
    args = parser.parse_args()
    app = Application([sys.argv[0]])
    app.setApplicationName("Note Editor")
    app.setOrganizationName("Note Editor")
    app.window = Window(args.file or app.initial_path, args.paper)
    app.window.show()
    return app.exec()
