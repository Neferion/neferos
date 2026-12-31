// Le icone sul desktop, a scelta come su Windows. GNOME di suo non ne ha: queste stanno sopra lo sfondo e sotto le finestre, in colonna da in
// alto a sinistra. Quali sono lo dice un file, una per riga: lo scrive il Portale, che poi chiama Icone() sulla porta di extension.js.
// SPDX-FileCopyrightText: 2026 Neferion & Claude AI
// SPDX-License-Identifier: GPL-2.0-or-later
import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import GObject from 'gi://GObject';
import Pango from 'gi://Pango';
import Shell from 'gi://Shell';
import St from 'gi://St';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';

const ELENCO = GLib.build_filenamev([GLib.get_user_config_dir(), 'neferos', 'sul-desktop']);
const ITALIANO = GLib.get_language_names()[0].startsWith('it');
const dico = (italiano, inglese) => ITALIANO ? italiano : inglese;
const LARGA = 104, ALTA = 112, BORDO = 10;

function cartella(quale, disegno) {
    const dove = GLib.get_user_special_dir(quale);
    // Chi l'ha tolta dalle sue cartelle se la ritrova uguale alla home
    return dove && dove !== GLib.get_home_dir()
        ? {nome: GLib.path_get_basename(dove), disegno, apre: GLib.filename_to_uri(dove, null)} : null;
}

function comeSiChiama() {
    const vero = GLib.get_real_name();
    const nome = (vero && vero !== 'Unknown' ? vero : GLib.get_user_name()).split(' ')[0];
    return nome === nome.toLowerCase() ? nome.charAt(0).toUpperCase() + nome.slice(1) : nome;
}

// Le stesse di scrivania.py, nel Portale
const TUTTE = {
    'computer': () => ({nome: dico('Questo PC', 'This PC'), disegno: 'computer', comando: 'neferos-portale --sezione computer'}),
    'utente': () => ({nome: comeSiChiama(), disegno: 'user-home', apre: GLib.filename_to_uri(GLib.get_home_dir(), null)}),
    'documenti': () => cartella(GLib.UserDirectory.DIRECTORY_DOCUMENTS, 'folder-documents'),
    'scaricati': () => cartella(GLib.UserDirectory.DIRECTORY_DOWNLOAD, 'folder-download'),
    'immagini': () => cartella(GLib.UserDirectory.DIRECTORY_PICTURES, 'folder-pictures'),
    'musica': () => cartella(GLib.UserDirectory.DIRECTORY_MUSIC, 'folder-music'),
    'video': () => cartella(GLib.UserDirectory.DIRECTORY_VIDEOS, 'folder-videos'),
    'rete': () => ({nome: dico('Rete', 'Network'), disegno: 'folder-network', apre: 'network:///'}),
    'cestino': () => ({nome: dico('Cestino', 'Trash'), disegno: 'user-trash', apre: 'trash:///'}),
    'gaming-center': () => ({nome: 'Gaming Center', disegno: 'org.neferos.GamingCenter', app: 'org.neferos.GamingCenter.desktop'}),
    'portale': () => ({nome: dico('Portale NeferOS', 'NeferOS Portal'), disegno: 'org.neferos.Portale', app: 'org.neferos.Portale.desktop'}),
};

function leggi() {
    try {
        const [, dentro] = GLib.file_get_contents(ELENCO);
        return new TextDecoder().decode(dentro).split('\n').filter(id => id in TUTTE);
    } catch {
        return [];
    }
}

