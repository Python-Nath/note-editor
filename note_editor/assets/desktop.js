"use strict";

new QWebChannel(qt.webChannelTransport, ({ objects: { desktop } }) => {
  const translations = {
    fr: {"New":"Nouveau","Open…":"Ouvrir…","Save As…":"Enregistrer sous…","Export PDF…":"Exporter en PDF…","Preview":"Aperçu","Save":"Enregistrer","Language":"Langue","Add block":"Ajouter un bloc","Heading":"Titre","Text":"Texte","Callout":"Encadré","Image":"Image","Code":"Code","Bold":"Gras","Italic":"Italique","List":"Liste","Formatting":"Mise en forme","Text color":"Couleur du texte","Text background":"Fond du texte","Center text":"Centrer le texte","Font size":"Taille de police","Insert table":"Insérer un tableau","Link":"Lien","Insert link":"Insérer le lien","Link address":"Adresse du lien","Enter a valid link address.":"Saisissez une adresse de lien valide.","Add between 1 and 80 blocks.":"Ajoutez entre 1 et 80 blocs.","Add at most 12 images.":"Ajoutez au maximum 12 images.","Delete block":"Supprimer le bloc","Move block up":"Déplacer le bloc vers le haut","Move block down":"Déplacer le bloc vers le bas","Change width":"Modifier la largeur","Half width":"Demi-largeur","Full width":"Pleine largeur","Programming language":"Langage de programmation","Image caption and description":"Légende et description de l’image","Select a PNG, JPEG or WebP image under 20 MiB.":"Choisissez une image PNG, JPEG ou WebP de moins de 20 Mio.","The image is invalid or too large.":"L’image est invalide ou trop volumineuse.","Unable to save":"Impossible d’enregistrer","Preview unavailable.":"Aperçu indisponible.","Delete this block?":"Supprimer ce bloc ?","Discard your unsaved changes?":"Abandonner les modifications sans enregistrer ?","Back to editing":"Retour à l’édition","Saved.":"Enregistré."},
    it: {"New":"Nuovo","Open…":"Apri…","Save As…":"Salva con nome…","Export PDF…":"Esporta PDF…","Preview":"Anteprima","Save":"Salva","Language":"Lingua","Add block":"Aggiungi blocco","Heading":"Titolo","Text":"Testo","Callout":"Riquadro","Image":"Immagine","Code":"Codice","Bold":"Grassetto","Italic":"Corsivo","List":"Elenco","Formatting":"Formattazione","Text color":"Colore del testo","Text background":"Sfondo del testo","Center text":"Centra il testo","Font size":"Dimensione carattere","Insert table":"Inserisci tabella","Link":"Collegamento","Insert link":"Inserisci collegamento","Link address":"Indirizzo del collegamento","Enter a valid link address.":"Inserisci un indirizzo valido.","Add between 1 and 80 blocks.":"Aggiungi da 1 a 80 blocchi.","Add at most 12 images.":"Aggiungi al massimo 12 immagini.","Delete block":"Elimina blocco","Move block up":"Sposta blocco in alto","Move block down":"Sposta blocco in basso","Change width":"Modifica larghezza","Half width":"Metà larghezza","Full width":"Larghezza intera","Programming language":"Linguaggio di programmazione","Image caption and description":"Didascalia e descrizione dell’immagine","Select a PNG, JPEG or WebP image under 20 MiB.":"Seleziona un’immagine PNG, JPEG o WebP inferiore a 20 MiB.","The image is invalid or too large.":"L’immagine non è valida o è troppo grande.","Unable to save":"Impossibile salvare","Preview unavailable.":"Anteprima non disponibile.","Delete this block?":"Eliminare questo blocco?","Discard your unsaved changes?":"Abbandonare le modifiche senza salvare?","Back to editing":"Torna alla modifica","Saved.":"Salvato."}
  };
  const languageControl = document.querySelector("#note-language");
  let language = localStorage.getItem("note-editor-language") || "en";
  if (!["en", "fr", "it"].includes(language)) language = "en";
  languageControl.value = language;
  const tr = message => translations[language]?.[message] || message;
  document.documentElement.lang = language;
  document.querySelectorAll("[data-i18n]").forEach(node => { node.textContent = tr(node.dataset.i18n); });
  document.querySelector(".note-toolbar").setAttribute("aria-label", tr("Add block"));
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
    translate: tr,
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
  const askDiscard = () => !editor.isDirty() || window.confirm(tr("Discard your unsaved changes?"));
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
  languageControl.addEventListener("change", () => {
    if (editor.isDirty() && !window.confirm(tr("Discard your unsaved changes?"))) {
      languageControl.value = language;
      return;
    }
    localStorage.setItem("note-editor-language", languageControl.value);
    location.reload();
  });
});
