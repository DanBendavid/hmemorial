/* User data is read and written only through the authenticated HMemorial API. */
const HM_MANAGER_TEXT = {
  en: {
    invalidCivilDate: "Choose a valid date that is not in the future.", yearHint: "Type the year directly, for example 1948 or 1975.",
    deaths: "Deaths", birthdays: "Birthdays", categories: "Entry categories", addMemorial: "Add a death", addBirthday: "Add a birthday", emptyMemorial: "No deaths recorded yet.", emptyBirthday: "No birthdays recorded yet.",
    title: "Manage HMemorial", add: "Add an entry", edit: "Edit entry", memorial: "Memorial", birthday: "Birthday", name: "Person’s name", death: "Date of death", birth: "Date of birth", gregorian: "Gregorian", hebrew: "Hebrew", date: "Full date", day: "Day", month: "Month", year: "Year", optional: "optional", unknownYear: "Leave the year empty if it is unknown.", afterNight: "After nightfall", nightHelp: "After nightfall, the following Hebrew day is used.", converted: "Hebrew date retained", annual: "Annual date", chooseDate: "Choose a date to see the Hebrew date.", save: "Save", saving: "Saving…", cancel: "Cancel", remove: "Delete", confirmDelete: "Delete this entry?", deleteHelp: "This removes the entry from all HMemorial instances.", saved: "Entry saved.", deleted: "Entry deleted.", search: "Search for a person", empty: "No entries yet.", noMatches: "No matching entries.", loading: "Loading entries…", retry: "Retry", admin: "An administrator account is required to manage entries.", shared: "This list is shared by all HMemorial instances.", importErrors: "Some old entries could not be imported. Check these lines in the original files:", required: "* Required fields", invalid_name: "Enter a name of 1 to 160 characters.", invalid_date: "Enter a valid date that is not in the future. Check the Hebrew month and year, including Adar I / II.", invalid_calendar: "Choose a calendar.", invalid_kind: "Choose an event type.", conflict: "This entry has changed elsewhere. Cancel and reopen it before saving.", not_found: "This entry no longer exists. Cancel to return to the list.", save_failed: "Changes could not be saved. Please try again.", unknown_error: "Unable to contact HMemorial. Check the connection and try again.", months: ["Tishrei", "Cheshvan", "Kislev", "Tevet", "Shevat", "Adar", "Adar I", "Adar II", "Nisan", "Iyar", "Sivan", "Tammuz", "Av", "Elul"],
  },
  fr: {
    invalidCivilDate: "Choisissez une date valide qui n’est pas dans le futur.", yearHint: "Saisissez directement l’année, par exemple 1948 ou 1975.",
    deaths: "Décès", birthdays: "Anniversaires", categories: "Types de fiches", addMemorial: "Ajouter un décès", addBirthday: "Ajouter un anniversaire", emptyMemorial: "Aucun décès enregistré.", emptyBirthday: "Aucun anniversaire enregistré.",
    title: "Gestion HMemorial", add: "Ajouter une entrée", edit: "Modifier la fiche", memorial: "Commémoration", birthday: "Anniversaire", name: "Nom de la personne", death: "Date du décès", birth: "Date de naissance", gregorian: "Grégorien", hebrew: "Hébraïque", date: "Date complète", day: "Jour", month: "Mois", year: "Année", optional: "facultatif", unknownYear: "Laissez l’année vide si elle est inconnue.", afterNight: "Après la tombée de la nuit", nightHelp: "Après la tombée de la nuit, la date hébraïque du jour suivant est retenue.", converted: "Date hébraïque retenue", annual: "Date annuelle", chooseDate: "Choisissez une date pour afficher la date hébraïque.", save: "Enregistrer", saving: "Enregistrement…", cancel: "Annuler", remove: "Supprimer", confirmDelete: "Supprimer cette fiche ?", deleteHelp: "Cette fiche sera supprimée de toutes les instances de HMemorial.", saved: "Fiche enregistrée.", deleted: "Fiche supprimée.", search: "Rechercher une personne", empty: "Aucune fiche pour le moment.", noMatches: "Aucune fiche correspondante.", loading: "Chargement des fiches…", retry: "Réessayer", admin: "Un compte administrateur est nécessaire pour gérer les fiches.", shared: "Cette liste est commune à toutes les instances de HMemorial.", importErrors: "Certaines anciennes fiches n’ont pas pu être importées. Vérifiez ces lignes dans les fichiers d’origine :", required: "* Champs obligatoires", invalid_name: "Renseignez un nom de 1 à 160 caractères.", invalid_date: "Renseignez une date valide qui n’est pas dans le futur. Vérifiez le mois et l’année hébraïques, notamment Adar I / II.", invalid_calendar: "Choisissez un calendrier.", invalid_kind: "Choisissez un type d’événement.", conflict: "Cette fiche a été modifiée ailleurs. Annulez puis rouvrez-la avant d’enregistrer.", not_found: "Cette fiche n’existe plus. Annulez pour revenir à la liste.", save_failed: "L’enregistrement a échoué. Réessayez.", unknown_error: "Impossible de joindre HMemorial. Vérifiez la connexion puis réessayez.", months: ["Tichri", "Hechvan", "Kislev", "Tévet", "Chevat", "Adar", "Adar I", "Adar II", "Nissan", "Iyar", "Sivan", "Tamouz", "Av", "Eloul"],
  },
  he: {
    invalidCivilDate: "יש לבחור תאריך תקין שאינו בעתיד.", yearHint: "הקלידו את השנה ישירות, למשל 1948 או 1975.",
    deaths: "פטירות", birthdays: "ימי הולדת", categories: "סוגי רשומות", addMemorial: "הוספת פטירה", addBirthday: "הוספת יום הולדת", emptyMemorial: "אין עדיין פטירות ברשימה.", emptyBirthday: "אין עדיין ימי הולדת ברשימה.",
    title: "ניהול HMemorial", add: "הוספת רשומה", edit: "עריכת רשומה", memorial: "יום זיכרון", birthday: "יום הולדת", name: "שם", death: "תאריך פטירה", birth: "תאריך לידה", gregorian: "לועזי", hebrew: "עברי", date: "תאריך מלא", day: "יום", month: "חודש", year: "שנה", optional: "רשות", unknownYear: "אפשר להשאיר את השנה ריקה אם אינה ידועה.", afterNight: "אחרי צאת הכוכבים", nightHelp: "אחרי צאת הכוכבים משתמשים בתאריך העברי של היום הבא.", converted: "התאריך העברי שנבחר", annual: "תאריך שנתי", chooseDate: "בחרו תאריך כדי להציג את התאריך העברי.", save: "שמירה", saving: "שומר…", cancel: "ביטול", remove: "מחיקה", confirmDelete: "למחוק את הרשומה?", deleteHelp: "הרשומה תימחק מכל מופעי HMemorial.", saved: "הרשומה נשמרה.", deleted: "הרשומה נמחקה.", search: "חיפוש לפי שם", empty: "אין עדיין רשומות.", noMatches: "לא נמצאו רשומות מתאימות.", loading: "טוען רשומות…", retry: "ניסיון נוסף", admin: "נדרש חשבון מנהל לניהול הרשומות.", shared: "הרשימה משותפת לכל מופעי HMemorial.", importErrors: "חלק מהרשומות הישנות לא יובאו. בדקו את השורות הבאות בקבצים המקוריים:", required: "* שדות חובה", invalid_name: "יש להזין שם באורך 1 עד 160 תווים.", invalid_date: "יש להזין תאריך תקין שאינו בעתיד. בדקו את החודש והשנה העבריים, כולל אדר א׳ וב׳.", invalid_calendar: "בחרו לוח שנה.", invalid_kind: "בחרו סוג אירוע.", conflict: "הרשומה שונתה במקום אחר. בטלו ופתחו אותה מחדש לפני השמירה.", not_found: "הרשומה אינה קיימת עוד. בטלו כדי לחזור לרשימה.", save_failed: "השמירה נכשלה. נסו שוב.", unknown_error: "לא ניתן להתחבר ל־HMemorial. בדקו את החיבור ונסו שוב.", months: ["תשרי", "חשוון", "כסלו", "טבת", "שבט", "אדר", "אדר א׳", "אדר ב׳", "ניסן", "אייר", "סיוון", "תמוז", "אב", "אלול"],
  },
};

class HmemorialManagerCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._records = [];
    this._selectedKind = "memorial";
    this._queries = {memorial:"", birthday:""};
    this._generation = 0;
    this._previewGeneration = 0;
  }

  setConfig(config) {
    this._config = {...config};
    if (this._rendered) this._refreshAppearance();
  }
  static getStubConfig() { return {}; }
  getCardSize() { return 7; }

  set hass(hass) {
    const themesChanged = this._themeReference !== hass.themes;
    this._themeReference = hass.themes;
    this._hass = hass;
    if (!this._rendered) this._render();
    else if (this._lang !== this._language()) this._refreshAppearance();
    if (themesChanged || !this._themeChecked) this._updateActionContrast();
    if (this.isConnected && !this._subscription) this._connect();
  }

  connectedCallback() { if (this._hass && !this._subscription) this._connect(); }
  disconnectedCallback() {
    this._generation++;
    this._previewGeneration++;
    this._unsubscribe?.();
    this._unsubscribe = undefined;
    this._subscription = undefined;
  }

  _el(id) { return this.shadowRoot.getElementById(id); }
  _text(key) { return this._strings[key] || HM_MANAGER_TEXT.en[key] || key; }
  _error(err) { this._el("error").textContent = this._text(err.code || "unknown_error"); }

  _language() {
    const language = String(this._config?.language || this._hass.language || "en").toLowerCase().split(/[-_]/)[0];
    return HM_MANAGER_TEXT[language] ? language : "en";
  }

  _refreshAppearance() {
    // Lovelace reuses the element when its title/language changes. Rebuild the
    // labels without discarding a draft, the selected record, or its revision.
    const view = ["list", "edit", "delete"].find(name => !this._el(name + "-view").hidden);
    const controls = [...this.shadowRoot.querySelectorAll("input,select")].map(input => ({id:input.id, value:input.value, checked:input.checked}));
    const previousStrings = this._strings;
    const messages = ["notice", "error"].map(id => {
      const text = this._el(id).textContent;
      return {id, text, key:Object.keys(previousStrings).find(key => previousStrings[key] === text)};
    });
    const loadingHidden = this._el("loading").hidden;
    const retryHidden = this._el("retry").hidden;
    const addDisabled = this._el("add").disabled;
    const busy = this._el("form").inert;
    this._render();
    for (const control of controls) {
      const input = this._el(control.id);
      input.value = control.value;
      if (typeof control.checked === "boolean") input.checked = control.checked;
    }
    this._el("loading").hidden = loadingHidden;
    this._el("retry").hidden = retryHidden;
    this._el("add").disabled = addDisabled;
    this._renderImportWarning();
    this._updateCategories();
    this._el("form-title").textContent = this._text(this._editing ? "edit" : "add");
    this._el("delete-name").textContent = this._deleting?.name || "";
    this._show(view);
    if (view === "edit") this._updateForm();
    for (const {id,text,key} of messages) this._el(id).textContent = key ? this._text(key) : text;
    this._busy(busy);
    this._updateActionContrast();
  }

  _updateActionContrast() {
    // Themes can choose any primary color, including light blue or yellow.
    const channels = getComputedStyle(this._el("save")).backgroundColor.match(/[\d.]+/g);
    if (!channels || channels.length < 3) return;
    const linear = channels.slice(0,3).map(value => { const c = Number(value)/255; return c <= .04045 ? c/12.92 : ((c+.055)/1.055)**2.4; });
    const luminance = .2126*linear[0]+.7152*linear[1]+.0722*linear[2];
    this.style.setProperty("--hm-action-text", luminance > .179 ? "#000000" : "#ffffff");
    this._themeChecked = true;
  }

  _render() {
    this._lang = this._language();
    this._strings = HM_MANAGER_TEXT[this._lang];
    const t = key => this._text(key);
    this.shadowRoot.innerHTML = `
      <style>
        :host{display:block;container-type:inline-size;color:var(--primary-text-color);font-family:var(--paper-font-body1_-_font-family,Roboto,Arial,sans-serif)}
        *{box-sizing:border-box} [hidden]{display:none!important}
        ha-card{display:block;overflow:hidden;background:var(--ha-card-background,var(--card-background-color));border-radius:var(--ha-card-border-radius,12px)}
        header{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:20px 24px;border-bottom:1px solid var(--divider-color)}
        h2{font-size:21px;font-weight:500;line-height:1.35;margin:0} h3{font-size:21px;font-weight:500;margin:0 0 22px}
        .body{padding:24px} p{margin:8px 0;line-height:1.5}.help{font-size:12px;color:var(--secondary-text-color)}
        button,input,select{font:inherit} button{cursor:pointer;min-height:44px;padding:10px 16px;border:1px solid var(--divider-color);border-radius:22px;color:var(--primary-text-color);background:var(--ha-card-background,var(--card-background-color))}
        button:hover{background:var(--secondary-background-color)}button:disabled{opacity:.55;cursor:wait}.primary{background:var(--primary-color);color:var(--hm-action-text,var(--text-primary-color));border-color:var(--primary-color)}.primary:hover{background:var(--primary-color)}
        button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--primary-color);outline-offset:3px}
        fieldset{border:0;padding:0;margin:0;min-width:0}legend{font-weight:500;margin-bottom:10px;padding:0}
        label.field{display:flex;flex-direction:column;gap:7px;min-width:0;font-size:14px;font-weight:500}
        input:not([type=radio]):not([type=checkbox]),select{width:100%;min-width:0;min-height:48px;padding:10px 12px;border:1px solid var(--divider-color);border-radius:7px;color:var(--primary-text-color);background:var(--secondary-background-color);font-size:16px}
        input::placeholder{color:var(--secondary-text-color);opacity:1}input[type=radio],input[type=checkbox]{width:18px;height:18px;accent-color:var(--primary-color);flex-shrink:0;margin:0}
        form{display:grid;gap:22px}.choices{display:flex;gap:10px;flex-wrap:wrap}.choice{display:flex;align-items:center;gap:9px;min-height:46px;padding:10px 12px;border:1px solid var(--divider-color);border-radius:9px;cursor:pointer}
        .choice:has(input:checked){border-color:var(--primary-color);background:var(--secondary-background-color)}.kinds .choice{flex:1}.calendar{margin-bottom:16px}
        .dates{display:grid;grid-template-columns:.7fr 1.3fr 1fr;gap:12px}.night{display:flex;align-items:center;gap:10px;min-height:44px;margin-top:12px;cursor:pointer}.night-help{margin-inline-start:28px}.summary{padding-top:16px;border-top:1px solid var(--divider-color)}
        .actions{display:flex;gap:10px;justify-content:flex-end;flex-wrap:wrap}.footer{display:flex;gap:12px;justify-content:space-between;align-items:center;padding-top:16px;border-top:1px solid var(--divider-color);flex-wrap:wrap}.footer .actions{margin-inline-start:auto}
        .categories{display:flex;border-bottom:1px solid var(--divider-color);margin:18px 0}.categories button{flex:1;min-width:0;border:0;border-bottom:3px solid transparent;border-radius:0;font-size:14px}.categories button[aria-selected=true]{font-weight:600;border-bottom-color:var(--primary-color);background:var(--secondary-background-color)}
        .row{display:flex;gap:12px;align-items:center;padding:15px 0;border-bottom:1px solid var(--divider-color)}.person{flex:1;min-width:0;overflow-wrap:anywhere}.person strong{display:block;font-weight:500}.row .actions{flex-shrink:0}.row button{font-size:12px;padding:8px 12px}
        #search{margin-bottom:10px}.list{margin-top:8px}.danger{color:var(--error-color)}#error:empty,#notice:empty{display:none}#error{color:var(--error-color);margin:0 24px 20px}#notice{padding:12px 24px;background:var(--secondary-background-color)}#delete-name{font-weight:500;font-size:18px;overflow-wrap:anywhere}#import-warning{padding:12px 0;color:var(--primary-text-color)}small{font-size:11px;font-weight:400;color:var(--secondary-text-color)}
        @media(max-width:480px){header{padding:18px;flex-wrap:wrap}.body{padding:18px}.kinds{flex-direction:column}.dates{grid-template-columns:.7fr 1.3fr}.year{grid-column:1/-1}.row{align-items:flex-start;flex-wrap:wrap}.row .actions{margin-inline-start:auto}h2{font-size:20px}#error{margin-inline:18px}}
        @container(max-width:480px){header{padding:18px;flex-wrap:wrap}.body{padding:18px}.kinds{flex-direction:column}.dates{grid-template-columns:.7fr 1.3fr}.year{grid-column:1/-1}.row{align-items:flex-start;flex-wrap:wrap}.row .actions{margin-inline-start:auto}h2{font-size:20px}#error{margin-inline:18px}}
      </style>
      <ha-card dir="${this._lang === "he" ? "rtl" : "ltr"}" lang="${this._lang}">
        <header><h2></h2><button id="add" class="primary" type="button">${t("add")}</button></header>
        <p id="notice" role="status"></p>
        <div class="body">
          <section id="list-view"><p class="help">${t("shared")}</p><div id="import-warning" role="status" hidden></div>
            <div class="categories" role="tablist" aria-label="${t("categories")}">
              <button id="list-memorial" type="button" role="tab" aria-controls="entries-panel" aria-selected="true">${t("deaths")}</button>
              <button id="list-birthday" type="button" role="tab" aria-controls="entries-panel" aria-selected="false">${t("birthdays")}</button>
            </div>
            <div id="entries-panel" role="tabpanel" aria-labelledby="list-memorial">
            <label class="field" for="search"><span>${t("search")}</span><input id="search" type="search"></label>
            <p id="loading" role="status">${t("loading")}</p><button id="retry" type="button" hidden>${t("retry")}</button><div id="entries" class="list"></div>
            </div>
          </section>
          <section id="edit-view" hidden><h3 id="form-title"></h3>
            <form id="form">
              <fieldset><legend>${t("memorial")} / ${t("birthday")}</legend><div class="choices kinds">
                <label class="choice"><input id="kind-memorial" name="kind" type="radio" value="memorial" checked>${t("memorial")}</label>
                <label class="choice"><input id="kind-birthday" name="kind" type="radio" value="birthday">${t("birthday")}</label>
              </div></fieldset>
              <label class="field" for="name"><span>${t("name")} *</span><input id="name" type="text" maxlength="160" dir="auto" required></label>
              <fieldset id="death"><legend>${t("death")}</legend><div class="choices calendar">
                <label class="choice"><input id="calendar-gregorian" name="calendar" type="radio" value="gregorian" checked>${t("gregorian")}</label>
                <label class="choice"><input id="calendar-hebrew" name="calendar" type="radio" value="hebrew">${t("hebrew")}</label>
              </div>
              <fieldset id="gregorian-death">${this._civilFields("death")}
                <label class="night"><input id="after-night" type="checkbox" aria-describedby="night-help">${t("afterNight")}</label><p class="help night-help" id="night-help">${t("nightHelp")}</p>
              </fieldset>
              <fieldset id="hebrew-death" disabled hidden><div class="dates">
                <label class="field" for="day"><span>${t("day")} *</span><select id="day" required><option value="">—</option></select></label>
                <label class="field" for="month"><span>${t("month")} *</span><select id="month" required><option value="">—</option></select></label>
                <label class="field year" for="year"><span>${t("year")} <small>${t("optional")}</small></span><input id="year" type="number" min="1" max="9999" step="1" inputmode="numeric"></label>
              </div><p class="help">${t("unknownYear")}</p></fieldset></fieldset>
              <fieldset id="birth" disabled hidden><legend>${t("birth")}</legend>${this._civilFields("birth")}</fieldset>
              <div class="summary" aria-live="polite" aria-atomic="true"><strong id="summary-label">${t("converted")}</strong><p id="summary"></p></div>
              <div class="footer"><small>${t("required")}</small><div class="actions"><button id="cancel" type="button">${t("cancel")}</button><button id="save" class="primary" type="submit">${t("save")}</button></div></div>
            </form>
          </section>
          <section id="delete-view" hidden><h3>${t("confirmDelete")}</h3><p id="delete-name" dir="auto"></p><p class="help">${t("deleteHelp")}</p><div class="actions"><button id="delete-cancel" type="button">${t("cancel")}</button><button id="delete-confirm" type="button" class="danger">${t("remove")}</button></div></section>
        </div><p id="error" role="alert"></p>
      </ha-card>`;
    this.shadowRoot.querySelector("h2").textContent = this._config?.title || t("title");
    for (let d = 1; d <= 30; d++) this._el("day").add(new Option(String(d), String(d)));
    this._strings.months.forEach((label, index) => this._el("month").add(new Option(label, String(index + 1))));
    const monthFormat = new Intl.DateTimeFormat(this._lang, {month:"long", calendar:"gregory", timeZone:"UTC"});
    for (const prefix of ["birth", "death"]) {
      for (let day=1;day<=31;day++) this._el(prefix + "-day").add(new Option(String(day),String(day)));
      for (let month=1;month<=12;month++) this._el(prefix + "-month").add(new Option(monthFormat.format(new Date(Date.UTC(2000,month-1,1))),String(month)));
    }
    this._el("add").addEventListener("click", () => this._openForm());
    this._el("cancel").addEventListener("click", () => this._show("list"));
    this._el("search").addEventListener("input", () => this._renderList());
    for (const kind of ["memorial", "birthday"]) {
      const tab = this._el("list-" + kind);
      tab.addEventListener("click", () => this._selectKind(kind));
      tab.addEventListener("keydown", event => {
        if (!["ArrowLeft","ArrowRight","Home","End"].includes(event.key)) return;
        event.preventDefault();
        const next = event.key === "Home" ? "memorial" : event.key === "End" ? "birthday" : kind === "memorial" ? "birthday" : "memorial";
        this._selectKind(next); this._el("list-" + next).focus();
      });
    }
    this._el("retry").addEventListener("click", () => this._connect());
    this._el("form").addEventListener("change", () => this._updateForm());
    this._el("form").addEventListener("input", event => {
      this._previewGeneration++;
      if (["day", "month", "year"].includes(event.target.id)) this._pendingConversion = null;
      for (const prefix of ["birth", "death"]) if (event.target.id.startsWith(prefix + "-")) this._civilDate(prefix);
    });
    this._el("form").addEventListener("submit", event => { event.preventDefault(); this._save(); });
    this._el("delete-cancel").addEventListener("click", () => this._show("list"));
    this._el("delete-confirm").addEventListener("click", () => this._delete());
    this._rendered = true;
    this._updateCategories();
  }

  async _connect() {
    if (this._subscription || !this.isConnected) return;
    if (!this._hass.user?.is_admin) {
      this._el("loading").textContent = this._text("admin"); this._el("add").disabled = true; return;
    }
    this._el("add").disabled = false;
    const generation = ++this._generation;
    this._el("retry").hidden = true;
    this._subscription = this._hass.connection.subscribeMessage(data => {
      if (generation !== this._generation) return;
      this._snapshot = data;
      this._records = data.records;
      this._el("loading").hidden = true;
      this._renderImportWarning();
      this._renderList();
    }, {type: "hmemorial/entries/subscribe"});
    try {
      const unsubscribe = await this._subscription;
      if (generation !== this._generation || !this.isConnected) unsubscribe();
      else { this._unsubscribe = unsubscribe; this._el("error").textContent = ""; }
    } catch (err) {
      if (generation !== this._generation) return;
      this._subscription = undefined; this._el("loading").hidden = true; this._error(err); this._el("retry").hidden = false;
    }
  }

  _renderImportWarning() {
    const errors = this._snapshot?.import_errors;
    const warning = this._el("import-warning");
    warning.hidden = !errors?.length;
    warning.textContent = errors?.length ? this._text("importErrors") + " " + errors.map(err => `${err.file}:${err.line}`).join(", ") : "";
  }

  _dateLabel(entry) {
    if (entry.kind === "birthday") return entry.date;
    return `${entry.hebrew_day} ${this._strings.months[entry.hebrew_month - 1]}${entry.hebrew_year ? " " + entry.hebrew_year : ""}`;
  }

  _selectKind(kind) {
    if (kind !== this._selectedKind) {
      this._queries[this._selectedKind] = this._el("search").value;
      this._selectedKind = kind;
      this._el("search").value = this._queries[kind];
    }
    this._renderList();
  }

  _updateCategories() {
    for (const kind of ["memorial", "birthday"]) {
      const selected = kind === this._selectedKind;
      const tab = this._el("list-" + kind);
      const count = this._records.filter(entry => entry.kind === kind).length;
      tab.textContent = `${this._text(kind === "memorial" ? "deaths" : "birthdays")} (${count})`;
      tab.setAttribute("aria-selected", String(selected));
      tab.tabIndex = selected ? 0 : -1;
    }
    this._el("entries-panel").setAttribute("aria-labelledby", "list-" + this._selectedKind);
    this._el("add").textContent = this._text(this._selectedKind === "memorial" ? "addMemorial" : "addBirthday");
  }

  _renderList() {
    this._updateCategories();
    const target = this._el("entries"); target.replaceChildren();
    const query = this._el("search").value.trim().toLocaleLowerCase(this._lang);
    const records = this._records.filter(entry => entry.kind === this._selectedKind && entry.name.toLocaleLowerCase(this._lang).includes(query)).sort((a,b) => a.name.localeCompare(b.name, this._lang));
    if (!records.length) {
      const message = document.createElement("p"); message.textContent = this._text(query ? "noMatches" : this._selectedKind === "memorial" ? "emptyMemorial" : "emptyBirthday"); target.append(message); return;
    }
    for (const entry of records) {
      const row = document.createElement("div"); row.className = "row";
      const person = document.createElement("div"); person.className = "person";
      const name = document.createElement("strong"); name.dir = "auto"; name.textContent = entry.name;
      const details = document.createElement("span"); details.className = "help"; details.textContent = this._text(entry.kind) + " · " + this._dateLabel(entry);
      person.append(name, details);
      const actions = document.createElement("div"); actions.className = "actions";
      for (const action of ["edit","remove"]) {
        const button = document.createElement("button"); button.type = "button"; button.textContent = this._text(action); button.setAttribute("aria-label", this._text(action) + " · " + entry.name);
        button.addEventListener("click", () => {
          if (action === "edit") this._openForm(entry);
          else { this._deleting = {...entry}; this._el("delete-name").textContent = entry.name; this._show("delete"); }
        });
        actions.append(button);
      }
      row.append(person, actions); target.append(row);
    }
  }

  _show(view) {
    this._previewGeneration++;
    for (const name of ["list", "edit", "delete"]) this._el(name + "-view").hidden = name !== view;
    this._el("add").hidden = view !== "list";
    this._el("error").textContent = "";
    if (view === "list") this._renderList();
  }

  _openForm(entry) {
    this._editing = entry ? {...entry} : null;
    this._activeMode = null;
    this._gregorianPreview = null;
    this._pendingConversion = null;
    this._el("form").reset();
    this._el("kind-" + this._selectedKind).checked = true;
    this._el("form-title").textContent = this._text(entry ? "edit" : "add");
    this._el("notice").textContent = "";
    if (entry) {
      this._el("kind-" + entry.kind).checked = true;
      this._el("calendar-" + entry.calendar).checked = true;
      this._el("name").value = entry.name;
      this._setCivilDate("death", entry.kind === "memorial" ? entry.date : "");
      this._setCivilDate("birth", entry.kind === "birthday" ? entry.date : "");
      this._el("after-night").checked = Boolean(entry.after_night);
      this._el("day").value = entry.hebrew_day || "";
      this._el("month").value = entry.hebrew_month || "";
      this._el("year").value = entry.hebrew_year || "";
    }
    this._show("edit"); this._updateForm(); this._el("name").focus();
  }

  _draft() {
    const memorial = this._el("kind-memorial").checked;
    const gregorian = this._el("calendar-gregorian").checked;
    const record = {kind: memorial ? "memorial" : "birthday", name: this._el("name").value, calendar: gregorian || !memorial ? "gregorian" : "hebrew"};
    if (!memorial) record.date = this._civilDate("birth");
    else if (gregorian) Object.assign(record, {date: this._civilDate("death"), after_night: this._el("after-night").checked});
    else Object.assign(record, {hebrew_day: Number(this._el("day").value), hebrew_month: Number(this._el("month").value), hebrew_year: this._el("year").value ? Number(this._el("year").value) : null});
    return record;
  }

  async _updateForm() {
    let record = this._draft();
    const memorial = record.kind === "memorial";
    const gregorian = record.calendar === "gregorian";
    const mode = `${record.kind}/${record.calendar}`;
    const toHebrew = this._activeMode === "memorial/gregorian" && mode === "memorial/hebrew";
    const toGregorian = this._activeMode === "memorial/hebrew" && mode === "memorial/gregorian";
    if (toGregorian && !this._pendingConversion && !this._matchesGregorianPreview()) {
      // A manually changed Hebrew date no longer describes the cached civil
      // source. Require a fresh civil date instead of restoring the old one.
      this._setCivilDate("death", "");
      this._el("after-night").checked = false;
      record = this._draft();
    }
    if (toHebrew) this._pendingConversion = {kind:"memorial", name:record.name, calendar:"gregorian", date:this._civilDate("death"), after_night:this._el("after-night").checked};
    if (mode !== "memorial/hebrew") this._pendingConversion = null;
    const preview = this._pendingConversion || record;
    if (memorial && (gregorian || toHebrew)) {
      // Clear stale values immediately, including while conversion is pending.
      this._setHebrewFields(null);
      this._gregorianPreview = null;
    }
    this._activeMode = mode;
    for (const [id, active] of [["death", memorial], ["gregorian-death", memorial && gregorian], ["hebrew-death", memorial && !gregorian], ["birth", !memorial]]) {
      this._el(id).hidden = !active; this._el(id).disabled = !active;
    }
    this._el("summary-label").textContent = this._text(memorial ? "converted" : "annual");
    this._el("summary").textContent = memorial ? this._text("chooseDate") : record.date;
    this._el("error").textContent = "";
    const generation = ++this._previewGeneration;
    if (!memorial || (preview.calendar === "gregorian" ? !preview.date : !preview.hebrew_day || !preview.hebrew_month)) return;
    try {
      const result = await this._hass.callWS({type:"hmemorial/entries/preview", entry:preview});
      if (generation !== this._previewGeneration) return;
      if (preview.calendar === "gregorian") {
        this._setHebrewFields(result);
        this._gregorianPreview = result;
        this._pendingConversion = null;
      }
      this._el("summary").textContent = this._dateLabel(result);
    } catch (err) {
      if (generation === this._previewGeneration) { this._pendingConversion = null; this._el("summary").textContent = ""; this._error(err); }
    }
  }

  _setHebrewFields(record) {
    this._el("day").value = record?.hebrew_day || "";
    this._el("month").value = record?.hebrew_month || "";
    this._el("year").value = record?.hebrew_year || "";
  }

  _civilFields(prefix) {
    const t = key => this._text(key);
    return `<div class="dates">
      <label class="field" for="${prefix}-day"><span>${t("day")} *</span><select id="${prefix}-day" required><option value="">—</option></select></label>
      <label class="field" for="${prefix}-month"><span>${t("month")} *</span><select id="${prefix}-month" required><option value="">—</option></select></label>
      <label class="field year" for="${prefix}-year"><span>${t("year")} *</span><input id="${prefix}-year" type="number" min="1" max="9999" step="1" inputmode="numeric" placeholder="1975" required aria-describedby="${prefix}-year-help"></label>
    </div><p class="help" id="${prefix}-year-help">${t("yearHint")}</p>`;
  }

  _setCivilDate(prefix, value) {
    const parts = value?.match(/^(\d{4})-(\d{2})-(\d{2})$/);
    this._el(prefix + "-year").value = parts ? Number(parts[1]) : "";
    this._el(prefix + "-month").value = parts ? Number(parts[2]) : "";
    this._el(prefix + "-day").value = parts ? Number(parts[3]) : "";
    this._el(prefix + "-day").setCustomValidity("");
  }

  _civilDate(prefix) {
    const dayInput = this._el(prefix + "-day");
    const monthInput = this._el(prefix + "-month");
    const yearInput = this._el(prefix + "-year");
    dayInput.setCustomValidity("");
    if (!dayInput.value || !monthInput.value || !yearInput.value) return "";
    const day = Number(dayInput.value), month = Number(monthInput.value), year = Number(yearInput.value);
    const date = new Date(0);
    date.setUTCHours(12,0,0,0); date.setUTCFullYear(year,month-1,day);
    const today = new Date();
    const iso = `${String(year).padStart(4,"0")}-${String(month).padStart(2,"0")}-${String(day).padStart(2,"0")}`;
    const latest = `${today.getFullYear()}-${String(today.getMonth()+1).padStart(2,"0")}-${String(today.getDate()).padStart(2,"0")}`;
    if (!Number.isInteger(year) || year < 1 || year > 9999 || date.getUTCFullYear() !== year || date.getUTCMonth() !== month-1 || date.getUTCDate() !== day || iso > latest) {
      dayInput.setCustomValidity(this._text("invalidCivilDate"));
      return "";
    }
    return iso;
  }

  _matchesGregorianPreview() {
    const record = this._gregorianPreview;
    return record && Number(this._el("day").value) === record.hebrew_day && Number(this._el("month").value) === record.hebrew_month && (this._el("year").value ? Number(this._el("year").value) : null) === record.hebrew_year;
  }

  _busy(busy) {
    this._el("save").textContent = this._text(busy ? "saving" : "save");
    this._el("form").inert = busy;
    this._el("delete-view").inert = busy;
    this._el("form").setAttribute("aria-busy", String(busy));
  }

  async _save() {
    this._busy(true); this._previewGeneration++;
    try {
      const message = {type:"hmemorial/entries/save", entry:this._draft()};
      if (this._editing) Object.assign(message, {entry_id:this._editing.id, revision:this._editing.revision});
      await this._hass.callWS(message);
      this._selectKind(message.entry.kind);
      this._show("list"); this._el("notice").textContent = this._text("saved"); this._el("add").focus();
    } catch (err) { this._error(err); }
    finally { this._busy(false); }
  }

  async _delete() {
    this._busy(true);
    try {
      await this._hass.callWS({type:"hmemorial/entries/delete", entry_id:this._deleting.id, revision:this._deleting.revision});
      this._show("list"); this._el("notice").textContent = this._text("deleted"); this._el("add").focus();
    } catch (err) { this._error(err); }
    finally { this._busy(false); }
  }
}

if (!customElements.get("hmemorial-manager-card")) customElements.define("hmemorial-manager-card", HmemorialManagerCard);
window.customCards = window.customCards || [];
if (!window.customCards.some(card => card.type === "hmemorial-manager-card")) window.customCards.push({type:"hmemorial-manager-card", name:"HMemorial — Manage entries", description:"Add, edit and delete memorials and birthdays"});
