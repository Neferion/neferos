// NeferOS per GNOME Shell. I colori stanno in STILE-notte.css e STILE-giorno.css, creati durante la build da quelli
// di GNOME (gnome/build_files/tema.py); quelli con "oro" hanno anche il colore in risalto dello stile. Qui solo quello
// che un foglio di stile non puo' fare.
// SPDX-FileCopyrightText: 2026 Neferion & Claude AI
// SPDX-License-Identifier: GPL-2.0-or-later
import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GObject from 'gi://GObject';
import Pango from 'gi://Pango';
import Shell from 'gi://Shell';
import St from 'gi://St';

import {AppMenu} from 'resource:///org/gnome/shell/ui/appMenu.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';

import {Icone} from './icone.js';

// Lo stile e' quello del tema delle app GTK 3
const TEMI = {
    neferos: {notte: 'NeferOS-Notte', giorno: 'NeferOS-Giorno'},
    whitesur: {notte: 'WhiteSur-Scuro', giorno: 'WhiteSur-Chiaro'},
};
// Le icone dei due stili. La famiglia WhiteSur e' quella con i nostri disegni, l'altra e' come su macOS: vedi build_files/aspetto/icone.sh
const ICONE = {
    neferos: {notte: 'WhiteSur-dark', giorno: 'WhiteSur-light'},
    whitesur: {notte: 'NeferOSWhiteSur-dark', giorno: 'NeferOSWhiteSur-light'},
};
// Temi che cambiano insieme a Notte e Giorno. Chi ne sceglie un altro se lo tiene.
const COPPIE = [
    ...Object.values(ICONE).map(coppia => ['icon-theme', coppia]),
    ...Object.values(TEMI).map(coppia => ['gtk-theme', coppia]),
];
// Il colore in risalto di partenza dei due stili
const RISALTO = {neferos: 'yellow', whitesur: 'blue'};

// Il Portale e "ujust neferos-aspetto" non cambiano le impostazioni da soli: lo chiedono qui. Se un altro programma ne cambia una
// mentre GNOME Shell fa pulizia della memoria, e dopo un cambio di tema la fa sempre, ogni tanto la scrivania si blocca per sempre
// (https://gitlab.gnome.org/GNOME/gjs/-/issues/696). Quelle che cambia GNOME Shell stesso non danno problemi.
const PORTA = `<node><interface name="org.neferos.Stile"><method name="Scegli">
    <arg type="s" name="stile" direction="in"/><arg type="s" name="ora" direction="in"/></method><method name="Icone"/></interface></node>`;

let appenaAcceso = true;

// Il nome dell'app in uso, accanto al logo. Il menu e' quello che GNOME mostra nel dock col tasto destro.
const NomeApp = GObject.registerClass(
class NeferosNomeApp extends PanelMenu.Button {
    _init() {
        super._init(0.0, 'NeferOS');
        this.add_style_class_name('neferos-app');
        this._nome = new St.Label({y_align: Clutter.ActorAlign.CENTER});
        this._nome.clutter_text.ellipsize = Pango.EllipsizeMode.END;
        this.label_actor = this._nome;
        this.add_child(this._nome);

        this._menuApp = new AppMenu(this);
        this._menuApp.connect('open-state-changed', (_menu, aperto) => aperto || this.aggiorna());
        this.setMenu(this._menuApp);

        this._finestre = Shell.WindowTracker.get_default();
        this._finestre.connectObject('notify::focus-app', () => this.aggiorna(), this);
        global.display.connectObject('notify::focus-window', () => this.aggiorna(), this);
        Main.overview.connectObject('showing', () => this.aggiorna(), 'hiding', () => this.aggiorna(), this);
        this.aggiorna();
    }

    aggiorna() {
        // Col menu aperto non si cambia app: sparirebbe da sotto il mouse
        if (this._menuApp.isOpen)
            return;
        const coperta = Main.overview.visibleTarget || Main.sessionMode.currentMode !== 'user';
        const app = coperta ? null : this._finestre.focus_app;
        this._menuApp.setApp(app);
        // Molti giochi non hanno una voce nel menu, e GNOME li chiama "Sconosciuto": si usa il titolo della finestra
        const titolo = app?.is_window_backed() ? global.display.focus_window?.title : null;
        this._nome.text = titolo || app?.get_name() || '';
        this.container.visible = app !== null;
    }
});