const Icona = GObject.registerClass(
class NeferosIcona extends St.Button {
    _init(id, cosa, tutte) {
        super._init({style_class: 'neferos-icona', can_focus: true, track_hover: true, accessible_name: cosa.nome});
        this.id = id;
        this._cosa = cosa;
        this._ultimo = 0;
        const dentro = new St.BoxLayout({orientation: Clutter.Orientation.VERTICAL, x_expand: true});
        this.figura = new St.Icon({icon_name: cosa.disegno, icon_size: 64, x_align: Clutter.ActorAlign.CENTER});
        const nome = new St.Label({text: cosa.nome, x_align: Clutter.ActorAlign.CENTER});
        nome.clutter_text.set({
            line_wrap: true, line_wrap_mode: Pango.WrapMode.WORD_CHAR, line_alignment: Pango.Alignment.CENTER, ellipsize: Pango.EllipsizeMode.END,
        });
        dentro.add_child(this.figura);
        dentro.add_child(nome);
        this.set_child(dentro);
        // Il menu, come lo apre GNOME sulle app: tasto destro, un dito tenuto fermo, il tasto Menu della tastiera
        const destro = new Clutter.ClickGesture({required_button: Clutter.BUTTON_SECONDARY, recognize_on_press: true});
        const lungo = new Clutter.LongPressGesture();
        for (const gesto of [destro, lungo]) {
            gesto.connect('recognize', () => tutte.menu(this));
            this.add_action(gesto);
        }
        this.connect('popup-menu', () => tutte.menu(this, true));
    }

    // Con il mouse un clic la sceglie e due la aprono, come su Windows. Con un dito, o con Invio, si apre subito
    vfunc_clicked() {
        const mouse = Clutter.get_current_event()?.type() === Clutter.EventType.BUTTON_RELEASE;
        const ora = GLib.get_monotonic_time() / 1000;
        const doppio = ora - this._ultimo < global.stage.context.get_settings().double_click_time;
        this._ultimo = doppio ? 0 : ora;
        this.grab_key_focus();
        if (!mouse || doppio)
            this.apri();
    }

    apri() {
        global.stage.set_key_focus(null);
        if (this._cosa.app)
            Shell.AppSystem.get_default().lookup_app(this._cosa.app)?.activate();
        else if (this._cosa.comando)
            lancia(Gio.AppInfo.create_from_commandline(this._cosa.comando, 'NeferOS', Gio.AppInfoCreateFlags.SUPPORTS_STARTUP_NOTIFICATION));
        else
            lancia(Gio.AppInfo.get_default_for_type('inode/directory', false), this._cosa.apre);
    }
});

function lancia(app, ...dove) {
    app?.launch_uris_async(dove, global.create_app_launch_context(global.get_current_time(), -1), null, (_app, esito) => {
        try {
            app.launch_uris_finish(esito);
        } catch (errore) {
            Main.notifyError(dico('Non si apre', "It won't open"), errore.message);
        }
    });
}

export class Icone {
    constructor() {
        // Riceve le frecce della tastiera, ma non occupa posto: fra un'icona e l'altra il tasto destro resta quello dello sfondo
        this._strato = new St.Widget({name: 'neferos-icone', reactive: true, width: 0, height: 0});
        // Gli sfondi, quando cambiano, si mettono sotto a tutto: questo resta davanti a loro, e dietro alle finestre
        Main.layoutManager._backgroundGroup.add_child(this._strato);
        // Con Ctrl+Alt+Tab ci si arriva dalla tastiera, e poi ci si muove con le frecce
        Main.ctrlAltTabManager.addGroup(this._strato, dico('Icone sul desktop', 'Desktop icons'), 'user-desktop-symbolic');
        // Un clic fuori non ne lascia scelta nessuna. Qui non arrivano quelli dentro le finestre, che la tolgono da sole
        global.stage.connectObject('button-press-event', () => {
            if (global.stage.key_focus && this._strato.contains(global.stage.key_focus))
                global.stage.set_key_focus(null);
            return Clutter.EVENT_PROPAGATE;
        }, this);
        global.display.connectObject('workareas-changed', () => this._metti(), this);
        // Durante la panoramica GNOME nasconde tutto quello che sta sul desktop: al ritorno non devono comparire di colpo
        Main.overview.connectObject('showing', () => this._strato.set_opacity(0), 'hidden', () => this._strato.ease({opacity: 255, duration: 200}), this);
        this._cestino = Gio.File.new_for_uri('trash:///');
        this.rileggi();
    }

