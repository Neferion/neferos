"""I mattoni della finestra: scritte, righe, griglie e pagine, usati da tutte le sezioni."""

import threading

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk, Pango  # noqa: E402

import sistema  # noqa: E402
from lingua import dico  # noqa: E402


def etichetta(testo, classe=None, **altro):
    scritta = Gtk.Label(**{"label": testo, "xalign": 0, "wrap": True, "wrap_mode": Pango.WrapMode.WORD_CHAR, **altro})
    if classe:
        scritta.add_css_class(classe)
    return scritta


def in_disparte(lavoro, poi):
    """Esegue lavoro() fuori dalla finestra e consegna il risultato a poi(risultato, errore)."""

    def gira():
        try:
            esito, errore = lavoro(), None
        except Exception as e:
            esito, errore = None, sistema.in_parole_semplici(e)
        GLib.idle_add(lambda: poi(esito, errore) and False)

    threading.Thread(target=gira, daemon=True).start()


def segui_i_colori():
    """GTK legge i colori della cartella personale solo quando un programma parte. I nostri li rileggono anche quando si cambia stile."""
    schermo, cartella, aspetto, attuali = Gdk.Display.get_default(), sistema.CONFIG / "gtk-4.0", Adw.StyleManager.get_default(), []

    def chiaro_o_scuro(*_):
        # Nel foglio ci sono i colori della notte e quelli del giorno. Quali valgono GTK lo sa per i suoi, a questi va detto
        for foglio in attuali:
            foglio.set_property("prefers-color-scheme", Gtk.InterfaceColorScheme.DARK if aspetto.get_dark() else Gtk.InterfaceColorScheme.LIGHT)

    def rileggi(_guardia, _file, _altro, evento):
        if evento != Gio.FileMonitorEvent.CHANGES_DONE_HINT or not (cartella / "gtk.css").exists():
            return
        nuovi, vecchi = Gtk.CssProvider(), attuali[:]
        attuali[:] = [nuovi]
        chiaro_o_scuro()
        nuovi.load_from_path(str(cartella / "gtk.css"))
        Gtk.StyleContext.add_provider_for_display(schermo, nuovi, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
        for foglio in vecchi:
            Gtk.StyleContext.remove_provider_for_display(schermo, foglio)

    aspetto.connect("notify::dark", chiaro_o_scuro)
    guardia = Gio.File.new_for_path(str(cartella / "neferos-colori.css")).monitor_file(Gio.FileMonitorFlags.NONE, None)
    guardia.connect("changed", rileggi)
    return guardia


class Griglia(Gtk.FlowBox):
    def __init__(self, massimo=4):
        super().__init__(selection_mode=Gtk.SelectionMode.NONE, homogeneous=True, column_spacing=14, row_spacing=14,
                         min_children_per_line=1, max_children_per_line=massimo, valign=Gtk.Align.START, vexpand=False, vexpand_set=True)

    def riempi(self, elementi):
        self.remove_all()
        for elemento in elementi:
            figlio = Gtk.FlowBoxChild(child=elemento, focusable=False)
            self.append(figlio)


def pagina(*contenuti):
    """Una pagina che scorre, con il contenuto al centro e della larghezza giusta."""
    colonna = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=26, margin_top=12, margin_bottom=36, margin_start=24, margin_end=24)
    for contenuto in contenuti:
        colonna.append(contenuto)
    return Gtk.ScrolledWindow(child=Adw.Clamp(child=colonna, maximum_size=1080, tightening_threshold=900),
                              hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True)


def testata(titolo, testo):
    scatola = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
    scatola.append(etichetta(titolo, "titolo-sezione"))
    scatola.append(etichetta(testo, "dim-label"))
    return scatola


def blocco(titolo, *contenuti, testo=""):
    scatola = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    testa = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
    testa.append(etichetta(titolo, "titolo-gruppo"))
    if testo:
        testa.append(etichetta(testo, "dim-label"))
    scatola.append(testa)
    for contenuto in contenuti:
        scatola.append(contenuto)
    return scatola


def riga(titolo, testo="", simbolo=None, coda=None, classe=None):
    voce = Adw.ActionRow(title=titolo, subtitle=testo, use_markup=False)
    if simbolo:
        immagine = Gtk.Image(icon_name=simbolo)
        immagine.add_css_class(classe or ("acceso" if simbolo == "gc-fatto-symbolic" else "spento"))
        voce.add_prefix(immagine)
    if coda:
        voce.add_suffix(coda)
    return voce


def pulsante(scritta, fai, principale=False, **altro):
    """Il pulsante in fondo a una riga: sempre largo uguale, così in colonna stanno allineati."""
    bottone = Gtk.Button(**{"label": scritta, "valign": Gtk.Align.CENTER, "width_request": 96, **altro})
    if principale:
        bottone.add_css_class("suggested-action")
    bottone.connect("clicked", lambda _b: fai())
    return bottone


class Comando(Gtk.Box):
    """Una riga da copiare, come le opzioni di avvio di Steam, con il suo pulsante."""

    def __init__(self, finestra, copiato):
        super().__init__(spacing=12, margin_top=12)
        self.scritta = etichetta("%command%", "opzioni", selectable=True, hexpand=True)
        self.append(self.scritta)
        self.append(pulsante(dico("Copia"), lambda: (self.get_clipboard().set(self.scritta.get_label()), finestra.avvisa(copiato)), True))

    def componi(self, prima=(), dopo=()):
        self.scritta.set_label(" ".join([*prima, "%command%", *dopo]))