export default class NeferOS extends Extension {
    enable() {
        this._foglio = null;
        this._interfaccia = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});
        this._stile = this._qualeStile();
        this._interfaccia.connectObject(
            'changed::color-scheme', () => this._giornoNotte(),
            'changed::accent-color', () => this._accorda(),
            'changed::gtk-theme', () => {
                this._accordaIcone();
                this._accorda();
            }, this);
        // GNOME ha gia' cambiato il suo foglio di stile quando arrivano questi avvisi
        St.Settings.get().connectObject(
            'notify::color-scheme', () => this._colora(),
            'notify::high-contrast', () => this._colora(), this);
        Main.sessionMode.connectObject('updated', () => {
            this._chiaro('prefer-light');
            this._disponi();
        }, this);
        if (Main.sessionMode.isGreeter)
            Main.uiGroup.add_style_class_name('neferos-accesso');
        if (!Main.sessionMode.isGreeter) {
            this._porta = Gio.DBusExportedObject.wrapJSObject(PORTA, this);
            this._porta.export(Gio.DBus.session, '/org/neferos/Stile');
            this._icone = new Icone();
        }
        this._scrivaniaSubito();
        this._chiaro('prefer-light');
        this._colora();
        this._disponi();
        this._giornoNotte();
        // Chi aveva gia' scelto WhiteSur quando le icone erano uguali nei due stili
        this._accordaIcone();
    }

    // Resta accesa anche sulla schermata di blocco, dove servono solo i colori
    disable() {
        this._porta?.unexport();
        this._icone?.distruggi();
        this._porta = this._icone = null;
        this._interfaccia.disconnectObject(this);
        St.Settings.get().disconnectObject(this);
        Main.sessionMode.disconnectObject(this);
        Main.layoutManager.disconnectObject(this);
        this._nomeApp?.destroy();
        this._nomeApp = null;
        if (this._prima) {
            Object.assign(this._pannello, this._prima);
            this._pannello = this._prima = null;
            Main.panel._updatePanel();
        }
        this._indossa(null);
        this._chiaro('prefer-dark');
        Main.uiGroup.remove_style_class_name('neferos-accesso');
        this._interfaccia = null;
    }

    // All'accesso GNOME apre la panoramica, qui si vede subito la scrivania. Se la panoramica non e' ancora
    // partita si dice a GNOME che non c'e', e poi torna al suo posto. Se si sta gia' aprendo si aspetta che
    // finisca: chiuderla a meta' lascerebbe l'accesso in sospeso per sempre.
    _scrivaniaSubito() {
        if (!appenaAcceso)
            return;
        appenaAcceso = false;
        const chiudi = () => Main.overview.visible && Main.overview.hide();
        if (!Main.layoutManager._startingUp) {
            chiudi();
            return;
        }
        const nascosta = Main.sessionMode.hasOverview && !Main.overview.visible;
        if (nascosta)
            Main.sessionMode.hasOverview = false;
        Main.layoutManager.connectObject('startup-complete', () => {
            if (nascosta)
                Main.sessionMode.hasOverview = true;
            Main.layoutManager.disconnectObject(this);
            chiudi();
        }, this);
    }

    // Con "Stile scuro" spento GNOME schiarisce le app ma lascia scuri barra e menu ("prefer-dark"). Con
    // "prefer-light" schiarisce tutto insieme. A ogni cambio di modalita' GNOME rimette il suo valore.
    _chiaro(preferenza) {
        if (Main.sessionMode.colorScheme === preferenza)
            return;
        Main.sessionMode.colorScheme = preferenza;
        St.Settings.get().notify('color-scheme');
    }

    // Chiamata da fuori: vedi PORTA. Quando finisce le impostazioni sono gia' scritte, e chi ha chiamato le puo' leggere.
    Scegli(stile, ora) {
        const tema = TEMI[stile]?.[ora];
        if (!tema)
            throw new Error(`${stile} ${ora}?`);
        this._interfaccia.set_string('gtk-theme', tema);
        this._interfaccia.set_string('color-scheme', ora === 'notte' ? 'prefer-dark' : 'default');
        Gio.Settings.sync();
    }

    // Il Portale ha appena cambiato l'elenco delle icone sul desktop
    Icone() {
        this._icone.rileggi();
    }

    _qualeStile() {
        return this._interfaccia.get_string('gtk-theme').startsWith('WhiteSur-') ? 'whitesur' : 'neferos';
    }

    // Le icone vanno con il tema delle app: stesso stile e stessa ora. Chi ne ha scelte di un altro se le tiene.
    _accordaIcone() {
        if (Main.sessionMode.isGreeter)
            return;
        const tema = this._interfaccia.get_string('gtk-theme');
        const attuali = this._interfaccia.get_string('icon-theme');
        if (!Object.values(ICONE).some(coppia => Object.values(coppia).includes(attuali)))
            return;
        for (const [stile, coppia] of Object.entries(TEMI)) {
            const ora = Object.keys(coppia).find(quale => coppia[quale] === tema);
            if (ora && ICONE[stile][ora] !== attuali)
                this._interfaccia.set_string('icon-theme', ICONE[stile][ora]);
        }
    }

    // Il colore in risalto va dietro allo stile, ma solo se era quello di partenza dell'altro. Poi le app GTK, che leggono i colori
    // da un file nella cartella personale, e il terminale, che li ha nelle sue impostazioni: li cambia neferos-aggiorna-utente.
    _accorda() {
        const prima = this._stile;
        this._stile = this._qualeStile();
        if (this._stile !== prima && this._interfaccia.get_string('accent-color') === RISALTO[prima]) {
            this._interfaccia.set_string('accent-color', RISALTO[this._stile]);
            // Scritto davvero, prima che parta chi lo legge
            Gio.Settings.sync();
        }
        this._colora();
        if (!Main.sessionMode.isGreeter)
            Gio.Subprocess.new(['/usr/libexec/neferos-aggiorna-utente', '--subito'], Gio.SubprocessFlags.NONE);
    }

    // Colori. Con il suo colore in risalto (il giallo per NeferOS, che diventa oro, il blu per WhiteSur) si usa la tinta dello
    // stile; con gli altri quella di GNOME.
    // Chi accende il contrasto elevato vede lo stile di GNOME fatto apposta.
    _colora() {
        if (St.Settings.get().high_contrast) {
            this._indossa(null);
            return;
        }
        const ora = Main.getStyleVariant() === 'light' ? 'giorno' : 'notte';
        const oro = this._interfaccia.get_string('accent-color') === RISALTO[this._stile];
        this._indossa(`${this._stile}-${ora}${oro ? '-oro' : ''}.css`);
    }

    _indossa(foglio) {
        if (foglio === this._foglio)
            return;
        const tema = St.ThemeContext.get_for_stage(global.stage).get_theme();
        if (this._foglio)
            tema.unload_stylesheet(this.dir.get_child(this._foglio));
        if (foglio)
            tema.load_stylesheet(this.dir.get_child(foglio));
        this._foglio = foglio;
    }

    // Barra: l'ora va in fondo a destra e a sinistra, dopo il logo, c'e' il nome dell'app. Per l'ora si
    // cambia la disposizione che GNOME tiene per la barra, cosi' anche le notifiche si spostano da sole.
    _disponi() {
        if (Main.sessionMode.currentMode === 'user') {
            const pannello = Main.sessionMode.panel;
            if (!this._prima && pannello.center.includes('dateMenu')) {
                this._pannello = pannello;
                this._prima = {center: pannello.center, right: pannello.right};
                pannello.center = pannello.center.filter(voce => voce !== 'dateMenu');
                pannello.right = [...pannello.right, 'dateMenu'];
                Main.panel._updatePanel();
            }
            if (!this._nomeApp) {
                this._nomeApp = new NomeApp();
                Main.panel.addToStatusArea('neferos-app', this._nomeApp, -1, 'left');
            }
        }
        this._nomeApp?.aggiorna();
    }

    _giornoNotte() {
        if (Main.sessionMode.isGreeter)
            return;
        const ora = this._interfaccia.get_string('color-scheme') === 'prefer-dark' ? 'notte' : 'giorno';
        for (const [chiave, coppia] of COPPIE) {
            const attuale = this._interfaccia.get_string(chiave);
            if (attuale !== coppia[ora] && Object.values(coppia).includes(attuale))
                this._interfaccia.set_string(chiave, coppia[ora]);
        }
    }
}
