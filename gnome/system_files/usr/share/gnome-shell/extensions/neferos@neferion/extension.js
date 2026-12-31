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

// Temi che cambiano insieme a Notte e Giorno. Chi ne sceglie un altro se lo tiene.
const COPPIE = [
    ['icon-theme', {notte: 'WhiteSur-dark', giorno: 'WhiteSur-light'}],
    ['gtk-theme', {notte: 'NeferOS-Notte', giorno: 'NeferOS-Giorno'}],
    ['gtk-theme', {notte: 'WhiteSur-Scuro', giorno: 'WhiteSur-Chiaro'}],
];
// Il colore in risalto di partenza dei due stili
const RISALTO = {neferos: 'yellow', whitesur: 'blue'};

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
        this._interfaccia.connectObject(
            'changed::color-scheme', () => this._giornoNotte(),
            'changed::accent-color', () => this._accorda(),
            'changed::gtk-theme', () => this._accorda(), this);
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
        this._scrivaniaSubito();
        this._chiaro('prefer-light');
        this._colora();
        this._disponi();
        this._giornoNotte();
    }

    // Resta accesa anche sulla schermata di blocco, dove servono solo i colori
    disable() {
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

    // Le app GTK leggono i colori da un file nella cartella personale, e il terminale dalle sue impostazioni: li cambia questo
    _accorda() {
        this._colora();
        if (!Main.sessionMode.isGreeter)
            Gio.Subprocess.new(['/usr/libexec/neferos-aggiorna-utente', '--subito'], Gio.SubprocessFlags.NONE);
    }

    // Colori. Lo stile e' quello del tema delle app GTK 3: cambiando quello cambia tutto. Con il suo colore in risalto (il
    // giallo per NeferOS, che diventa oro, il blu per WhiteSur) si usa la tinta dello stile; con gli altri quella di GNOME.
    // Chi accende il contrasto elevato vede lo stile di GNOME fatto apposta.
    _colora() {
        if (St.Settings.get().high_contrast) {
            this._indossa(null);
            return;
        }
        const ora = Main.getStyleVariant() === 'light' ? 'giorno' : 'notte';
        const stile = this._interfaccia.get_string('gtk-theme').startsWith('WhiteSur-') ? 'whitesur' : 'neferos';
        const oro = this._interfaccia.get_string('accent-color') === RISALTO[stile];
        this._indossa(`${stile}-${ora}${oro ? '-oro' : ''}.css`);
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