    distruggi() {
        this._guardia?.cancel();
        this._menu?.destroy();
        this._strato.destroy();
        this._guardia = this._menu = this._strato = this._quelCestino = null;
        global.stage.disconnectObject(this);
        global.display.disconnectObject(this);
        Main.overview.disconnectObject(this);
    }

    rileggi() {
        this._strato.destroy_all_children();
        for (const id of leggi()) {
            const cosa = TUTTE[id]();
            if (cosa)
                this._strato.add_child(new Icona(id, cosa, this));
        }
        this._strato.visible = this._strato.get_n_children() > 0;
        this._metti();
        this._guardaIlCestino();
    }

    // In colonna, e quando la colonna finisce se ne comincia un'altra
    _metti() {
        const {x, y, height} = Main.layoutManager.getWorkAreaForMonitor(Main.layoutManager.primaryIndex);
        const scala = St.ThemeContext.get_for_stage(global.stage).scale_factor;
        const inColonna = Math.max(1, Math.floor((height - BORDO * scala) / (ALTA * scala)));
        this._strato.get_children().forEach((icona, n) => {
            icona.set_size(LARGA * scala, ALTA * scala);
            icona.set_position(x + (BORDO + Math.floor(n / inColonna) * LARGA) * scala, y + (BORDO + n % inColonna * ALTA) * scala);
        });
    }

    // Vuoto o pieno. Lo si guarda solo se l'icona c'e'
    _guardaIlCestino() {
        this._guardia?.cancel();
        this._guardia = null;
        const icona = this._strato.get_children().find(i => i.id === 'cestino');
        this._quelCestino = icona;
        if (!icona)
            return;
        const guarda = () => this._cestino.query_info_async('trash::item-count', Gio.FileQueryInfoFlags.NONE, GLib.PRIORITY_DEFAULT, null, (file, esito) => {
            // La risposta puo' arrivare quando l'icona e' gia' stata tolta, o rifatta
            if (this._quelCestino !== icona)
                return;
            try {
                const pieno = file.query_info_finish(esito).get_attribute_uint32('trash::item-count') > 0;
                icona.figura.icon_name = pieno ? 'user-trash-full' : 'user-trash';
            } catch {
                // Senza il suo servizio resta quello vuoto
            }
        });
        try {
            this._guardia = this._cestino.monitor_directory(Gio.FileMonitorFlags.NONE, null);
            this._guardia.connect('changed', guarda);
        } catch {
            // Qui il cestino non si puo' sorvegliare
        }
        guarda();
    }

    menu(icona, tastiera = false) {
        icona.grab_key_focus();
        this._menu?.destroy();
        const menu = this._menu = new PopupMenu.PopupMenu(icona, 0.5, St.Side.LEFT);
        menu.addAction(dico('Apri', 'Open'), () => icona.apri());
        menu.addAction(dico('Togli dal desktop', 'Remove from the desktop'), () => this._togli(icona.id));
        menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
        menu.addAction(dico('Scegli le icone…', 'Choose the icons…'), () => lancia(Gio.AppInfo.create_from_commandline(
            'neferos-portale --sezione aspetto', 'NeferOS', Gio.AppInfoCreateFlags.SUPPORTS_STARTUP_NOTIFICATION)));
        menu.connect('open-state-changed', (_menu, aperto) => icona[aperto ? 'add_style_pseudo_class' : 'remove_style_pseudo_class']('checked'));
        Main.uiGroup.add_child(menu.actor);
        menu.actor.hide();
        this._gestore = new PopupMenu.PopupMenuManager(icona);
        this._gestore.addMenu(menu);
        menu.open();
        if (tastiera)
            menu.actor.navigate_focus(null, St.DirectionType.TAB_FORWARD, false);
    }

    _togli(id) {
        GLib.file_set_contents(ELENCO, leggi().filter(altro => altro !== id).map(altro => `${altro}\n`).join(''));
        this.rileggi();
    }
}
