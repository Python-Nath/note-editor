"use strict";

new QWebChannel(qt.webChannelTransport, ({ objects: { desktop } }) => {
  const request = (method, ...args) => new Promise((resolve, reject) => {
    desktop[method](...args, result => {
      const response = JSON.parse(result);
      if (response.error) reject(new Error(response.error));
      else resolve(response.value);
    });
  });
  const status = (message, type) => {
    const node = document.querySelector("#note-status");
    node.textContent = message;
    node.dataset.error = String(type === "erreur");
  };
  const editor = NoteEditor.mount(document, {
    warnOnUnload: false,
    status,
    preview: note => request("preview", JSON.stringify(note)),
    highlight: (text, language) => request("highlight", text, language),
    save: async note => {
      const saved = await request("save", JSON.stringify(note), saveAs);
      if (saved) status("Saved.");
      return saved;
    }
  });
  const run = action => async () => {
    try {
      await action();
    } catch (error) {
      status(error.message, "erreur");
    }
  };
  let saveAs = false;
  const askDiscard = () => !editor.isDirty() || window.confirm("Discard your unsaved changes?");
  window.noteMayClose = askDiscard;
  function load(note) {
    if (note) editor.load(note);
  }
  desktop.openRequested.connect(run(async () => {
    if (askDiscard()) load(await request("openPending"));
  }));
  desktop.pdfFinished.connect((message, ok) => status(message, ok ? "" : "erreur"));

  document.querySelector("#new-note").onclick = run(async () => {
    if (askDiscard()) load(await request("newNote"));
  });
  document.querySelector("#open-note").onclick = run(async () => {
    if (askDiscard()) load(await request("openNote"));
  });
  document.querySelector("#save-as").onclick = () => {
    saveAs = true;
    document.querySelector("#note-editor").requestSubmit();
    saveAs = false;
  };
  document.querySelector("#export-pdf").onclick = run(async () => {
    if (!await editor.showPreview()) return;
    await Promise.all(Array.from(document.querySelectorAll("#note-preview img"), image => image.decode()));
    await request("exportPdf");
  });
  run(async () => {
    const languages = await request("languages");
    for (const [name, alias] of languages) {
      const option = document.createElement("option");
      option.value = alias;
      option.textContent = name;
      document.querySelector("#note-languages").append(option);
    }
    load(await request("openPending"));
    window.noteEditorReady = editor;
  })();
});
