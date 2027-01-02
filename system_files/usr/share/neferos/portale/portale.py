"""La finestra del Portale NeferOS. È fatta con gli stessi pezzi del Gaming Center, e da lui eredita tutto quello che serve per
installare, avviare, mettere in fila i lavori e dire com'è andata."""

import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk, Pango  # noqa: E402

import aggiorna  # noqa: E402
import barra  # noqa: E402
import bazzite  # noqa: E402
import catalogo  # noqa: E402
import computer  # noqa: E402
import finestra as gc  # noqa: E402
import pc  # noqa: E402
import prepara  # noqa: E402
import scrivania  # noqa: E402
import sistema  # noqa: E402
import voci  # noqa: E402
from catalogo import VOCI  # noqa: E402
from lingua import ITALIANO, dico  # noqa: E402
from notifica import Notifica  # noqa: E402
from pezzi import Griglia, blocco, etichetta, in_disparte, pagina, pulsante, riga, testata  # noqa: E402

ID = "org.neferos.Portale"
CARTELLA = Path(__file__).resolve().parent
GUIDA = f"https://neferos.org/{'guida/ogni-giorno/' if ITALIANO else 'en/guide/every-day/'}"
NOVITA = f"https://neferos.org/{'scarica/#novita' if ITALIANO else 'en/download/#whats-new'}"
# I moduli per scrivere a chi fa NeferOS, nella lingua di chi scrive: sono i file di .github/ISSUE_TEMPLATE
MODULI = {voce: f"https://github.com/Neferion/neferos/issues/new?template={modulo}.yml" for voce, modulo in
          ((("segnala", "1-problema"), ("feedback", "2-feedback"), ("idea", "3-idea")) if ITALIANO else (("segnala", "4-problem"), ("feedback", "5-feedback"), ("idea", "6-idea")))}
SEGNO = sistema.CONFIG / "neferos/portale-visto"

VOCI.update({v.id: v for v in voci.programmi()})
gc.SEZIONE_DI.update({v.id: "film" for g in voci.FILM for v in g.voci} | {v.id: "programmi" for g in voci.PROGRAMMI for v in g.voci})
gc.RISERVA.update(film="np-schermo", programmi="gc-strumento")
sistema.APRE = "neferos-portale"  # chi apre i servizi messi nel menu da qui
sistema.ICONE.append(CARTELLA)
DA_WINDOWS = [(dico(titolo), dico(voci.SU_GNOME.get(titolo, testo) if pc.GNOME else testo), dove) for titolo, testo, dove in voci.DA_WINDOWS
              if not (pc.GNOME and dove == "barra")]


class Scheda(gc.Scheda):
    """Una scheda del Gaming Center, che per i servizi video ha anche "in Steam, per la TV"."""

    def _scrivi_menu(self, presente):
        super()._scrivi_menu(presente)
        if self.voce.id in voci.IN_STEAM:
            self.menu.append(dico("Mettilo in Steam a tutto schermo"), f"win.in-steam::{self.voce.id}")
            self.altro.set_sensitive(True)


class RigaBazzite(Adw.ActionRow):
    """Una voce di Bazzite: a destra un interruttore, un pulsante o un menu, secondo quello che sa fare. Dove si sceglie fra più cose,
    sul pulsante c'è scritto com'è adesso."""

    def __init__(self, finestra, azione):
        voce = azione.voce
        super().__init__(title=voce.nome, subtitle=voce.testo, use_markup=False)
        self.finestra, self.azione, self.muto = finestra, azione, False
        self.giro = Adw.Spinner(visible=False, valign=Gtk.Align.CENTER)
        self.add_suffix(self.giro)
        self.leva = self.bottone = None
        extra = dict(azione.opzioni)
        if azione.tipo == "leva":
            self.leva = Gtk.Switch(valign=Gtk.Align.CENTER)
            self.leva.connect("state-set", self._leva)
            for nome in azione.leva:
                extra.pop(nome)
        elif azione.tipo == "programma":
            self.bottone = pulsante(dico("Installa"), self._programma)
            extra.pop("install", None)
            extra.pop("uninstall", None)
        elif azione.tipo == "comando":
            self.bottone = pulsante(voce.pulsante or dico("Avvia"), lambda: finestra.esegui(azione))
        # Nel menu quella di adesso ha il segno: GTK lo mette da solo alle voci di un'azione che ricorda il suo stato
        self.modo = Gio.SimpleAction.new_stateful("modo", GLib.VariantType.new("s"), GLib.Variant("s", ""))
        self.modo.connect("activate", lambda _a, scelta: finestra.esegui(azione, scelta.get_string()))
        azioni = Gio.SimpleActionGroup()
        azioni.add_action(self.modo)
        self.insert_action_group("riga", azioni)
        if extra:
            menu = Gio.Menu()
            for nomi, come in (([n for n in extra if n in azione.modi], "riga.modo::{0}"), ([n for n in extra if n not in azione.modi], "win.bazzite::{1}\t{0}")):
                parte = Gio.Menu()
                for nome in nomi:
                    parte.append(azione.dice(nome) or extra[nome][0], come.format(nome, azione.id))
                if nomi:
                    menu.append_section(None, parte)
            if self.leva or self.bottone:
                self.add_suffix(Gtk.MenuButton(icon_name="gc-altro-symbolic", valign=Gtk.Align.CENTER, menu_model=menu, tooltip_text=dico("Altro"), css_classes=["flat", "circular"]))
            else:
                self.bottone = Gtk.MenuButton(label="…" if azione.si_legge else dico("Scegli"), valign=Gtk.Align.CENTER, menu_model=menu, width_request=96)
        if self.leva or self.bottone:
            self.add_suffix(self.leva or self.bottone)
            if not isinstance(self.bottone, Gtk.MenuButton):
                self.set_activatable_widget(self.leva or self.bottone)
        self.connect("map", lambda *_: finestra.chiedi_stato(azione))
        self.aggiorna()

    def aggiorna(self):
        occupato = self.finestra.occupato(self.azione.id)
        adesso = self.finestra.stati.get(self.azione.id)
        self.giro.set_visible(occupato)
        self.modo.set_enabled(not occupato)
        self.modo.set_state(GLib.Variant("s", adesso or ""))
        self.set_subtitle(f"{self.azione.voce.testo} {dico('Vale dal prossimo riavvio.')}" if self.azione.id in self.finestra.dal_riavvio else self.azione.voce.testo)
        for pezzo in (self.leva, self.bottone):
            if pezzo:
                # Un interruttore non si tocca finché non si sa com'è messo
                pezzo.set_sensitive(not occupato and (pezzo is not self.leva or bool(adesso)))
        if self.leva and not occupato:
            self.muto = True
            self.leva.set_active(bazzite.installato(adesso))
            self.leva.set_state(bazzite.installato(adesso))
            self.muto = False
        elif self.azione.tipo == "programma":
            c_e = bazzite.installato(adesso)
            si_toglie = "uninstall" in (self.azione.opzioni or {"uninstall": 1})
            self.bottone.set_label((dico("Togli") if si_toglie else dico("Installato")) if c_e else dico("Installa"))
            self.bottone.set_sensitive(not occupato and (si_toglie or not c_e))
        elif self.azione.tipo == "scelta" and self.azione.si_legge and adesso is not None:
            self.bottone.set_label(self.azione.dice(adesso) or dico("Scegli"))

    def _leva(self, _leva, acceso):
        if not self.muto:
            accendi, spegni = self.azione.leva
            self.finestra.esegui(self.azione, accendi if acceso else spegni)
            self.aggiorna()
        return True  # si sposta davvero solo quando il comando ha finito

    def _programma(self):
        self.finestra.esegui(self.azione, "uninstall" if bazzite.installato(self.finestra.stati.get(self.azione.id)) else "install")


class Portale(gc.Finestra):
    def __init__(self, app):
        Adw.ApplicationWindow.__init__(self, application=app, title=dico("Portale NeferOS"), default_width=1180, default_height=820,
                                       width_request=360, height_request=420, icon_name=ID)
        self.operaio = sistema.Operaio()
        self.fila = ThreadPoolExecutor(3)  # chi chiede a Bazzite com'è messa ogni voce
        self.compiti, self.presenti, self.schede = {}, set(), []
        self.azioni, self.stati, self.righe, self.chiesti, self.dal_riavvio = bazzite.leggi(), {}, {}, set(), set()
        self.accensioni = []  # le righe del menu di accensione, che cambiano insieme
        self.scheda_video, self.versione, self.riga_versione, self.temi, self.muto = None, None, None, [], False
        self.barre = []  # le tessere della barra: in Aspetto, e nella domanda del primo accesso
        Adw.StyleManager.get_default().connect("notify::dark", lambda *_: (self._disegna_le_barre(), self.tema_da_fuori()))
        self.stile_ora, self.cambi_di_tema = ("neferos", ""), 0
        self.aggiornamenti, self.canali, self.edizione, self.note_edizione = None, [], None, []
        self.da_sapere = {"presenti", "scheda", "tema"}
        self.nostre = {v.id: v for s in voci.SEZIONI for g in s[4] if isinstance(g, voci.Gruppo) for v in g.voci if isinstance(v, voci.Nostra)}

        for nome, fai in (("disinstalla", self._disinstalla), ("sito", self._sito), ("browser", self.nel_browser), ("installa", self.installa),
                          ("interruttore", self._interruttore), ("in-steam", self._in_steam)):
            self._azione(nome, lambda p, f=fai: f(VOCI[p]))
        self._azione("vai", self.vai)
        self._azione("bazzite", lambda p: self.esegui(self.azioni[p.split("\t")[0]], p.split("\t")[1]))
        self._azione("apri", self.apri)
        cerca = Gio.SimpleAction.new("cerca-aggiornamenti", None)  # da fuori: gdbus, e le prove nel PC virtuale
        cerca.connect("activate", lambda *_: (self.vai("aggiornamenti"), self.aggiornamenti.comincia()))
        self.add_action(cerca)

        self.avvisi = Adw.ToastOverlay()
        self.set_content(self.avvisi)
        self.divisa = Adw.NavigationSplitView(min_sidebar_width=220, max_sidebar_width=250, sidebar_width_fraction=0.22)
        self.avvisi.set_child(self.divisa)
        self.pagine = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE, transition_duration=140)
        self._fai_lato()
        self._fai_contenuto()
        stretta = Adw.Breakpoint.new(Adw.BreakpointCondition.parse("max-width: 760sp"))
        stretta.add_setter(self.divisa, "collapsed", True)
        self.add_breakpoint(stretta)

        self.notifica, self.da_chiedere = Notifica(dico("Portale NeferOS"), ID), ()
        self.connect("notify::is-active", lambda *_: self.is_active() and (self.guarda(), self._di_nuovo_davanti()))
        self.connect("close-request", self._la_chiudono)
        self.guarda()
        in_disparte(sistema.scheda_video, self._ecco_la_scheda)
        in_disparte(pc.tema, self._ecco_il_tema)
        bazzite.Sportello.chiedi = self.password

    def aspetta_le_risposte(self):
        """Quello che c'è sul PC si legge in un attimo: aspettandolo, la finestra si apre già a posto invece di cambiare sotto gli
        occhi. Se qualcosa tarda si apre lo stesso, e si completa dopo."""
        fine = time.monotonic() + 0.4
        while self.da_sapere and time.monotonic() < fine:
            if not GLib.MainContext.default().iteration(False):
                time.sleep(0.005)

    def _azione(self, nome, fai):
        azione = Gio.SimpleAction.new(nome, GLib.VariantType.new("s"))
        azione.connect("activate", lambda _a, p: fai(p.get_string()))
        self.add_action(azione)

    # --- Struttura ---

    def _fai_lato(self):
        self.elenco = Gtk.ListBox(css_classes=["navigation-sidebar", "lato"], vexpand=True)
        self.nomi = []
        for nome, titolo, simbolo in (("inizio", dico("Inizio"), "gc-casa-symbolic"), *((n, t, s) for n, t, s, _d, _g in voci.SEZIONI)):
            dentro = Gtk.Box(spacing=12, margin_start=4)
            dentro.append(Gtk.Image(icon_name=simbolo))
            dentro.append(Gtk.Label(label=titolo, xalign=0))
            if nome in ("computer", "aiuto"):
                self.elenco.append(Gtk.ListBoxRow(child=Gtk.Separator(valign=Gtk.Align.CENTER), selectable=False, activatable=False, css_classes=["stacco"]))
                self.nomi.append(None)
            self.elenco.append(dentro)
            self.nomi.append(nome)
        self.elenco.connect("row-selected", self._scelta)

        self.lavori = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, css_classes=["lavori"], visible=False)
        self.lavori_testo = etichetta("", "testo", lines=2, ellipsize=Pango.EllipsizeMode.END)
        self.lavori_barra = Gtk.ProgressBar(pulse_step=0.12)
        self.lavori.append(self.lavori_testo)
        self.lavori.append(self.lavori_barra)

        colonna = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        colonna.append(Gtk.ScrolledWindow(child=self.elenco, hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True))
        colonna.append(self.lavori)
        vista = Adw.ToolbarView(content=colonna)
        vista.add_top_bar(Adw.HeaderBar())
        self.divisa.set_sidebar(Adw.NavigationPage(child=vista, title="NeferOS"))

    def _fai_contenuto(self):
        self.cerca = Gtk.SearchEntry(placeholder_text=dico("Cosa vuoi fare?"), hexpand=True)
        self.cerca.connect("search-changed", self._cercato)
        self.cerca.connect("stop-search", lambda c: c.set_text(""))
        self.trovati_testo = etichetta("", "titolo-sezione")
        self.trovate, self.trovati = Gtk.Box(orientation=Gtk.Orientation.VERTICAL), Griglia(3)
        self.programmi_trovati = blocco(dico("Programmi"), self.trovati)
        altrove = Adw.PreferencesGroup()
        self.fra_i_giochi = riga("", dico("La guida del Gaming Center dice come gira, e con quali impostazioni."), coda=pulsante(dico("Cerca"), self._fra_i_giochi))
        altrove.add(self.fra_i_giochi)
        self.pagine.add_named(pagina(self.trovati_testo, self.trovate, self.programmi_trovati, altrove), "cerca")
        vista = Adw.ToolbarView(content=self.pagine)
        vista.add_top_bar(Adw.HeaderBar(title_widget=Adw.Clamp(child=self.cerca, maximum_size=420)))
        self.contenuto = Adw.NavigationPage(child=vista, title=dico("Inizio"))
        self.divisa.set_content(self.contenuto)
        self.elenco.select_row(self.elenco.get_row_at_index(0))

    def _apri_pagina(self, nome):
        """Ogni pagina si prepara la prima volta che serve: così la finestra si apre subito."""
        if not self.pagine.get_child_by_name(nome):
            self.pagine.add_named(self._pagina_inizio() if nome == "inizio" else pagina(*filter(None, self._parti(nome))), nome)
        self.pagine.set_visible_child_name(nome)

    def _parti(self, nome):
        _nome, titolo, _simbolo, testo, gruppi = next(s for s in voci.SEZIONI if s[0] == nome)
        yield testata(titolo, testo)
        if nome == "aspetto":
            yield from self._pezzi_aspetto()
        elif nome == "programmi":
            yield self._elenco_righe(voci.Gruppo("", (voci.BAZAAR,)))
            yield from map(self._griglia, gruppi)
            yield from map(self._elenco_righe, voci.SVILUPPO)
        elif nome == "film":
            yield from map(self._griglia, gruppi)
        elif nome == "computer":
            yield computer.QuestoPC(self)
        elif nome == "aggiornamenti":
            self.aggiornamenti = aggiorna.Aggiornamenti(self)
            yield from (self._nota_edizione(), self.aggiornamenti, *map(self._elenco_righe, gruppi))
        else:
            if nome == "sistema":
                yield self._la_versione()
            for posto, gruppo in enumerate(gruppi):
                yield self._elenco_righe(gruppo)
                if nome == "aiuto" and posto == 0:
                    yield self._da_windows()
            if nome == "sistema" and (nuove := bazzite.novita(self.azioni)):
                yield self._elenco_righe(voci.Gruppo(dico("Novità di Bazzite"), tuple(nuove), dico("Arrivate da poco, non le abbiamo ancora tradotte.")))

    def scheda(self, voce):
        scheda = Scheda(self, voce)
        self.schede.append(scheda)
        return scheda

    def _griglia(self, gruppo):
        griglia = Griglia(3)
        griglia.riempi([self.scheda(v) for v in gruppo.voci])
        return blocco(gruppo.titolo, griglia, testo=gruppo.testo)

    def _elenco_righe(self, gruppo):
        """Un gruppo di righe, o niente se su questo PC non ce n'è nessuna da mostrare."""
        righe = [r for r in map(self.riga, gruppo.voci) if r]
        if not righe:
            return None
        scatola = Adw.PreferencesGroup(title=GLib.markup_escape_text(gruppo.titolo), description=GLib.markup_escape_text(gruppo.testo) or None)
        for una in righe:
            scatola.add(una)
        return scatola

    def riga(self, voce):
        if isinstance(voce, voci.Nostra):
            return getattr(self, f"_riga_{voce.id.replace('-', '_')}", self._riga_da_aprire)(voce)
        azione = self.azioni.get(voce.id)
        if not azione:
            return None
        nuova = RigaBazzite(self, azione)
        self.righe.setdefault(voce.id, []).append(nuova)
        if voce.scheda:
            nuova.set_visible(self._serve_a_questa_scheda(voce))
        return nuova

    def _serve_a_questa_scheda(self, voce):
        """Finché non si sa che scheda video c'è, si mostra tutto."""
        marca = (self.scheda_video or {}).get("marca") if (self.scheda_video or {}).get("vera") else None
        return not marca or marca == voce.scheda

    # --- Inizio ---

    def _pagina_inizio(self):
        quadro = Gtk.Overlay(css_classes=["testata", "portale"], overflow=Gtk.Overflow.HIDDEN)
        self.quadro = Gtk.Picture(content_fit=Gtk.ContentFit.COVER, can_shrink=True)
        quadro.set_child(self.quadro)
        Adw.StyleManager.get_default().connect("notify::dark", lambda *_: self._scegli_quadro())
        self._scegli_quadro()
        velo = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, css_classes=["velo"])
        una_riga = {"wrap": False, "ellipsize": Pango.EllipsizeMode.END}
        self.saluto = etichetta(dico("Ciao, {0}", pc.come_ti_chiami()), "titolo", vexpand=True, valign=Gtk.Align.END, **una_riga)
        velo.append(self.saluto)
        self.pc_testo = etichetta(dico("Guardo com'è messo il PC"), "riga", **una_riga)
        velo.append(self.pc_testo)
        bottoni = Gtk.Box(spacing=10, margin_top=10)
        bottoni.append(Gtk.Button(label="Gaming Center", css_classes=["suggested-action"], action_name="win.apri", action_target=GLib.Variant("s", "gaming-center")))
        self.riavvia_ora = Gtk.Button(label=dico("Riavvia e aggiorna"), css_classes=["osd"], visible=False)
        self.riavvia_ora.connect("clicked", lambda _b: self.riavvia_e_aggiorna())
        bottoni.append(self.riavvia_ora)
        velo.append(bottoni)
        quadro.add_overlay(velo)

        giochi, programmi = Griglia(3), Griglia(3)
        giochi.riempi([self.scheda(VOCI[i]) for i in voci.INIZIO_GIOCHI])
        programmi.riempi([self.scheda(VOCI[i]) for i in voci.INIZIO_PROGRAMMI])
        da_solo = Adw.PreferencesGroup()
        da_solo.add(self.riga(self.nostre["da-solo"]))
        tutti = Gtk.Button(label=dico("Tutti i programmi"), halign=Gtk.Align.START, action_name="win.vai", action_target=GLib.Variant("s", "programmi"))
        windows = voci.Gruppo(dico("Hai anche Windows"), (self.nostre["riavvia-windows"],), dico("Lo scegli dal menu che vedi quando accendi il PC, oppure ci vai da qui.")
                              if (pc.accensione() or {}).get("chiede") else dico("All'accensione parte NeferOS. Da qui torni in Windows quando vuoi, e lo trovi anche nel menu dei programmi."))
        return pagina(quadro, self._nota_edizione(), blocco(dico("Come lo vuoi?"), self._scelta_del_tema(), testo=dico("Barra, dock, finestre e programmi cambiano insieme.")),
                      blocco(dico("Dove giochi?"), giochi, da_solo, testo=dico("Installa quello che usi: per avere i tuoi giochi basta entrare con il tuo account. Il resto è nel Gaming Center.")),
                      blocco(dico("E tutti i giorni?"), programmi, tutti), *filter(None, [self._elenco_righe(windows)]))

    def _scegli_quadro(self):
        ora = "notte" if Adw.StyleManager.get_default().get_dark() else "giorno"
        self.quadro.set_filename(str(CARTELLA / f"testata-{ora}.jpg"))
        self.quadro.get_parent().set_css_classes(["testata", "portale", ora])

    def _ecco_la_scheda(self, scheda, _errore):
        self.da_sapere.discard("scheda")
        self.scheda_video = scheda
        if scheda and scheda["vera"]:
            testo = dico("{0} pronta, driver {1}.", scheda["nome"], scheda["driver"])
        elif sistema.macchina_virtuale():
            testo = dico("Sei in una macchina virtuale: qui installi e provi, per giocare serve un PC vero.")
        else:
            testo = dico("La scheda video non risponde. Riavvia, e se non basta controlla di avere l'immagine giusta per la tua.")
        self.pc_testo.set_label(testo)
        for righe in self.righe.values():
            for una in righe:
                if una.azione.voce.scheda:
                    una.set_visible(self._serve_a_questa_scheda(una.azione.voce))

    # --- Aspetto ---

    def _tessera(self, titolo, immagine, scelta, gruppo, altezza=150):
        """Un'immagine da scegliere, con il nome sotto."""
        figura = Gtk.Picture.new_for_filename(str(immagine))
        figura.set_content_fit(Gtk.ContentFit.COVER)
        figura.add_css_class("anteprima")
        # Resta intera anche in una finestra larga: senza la cornice sparirebbero la barra e il dock
        cornice = Gtk.AspectFrame(child=figura, ratio=16 / 9, obey_child=False)
        cornice.set_size_request(-1, altezza)
        dentro = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        dentro.append(cornice)
        dentro.append(etichetta(titolo, "nome", xalign=0.5))
        tessera = Gtk.ToggleButton(child=dentro, css_classes=["flat", "scelta"], group=gruppo[0] if gruppo else None)
        tessera.figura = figura
        tessera.connect("toggled", lambda b: b.get_active() and not self.muto and scelta())
        gruppo.append(tessera)
        return tessera

    def _scelta_del_tema(self):
        """Sopra lo stile, sotto se di notte, di giorno o tutti e due. Le foto sono quelle dello stile scelto."""
        self.muto = True
        stili = Adw.ToggleGroup(halign=Gtk.Align.START, css_classes=["round"])
        for stile, nome in pc.STILI.items():
            stili.add(Adw.Toggle(name=stile, label=nome))
        fila, gruppo = Gtk.Box(spacing=14, homogeneous=True), []
        nomi = {"notte": dico("Notte"), "giorno": dico("Giorno"), "auto": dico("Giorno e notte da soli")}
        for modo in pc.temi():
            fila.append(self._tessera(nomi[modo], pc.anteprima("neferos", modo), lambda m=modo: self._metti_tema(self.stile_ora[0] or "neferos", m), gruppo,
                                      altezza=150 if len(pc.temi()) > 2 else 234))
        stili.connect("notify::active-name", lambda g, _p: self.muto or self._metti_tema(g.get_active_name(), self.stile_ora[1] or "notte"))
        self.temi.append((stili, dict(zip(pc.temi(), gruppo))))  # la stessa scelta sta in Inizio e in Aspetto
        scatola = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        scatola.append(stili)
        scatola.append(fila)
        scatola.connect("map", lambda *_: in_disparte(pc.tema, self._ecco_il_tema))
        return scatola

    def _ecco_il_tema(self, tema, _errore):
        self.da_sapere.discard("tema")
        self.muto = True
        self.stile_ora = stile, quale = tema or ("", "")
        for stili, scelte in self.temi:
            if stile:
                stili.set_active_name(stile)
            else:
                stili.set_active(Gtk.INVALID_LIST_POSITION)
            for modo, tessera in scelte.items():
                tessera.figura.set_filename(str(pc.anteprima(stile or "neferos", modo)))
                tessera.set_active(bool(stile) and modo == quale)
        self._disegna_le_barre()
        self.muto = False

    def _metti_tema(self, stile, modo):
        # Il desktop che cambia vestito ci mette un paio di secondi: la finestra intanto resta viva, e la scelta si vede subito
        self._ecco_il_tema((stile, modo), None)
        self.cambi_di_tema += 1

        def fatto(_esito, errore):
            self.cambi_di_tema -= 1
            if errore:
                self.dimmi_errore(dico("L'aspetto non è cambiato"), *errore)
            self.tema_da_fuori()

        in_disparte(lambda: pc.metti_tema(stile, modo), fatto)

    def tema_da_fuori(self, *_):
        """Lo stile si cambia anche dalle impostazioni e dal terminale: con il Portale aperto, la scelta che si vede è sempre quella vera. Mentre
        lo cambia lui si aspetta la fine, se no tornerebbe indietro per un attimo."""
        if not self.cambi_di_tema:
            in_disparte(pc.tema, self._ecco_il_tema)

    def _scelta_della_barra(self, altezza=234):
        """Barra in alto e dock, o una sola in basso come su Windows. GNOME ha la sua, e non si sceglie."""
        self.muto = True
        fila, gruppo = Gtk.Box(spacing=14, homogeneous=True), []
        for quale, nome in barra.NOMI.items():
            fila.append(self._tessera(nome, self._disegno_della_barra(quale), lambda q=quale: self._metti_barra(q), gruppo, altezza))
        fila.tessere = dict(zip(barra.NOMI, gruppo))
        self.barre.append(fila.tessere)
        fila.connect("map", lambda *_: in_disparte(barra.quale, self._ecco_la_barra))
        return fila

    def _disegno_della_barra(self, quale):
        return str(barra.disegno(quale, self.stile_ora[0] or "neferos", Adw.StyleManager.get_default().get_dark()))

    def _disegna_le_barre(self):
        for quale, tessera in (coppia for tessere in self.barre for coppia in tessere.items()):
            tessera.figura.set_filename(self._disegno_della_barra(quale))

    def _ecco_la_barra(self, quale, _errore):
        self.muto = True
        for tessere in self.barre:
            for nome, tessera in tessere.items():
                tessera.set_active(nome == quale)
        self.muto = False

    def _metti_barra(self, quale):
        def fatto(_e, errore):
            if errore:
                self.dimmi_errore(dico("La barra non è cambiata"), *errore)
            in_disparte(barra.quale, self._ecco_la_barra)
            if hasattr(self, "sul_desktop"):  # con la barra come su Windows sul desktop compaiono due icone
                in_disparte(scrivania.scelte, self._ecco_le_icone)

        self._ecco_la_barra(quale, None)
        in_disparte(lambda: barra.metti(quale), fatto)

    def chiedi_la_barra(self):
        """Al primo accesso, per chi arriva da Windows: tenere la barra che conosce o provare quella di NeferOS. Si cambia subito, e si vede dietro."""
        dentro = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20, margin_top=30, margin_bottom=28, margin_start=28, margin_end=28)
        testa = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        testa.append(etichetta(dico("Come vuoi la barra?"), "titolo-sezione", xalign=0.5, justify=Gtk.Justification.CENTER))
        testa.append(etichetta(dico("Se arrivi da Windows puoi tenere quella che conosci. Prova tutte e due: poi si cambia quando vuoi, in Aspetto."), "dim-label", xalign=0.5, justify=Gtk.Justification.CENTER))
        dentro.append(testa)
        scelta = self._scelta_della_barra(190)
        dentro.append(scelta)
        fatto = Gtk.Button(label=dico("Va bene così"), halign=Gtk.Align.CENTER, css_classes=["suggested-action", "pill"])
        dentro.append(fatto)
        domanda = Adw.Dialog(title=dico("Come vuoi la barra?"), child=dentro, content_width=760, focus_widget=fatto)
        fatto.connect("clicked", lambda _b: domanda.close())
        domanda.connect("closed", lambda _d: self.barre.remove(scelta.tessere))
        domanda.present(self)

    def _pezzi_aspetto(self):
        self.muto = True
        self.sfondi, gruppo, fila = {}, [], Gtk.Box(spacing=14, homogeneous=True)
        for nome, anteprima, cartella in pc.sfondi():
            self.sfondi[cartella] = self._tessera(nome, anteprima, lambda c=cartella: self._metti_sfondo(c), gruppo)
            fila.append(self.sfondi[cartella])
        fila.connect("map", lambda *_: in_disparte(pc.sfondo, self._ecco_lo_sfondo))
        altro = Adw.PreferencesGroup()
        altro.add(riga(dico("Colori, icone, caratteri e tutto il resto"), dico("Si cambiano dalle impostazioni del desktop."), coda=pulsante(dico("Apri"), pc.altre_impostazioni)))
        la_barra = None if pc.GNOME else blocco(dico("Barra"), self._scelta_della_barra(), testo=dico("Con quella come su Windows i pulsanti delle finestre vanno a destra, e diventano trattino, quadrato e X. Lo stile WhiteSur si tiene i tre cerchi. Sul desktop ci sono Questo PC e il Cestino, e le app fissate restano le stesse."))
        return [*filter(None, [
            blocco(dico("Stile"), self._scelta_del_tema(), testo=dico("NeferOS è blu notte e oro. WhiteSur, di Vince Liuice, ha finestre, pulsanti e icone nello stile di macOS.")), la_barra,
            blocco(dico("Sfondo"), fila, testo=dico("Dune ed Eclisse cambiano con la notte e il giorno.")),
            blocco(dico("Icone sul desktop"), self._icone_sul_desktop(), testo=dico("Come su Windows, scegli tu quali tenere. Un clic le mette, un altro le toglie.")), altro])]

    def _icone_sul_desktop(self):
        """Come nelle impostazioni di Windows: quelle accese stanno sul desktop."""
        self.sul_desktop = {}
        griglia = Griglia(6)
        for icona in scrivania.tutte():
            dentro = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            dentro.append(Gtk.Image(icon_name=icona.disegno, pixel_size=48))
            dentro.append(etichetta(icona.nome, "nome", xalign=0.5, justify=Gtk.Justification.CENTER))
            tessera = Gtk.ToggleButton(child=dentro, css_classes=["flat", "scelta", "icona"])
            tessera.connect("toggled", lambda b, i=icona.id: self.muto or self._metti_icona(i, b.get_active()))
            self.sul_desktop[icona.id] = tessera
        griglia.riempi(self.sul_desktop.values())
        # Si tolgono anche dal desktop: tornando su questa finestra si riguarda quali sono rimaste
        riguarda = lambda *_: griglia.get_mapped() and in_disparte(scrivania.scelte, self._ecco_le_icone)
        griglia.connect_after("map", riguarda)
        self.connect("notify::is-active", riguarda)
        return griglia

    def _metti_icona(self, quale, accesa):
        in_disparte(lambda: scrivania.metti(quale, accesa), lambda _e, errore: (errore and self.dimmi_errore(dico("Il desktop non è cambiato"), *errore), in_disparte(scrivania.scelte, self._ecco_le_icone)))

    def _ecco_le_icone(self, scelte, errore):
        if errore:
            return
        self.muto = True
        for quale, tessera in self.sul_desktop.items():
            tessera.set_active(quale in scelte)
        self.muto = False

    def _metti_sfondo(self, cartella):
        in_disparte(lambda: pc.metti_sfondo(cartella), lambda _e, errore: errore and self.dimmi_errore(dico("Lo sfondo non è cambiato"), *errore))

    def _ecco_lo_sfondo(self, cartella, _errore):
        self.muto = True
        for quale, tessera in self.sfondi.items():
            tessera.set_active(quale == cartella)
        self.muto = False

    # --- Righe nostre ---

    def _riga_barra(self, voce):
        return None if pc.GNOME else self._riga_da_aprire(voce)

    def _riga_da_aprire(self, voce):
        nuova = riga(voce.nome, voce.testo, coda=pulsante(voce.pulsante, lambda: self.apri(voce.id)))
        return nuova

    def _a_leva(self, voce, com_e, cambia, testo=None):
        """Un interruttore nostro: com_e() si legge in disparte ogni volta che si mostra."""
        nuova = Adw.SwitchRow(title=voce.nome, subtitle=testo or voce.testo, use_markup=False)
        stato = {"muto": True}

        def ecco(acceso, errore):
            nuova.set_visible(acceso is not None or bool(errore))  # None: su questo PC non ha senso
            stato["muto"] = True
            nuova.set_active(bool(acceso))
            stato["muto"] = False

        nuova.rileggi = lambda: in_disparte(com_e, ecco)
        nuova.connect("map", lambda *_: nuova.rileggi())
        nuova.connect("notify::active", lambda v, _p: stato["muto"] or cambia(v.get_active(), nuova))
        return nuova

    def _riga_da_solo(self, voce):
        return self._a_leva(voce, prepara.DA_SOLO.exists, lambda acceso, _r: self.da_solo(acceso))

    def _riga_steam_avvio(self, voce):
        return self._a_leva(voce, pc.steam_all_avvio, lambda acceso, _r: pc.steam_all_avvio(acceso)) if pc.STEAM.exists() else None

    def _riga_batteria(self, voce):
        return self._a_leva(voce, pc.percentuale, lambda accesa, r: in_disparte(lambda: pc.percentuale(accesa), lambda *_: r.rileggi())) if pc.ha_una_batteria() else None

    def _riga_virtuali(self, voce):
        return self._a_leva(voce, pc.macchine_virtuali, lambda acceso, r: self.lavora(
            "virtuali", dico("Accendo le macchine virtuali") if acceso else dico("Spengo le macchine virtuali"), lambda c: pc.accendi_macchine(c, acceso),
            dico("Fatto. Il gestore è nel menu.") if acceso else dico("Spente. Quelle che hai creato restano sul disco."), dico("Non è cambiato niente"),
            poi=lambda c: c.stato not in ("coda", "lavoro") and r.rileggi()))

    def _riga_vcache(self, voce):
        core, _acceso = sistema.core_vcache()
        if not core:
            return None
        return self._a_leva(voce, lambda: sistema.core_vcache()[1], lambda acceso, r: self.lavora(
            "vcache", dico("Cambio i core dei giochi"), lambda c: sistema.accendi_vcache(c, acceso), dico("Fatto"), dico("Non è cambiato niente"),
            poi=lambda c: c.stato not in ("coda", "lavoro") and r.rileggi()), dico("Su questo processore sono i core {0}. Vale per i giochi che apri da adesso.", core))

    def _a_scelta(self, voce, scelte, cambia):
        """Una riga nostra dove si sceglie fra più cose: quella di adesso è scritta a destra. La mette mostra(valore)."""
        valori, stato = [valore for valore, _s in scelte], {"muto": True}
        nuova = Adw.ComboRow(title=voce.nome, subtitle=voce.testo, use_markup=False, model=Gtk.StringList.new([scritta for _v, scritta in scelte]))

        def mostra(valore):
            stato["muto"] = True
            nuova.set_selected(valori.index(valore) if valore in valori else Gtk.INVALID_LIST_POSITION)
            stato["muto"] = False

        nuova.mostra, nuova.valori = mostra, valori
        nuova.connect("notify::selected", lambda v, _p: stato["muto"] or v.get_selected() == Gtk.INVALID_LIST_POSITION or cambia(valori[v.get_selected()]))
        return nuova

    def _riga_energia(self, voce):
        def ecco(profilo, _errore):
            nuova.set_sensitive(profilo in gc.PROFILI)
            nuova.mostra(profilo)

        nuova = self._a_scelta(voce, list(zip(gc.PROFILI, (dico("Risparmio"), dico("Bilanciato"), dico("Prestazioni")))), lambda profilo: in_disparte(
            lambda: gc.imposta_energia(profilo), lambda _e, errore: in_disparte(gc.profilo_energia, ecco) if errore else None))
        nuova.connect("map", lambda *_: in_disparte(gc.profilo_energia, ecco))
        return nuova

    def _riga_riposo(self, voce):
        def ecco(secondi, _errore):
            if secondi and secondi not in nuova.valori:  # uno scelto dalle Impostazioni
                nuova.valori.append(secondi)
                nuova.get_model().append(dico("Dorme dopo {0} min", round(secondi / 60)))
            nuova.mostra(secondi)

        nuova = self._a_scelta(voce, [(0, dico("Il PC resta acceso")), *((minuti * 60, dico("Dorme dopo {0} min", minuti)) for minuti in (15, 30)), (3600, dico("Dorme dopo un'ora"))],
                               lambda secondi: in_disparte(lambda: pc.metti_riposo(secondi), lambda _e, errore: in_disparte(pc.riposo, ecco) if errore else None))
        nuova.connect("map", lambda *_: in_disparte(pc.riposo, ecco))
        return nuova

    # --- Quando si accende il PC ---

    def _riga_accensione(self, voce):
        """Il menu di accensione e i suoi due particolari stanno su tre righe: le ultime si vedono solo quando servono."""
        if not pc.accensione():
            return None
        scelte = {"accensione": [(True, dico("Chiede cosa avviare")), (False, dico("Parte subito NeferOS"))],
                  "accensione-chi": [("neferos", "NeferOS"), ("windows", "Windows"), ("ultimo", dico("L'ultimo che hai usato"))],
                  "accensione-secondi": [(5, dico("{0} secondi", 5)), (10, dico("{0} secondi", 10)), (30, dico("{0} secondi", 30)), (-1, dico("Finché scegli"))]}
        cosa = {"accensione": "chiede", "accensione-chi": "chi", "accensione-secondi": "secondi"}[voce.id]
        nuova = self._a_scelta(voce, scelte[voce.id], lambda valore: self._cambia_accensione(cosa, valore))
        nuova.cosa = cosa
        self.accensioni.append(nuova)
        nuova.connect("map", lambda *_: self._guarda_accensione())
        self._guarda_accensione()
        return nuova

    _riga_accensione_chi = _riga_accensione_secondi = _riga_accensione

    def _guarda_accensione(self):
        com_e = pc.accensione()
        occupato = self.occupato("accensione")
        for nuova in self.accensioni if com_e else ():
            nuova.set_sensitive(not occupato)
            if not occupato:
                nuova.mostra(com_e[nuova.cosa])
            nuova.set_visible(nuova.cosa == "chiede" or com_e["chiede"] and (nuova.cosa == "secondi" or bool(com_e["windows"]) and com_e["secondi"] > 0))
            if nuova.cosa == "chiede" and com_e["windows"] and com_e["bitlocker"]:
                nuova.set_subtitle(dico("Windows ha BitLocker: partendo da questo menu chiede ogni volta la chiave di ripristino. Meglio «Riavvia in Windows»."))

    def _cambia_accensione(self, cosa, valore):
        com_e = {**pc.accensione(), cosa: valore}
        self.lavora("accensione", dico("Cambio il menu di accensione"), lambda c: pc.metti_accensione(c, com_e), dico("Fatto. Lo vedi la prossima volta che accendi il PC."), dico("Il menu di accensione è rimasto com'era"),
                    poi=lambda _c: self._guarda_accensione())

    def _riga_cerca_windows(self, voce):
        com_e = pc.accensione()
        if not com_e:
            return None

        def cerca(compito):
            pc.metti_accensione(compito, {**pc.accensione(), "chiede": True})
            if not pc.accensione()["windows"]:
                raise sistema.Problema(dico("Sui dischi collegati non c'è un Windows che la scheda madre sappia avviare. Se il suo disco è staccato, collegalo e riprova."))

        return riga(voce.nome, voce.testo, coda=pulsante(voce.pulsante, lambda: self.lavora(
            "accensione", dico("Cerco Windows"), cerca, dico("Windows è nel menu. Lo vedi la prossima volta che accendi il PC."), dico("Windows non si trova"), poi=lambda _c: self._guarda_accensione())))

    def _riga_indietro(self, voce):
        return riga(voce.nome, voce.testo, coda=pulsante(voce.pulsante, self._torna_indietro))

    _riga_prima = _riga_indietro

    def _riga_riavvia_windows(self, voce):
        return riga(voce.nome, voce.testo, coda=pulsante(voce.pulsante, lambda: self.get_application().riavvia_in_windows())) if pc.c_e_windows() else None

    def _riga_ora_windows(self, voce):
        return self._a_leva(voce, pc.ora_di_windows, lambda acceso, r: self.lavora(
            "ora-windows", dico("Cambio l'orologio del PC"), lambda c: pc.metti_ora_di_windows(c, acceso), dico("Fatto. In Windows l'ora è giusta dal prossimo avvio.") if acceso else dico("Fatto"), dico("Non è cambiato niente"),
            poi=lambda c: c.stato not in ("coda", "lavoro") and r.rileggi())) if pc.c_e_windows() else None

    def _riga_rapporto(self, voce):
        """Il rapporto da copiare. Per una segnalazione si apre anche il suo modulo, dove incollarlo."""
        return riga(voce.nome, voce.testo, coda=pulsante(voce.pulsante, lambda: (self.avvisa(dico("Guardo il PC")), in_disparte(pc.rapporto, lambda testo, _e: self._ecco_il_rapporto(voce, testo)))))

    _riga_segnala = _riga_feedback = _riga_rapporto

    def _riga_idea(self, voce):
        return riga(voce.nome, voce.testo, coda=pulsante(voce.pulsante, lambda: self.apri_sito(MODULI[voce.id])))

    def _ecco_il_rapporto(self, voce, testo):
        modulo = MODULI.get(voce.id)
        if not testo and modulo:
            self.apri_sito(modulo)  # chi ha un problema lo deve poter scrivere anche senza rapporto
            return
        if not testo:
            self.dimmi_errore(dico("Il rapporto non è riuscito"), dico("Riprova fra qualche secondo."))
            return

        def copiato(_bottone):
            self.get_clipboard().set(testo)
            finestra.close()
            self.avvisa(dico("Rapporto copiato. Incollalo nell'ultima casella del modulo.") if modulo else dico("Copiato. Ora incollalo dove ti serve."))
            if modulo:
                self.apri_sito(modulo)

        copia = Gtk.Button(label=dico("Copia e apri GitHub") if modulo else dico("Copia"), css_classes=["suggested-action"])
        copia.connect("clicked", copiato)
        testa = Adw.HeaderBar()
        testa.pack_end(copia)
        dentro = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        if modulo:
            dentro.append(etichetta(dico("Il rapporto qui sotto descrive il PC, senza password né nomi di file. Copialo con il pulsante in alto, poi incollalo nell'ultima casella del modulo."),
                                    "dim-label", margin_start=22, margin_end=22, margin_top=4, margin_bottom=14))
        dentro.append(Gtk.ScrolledWindow(child=Gtk.Label(label=testo, xalign=0, yalign=0, selectable=True, css_classes=["rapporto"]), vexpand=True))
        vista = Adw.ToolbarView(content=dentro)
        vista.add_top_bar(testa)
        finestra = Adw.Dialog(title=voce.nome if modulo else dico("Com'è messo questo PC"), child=vista, content_width=760, content_height=600, focus_widget=copia)
        finestra.present(self)

    def _da_windows(self):
        scatola = Adw.PreferencesGroup(title=dico("Se vieni da Windows"), description=dico("Quasi tutte le scorciatoie sono le stesse."))
        for titolo, testo, dove in DA_WINDOWS:
            scatola.add(self._riga_windows(titolo, testo, dove))
        return scatola

    def _riga_windows(self, titolo, testo, dove):
        return riga(titolo, testo, coda=pulsante(dico("Apri"), lambda: self.apri(dove)) if dove else None)

    def apri(self, cosa):
        gettone = self.gettone()
        try:
            if cosa == "guida":
                self.apri_sito(GUIDA)
            elif cosa == "exe":
                sistema.subprocess.Popen(["neferos-gaming-center", "--sezione", "negozi"], start_new_session=True)
            elif cosa == "schede":
                sistema.subprocess.Popen(["neferos-gaming-center", "--cerca", "LACT"], start_new_session=True)
            elif cosa in voci.PAGINE:
                self.vai(voci.PAGINE[cosa])
            else:
                pc.apri(cosa, gettone)
        except (OSError, sistema.Problema) as errore:
            self.dimmi_errore(dico("Non si apre"), *sistema.in_parole_semplici(errore))

    # --- Versione ---

    def _la_versione(self):
        scatola = Adw.PreferencesGroup()
        self.riga_versione = riga(pc.nome_edizione(), dico("Guardo la versione"), coda=pulsante(dico("Aggiornamenti"), lambda: self.vai("aggiornamenti")))
        scatola.add(self.riga_versione)
        scatola.connect("map", lambda *_: self.guarda_la_versione())
        return scatola

    def _riga_canale(self, voce):
        nuova = Adw.ComboRow(title=voce.nome, subtitle=voce.testo, use_markup=False, model=Gtk.StringList.new(list(pc.CANALI.values())), visible=False)
        nuova.connect("notify::selected", self._cambia_canale)
        self.canali.append(nuova)
        self._mostra_il_canale(nuova)
        return nuova

    def _mostra_il_canale(self, combo):
        if not self.versione:
            return
        chiavi, canale = list(pc.CANALI), self.versione["canale"]
        self.muto = True
        combo.set_visible("neferos" in self.versione["immagine"])
        combo.set_selected(chiavi.index(canale) if canale in chiavi else Gtk.INVALID_LIST_POSITION)
        self.muto = False

    def _riga_da_soli(self, voce):
        return self._a_leva(voce, aggiorna.da_soli, lambda acceso, r: self.lavora(
            "da-soli", dico("Cambio gli aggiornamenti"), lambda c: aggiorna.metti_da_soli(c, acceso), dico("Si aggiorna da solo.") if acceso else dico("Non si aggiorna più da solo. Ogni tanto cerca tu, da qui."), dico("Gli aggiornamenti sono rimasti com'erano"),
            poi=lambda c: c.stato not in ("coda", "lavoro") and r.rileggi()))

    def _riga_novita(self, voce):
        return riga(voce.nome, voce.testo, coda=pulsante(voce.pulsante, lambda: self.apri_sito(NOVITA)))

    def guarda_la_versione(self, poi=None):
        in_disparte(pc.versione, lambda versione, errore: (self._ecco_la_versione(versione, errore), poi and poi()))

    def _ecco_la_versione(self, versione, _errore):
        self.versione = versione
        self.riavvia_ora.set_visible(bool(versione and versione["pronta"]))
        if versione and self.edizione is None:
            self.edizione = ""
            in_disparte(pc.edizione_giusta, self._ecco_l_edizione)
        for nota in self.note_edizione:
            self._mostra_l_edizione(nota)
        if self.riga_versione:
            self.riga_versione.set_subtitle(dico("Versione del {0}. Canale: {1}.", versione["data"], pc.CANALI.get(versione["canale"], versione["canale"]).lower()) if versione else dico("Qui la versione non si può leggere."))
        if self.aggiornamenti:
            self.aggiornamenti.versione_letta()
        for combo in self.canali:
            self._mostra_il_canale(combo)

    def riavvia_e_aggiorna(self):
        self.chiedi_riavvio(dico("C'è una versione nuova"), dico("È già scaricata. Dopo il riavvio la trovi al posto di questa."))

    # --- L'edizione per un'altra scheda video ---

    def _nota_edizione(self):
        """Compare solo se la scheda del PC vuole un'altra edizione: capita installando con la ISO sbagliata, o cambiando scheda."""
        nota = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, css_classes=["nota", "edizione"], visible=False)
        nota.titolo, nota.testo = etichetta("", "titolo-gruppo"), etichetta("")
        nota.append(nota.titolo)
        nota.append(nota.testo)
        nota.passa, nota.lascia = pulsante("", self._cambia_edizione, True), pulsante(dico("Lascia così"), self._lascia_l_edizione)
        bottoni = Gtk.Box(spacing=10, margin_top=10)
        bottoni.append(nota.passa)
        bottoni.append(nota.lascia)
        nota.append(bottoni)
        self.note_edizione.append(nota)
        self._mostra_l_edizione(nota)
        return nota

    def _ecco_l_edizione(self, giusta, _errore):
        self.edizione = giusta or ""
        for nota in self.note_edizione:
            self._mostra_l_edizione(nota)

    def _la_segue(self):
        """La ISO sbagliata non è un problema: chi installa sceglie già l'edizione giusta, e la prima volta che si aggiorna arriva quella."""
        return bool(self.versione) and self.versione["immagine"].endswith(f"/{self.edizione}")

    def _mostra_l_edizione(self, nota):
        gia_in_arrivo = self.versione and self.versione["in_arrivo"].endswith(f"/{self.edizione}")
        nota.set_visible(bool(self.edizione and self.versione and "neferos" in self.versione["immagine"] and not gia_in_arrivo))
        if not nota.get_visible():
            return
        adesso, la_segue = pc.edizione_accesa(), self._la_segue()
        nota.passa.set_label(dico("Aggiorna adesso") if la_segue else dico("Passa a quella giusta"))
        nota.lascia.set_visible(not la_segue)
        if la_segue:
            nota.titolo.set_label(dico("Con il primo aggiornamento arriva l'edizione per la tua scheda video"))
            nota.testo.set_label(dico("NeferOS è stata installata con la ISO di un'altra scheda, e si sistema da sola. Programmi, giochi e file restano dove sono."))
        elif "nvidia" not in self.edizione:
            nota.titolo.set_label(dico("Questa è l'edizione per NVIDIA, e qui non vedo una scheda NVIDIA"))
            nota.testo.set_label(dico("Funziona lo stesso, ma ci mette di più ad accendersi e scarica anche i driver che non ti servono. In quella giusta programmi, giochi e file restano dove sono."))
        elif not adesso:
            nota.titolo.set_label(dico("Questo PC ha una scheda NVIDIA, e qui manca il suo driver"))
            nota.testo.set_label(dico("Senza, i giochi vanno molto più piano. C'è un'edizione che lo ha già dentro: programmi, giochi e file restano dove sono."))
        else:
            nota.titolo.set_label(dico("La tua scheda NVIDIA vuole l'altro driver"))
            nota.testo.set_label(dico("C'è un'edizione fatta per lei: programmi, giochi e file restano dove sono."))

    def _cambia_edizione(self):
        if self._la_segue():
            self.vai("aggiornamenti")
            self.aggiornamenti.comincia()
            return
        giusta = f"{self.versione['immagine'].rpartition('/')[0]}/{self.edizione}:{self.versione['canale']}"
        self.domanda(dico("Passare all'edizione giusta?"), dico("Si scarica adesso, e può essere qualche GB: intanto puoi continuare a usare il PC. Parte al prossimo riavvio, e da qui puoi tornare indietro."),
                     dico("Passa"), lambda: self.lavora("canale", dico("Passo all'edizione giusta"), lambda c: aggiorna.passa_a(c, giusta), dico("Pronto. Parte al prossimo riavvio."), dico("L'edizione non è cambiata"),
                                                   poi=self._edizione_cambiata))

    def _edizione_cambiata(self, compito):
        if compito.stato == "fatto":
            self._ecco_l_edizione("", None)
        self._finito_di_cambiare(compito, dico("È tutto pronto"), dico("L'edizione giusta parte al prossimo riavvio."))

    def _lascia_l_edizione(self):
        in_disparte(lambda g=self.edizione: pc.lascia_questa(g), lambda *_: None)
        self._ecco_l_edizione("", None)

    # --- Canale e ritorno ---

    def _cambia_canale(self, combo, _p):
        if self.muto or combo.get_selected() == Gtk.INVALID_LIST_POSITION or not self.versione:
            return
        scelto = list(pc.CANALI)[combo.get_selected()]
        nome, immagine = pc.CANALI[scelto].lower(), self.versione["immagine"]
        if scelto == self.versione["canale"]:
            return
        self.domanda(dico("Passare al canale stabile?" if scelto == "latest" else "Passare al canale di prova?"),
                     dico("Scarica l'altra versione, e ci vuole qualche minuto. Parte al prossimo riavvio. Programmi, giochi e file restano dove sono, e da qui puoi tornare indietro."),
                     dico("Passa"), lambda: self.lavora("canale", dico("Passo al canale {0}", nome), lambda c: aggiorna.passa_a(c, f"{immagine}:{scelto}"), dico("Pronto. Parte al prossimo riavvio."), dico("Il canale non è cambiato"),
                                                  poi=lambda c: self._finito_di_cambiare(c, dico("Il canale è cambiato"), dico("La versione nuova parte al prossimo riavvio."))),
                     self.guarda_la_versione)

    def _torna_indietro(self):
        prima = (self.versione or {}).get("prima")
        self.domanda(dico("Tornare alla versione di prima?"), (dico("È quella del {0}.", prima) + " " if prima else "") + dico("Programmi, giochi e file restano dove sono. Se cambi idea, lo stesso pulsante ti riporta qui."),
                     dico("Torna indietro"), lambda: self.lavora("indietro", dico("Torno alla versione di prima"), pc.torna_indietro, dico("Pronto. Parte al prossimo riavvio."), dico("La versione non è cambiata"),
                                                           poi=lambda c: self._finito_di_cambiare(c, dico("È tutto pronto"), dico("La versione di prima parte al prossimo riavvio."))))

    def _finito_di_cambiare(self, compito, titolo, testo):
        if compito.stato in ("coda", "lavoro"):
            return
        self.guarda_la_versione()
        if compito.stato == "fatto":
            self.chiedi_riavvio(titolo, testo)

    # --- Che cosa dire alla fine, e dove ---

    def chiedi_riavvio(self, titolo, testo):
        """Qui, se la persona ha la finestra davanti. Se è altrove una notifica con gli stessi pulsanti, e la domanda la ritrova tornando qui."""
        if self.is_active():
            self.domanda(titolo, testo, dico("Riavvia adesso"), self._riavvia, no=dico("Più tardi"))
            return
        self.da_chiedere = (titolo, testo)
        try:
            # Nello stesso ordine della domanda
            self.notifica.manda(titolo, testo, {"default": (dico("Apri il Portale"), self._vieni_davanti), "poi": (dico("Più tardi"), self._un_altra_volta),
                                                "riavvia": (dico("Riavvia adesso"), self._riavvia)}, self._un_altra_volta, urgente=pc.GNOME and not pc.si_gioca())
        except GLib.Error:
            self.present()  # dove le notifiche non ci sono lo chiede la finestra

    def _riavvia(self):
        in_disparte(pc.riavvia, lambda *_: self._un_altra_volta())

    def _un_altra_volta(self):
        self.da_chiedere = ()
        self.chiudi_se_nascosta()

    def _vieni_davanti(self):
        self.vai("aggiornamenti")
        if self.notifica.gettone:
            self.set_startup_id(self.notifica.gettone)
        self.present()

    def _di_nuovo_davanti(self):
        self.notifica.ritira()
        chiedi, self.da_chiedere = self.da_chiedere, ()
        if chiedi:
            self.chiedi_riavvio(*chiedi)

    def _la_chiudono(self, finestra):
        """Anche quando c'è ancora qualcosa da far sapere si nasconde e basta: un aggiornamento chiesto qui, o una notifica senza risposta."""
        if super()._la_chiudono(finestra):
            return True
        if not self.notifica.numero and not (self.aggiornamenti and self.aggiornamenti.da_dire):
            return False
        self.set_visible(False)
        return True

    def chiudi_se_nascosta(self):
        if not self.get_visible():
            self.close()

    def domanda(self, titolo, testo, scritta, fai, altrimenti=None, no=dico("Annulla")):
        finestra = Adw.AlertDialog(heading=titolo, body=testo, prefer_wide_layout=True)  # i due pulsanti uno accanto all'altro
        finestra.add_response("no", no)
        finestra.add_response("si", scritta)
        finestra.set_response_appearance("si", Adw.ResponseAppearance.SUGGESTED)
        finestra.connect("response", lambda _f, r: fai() if r == "si" else altrimenti and altrimenti())
        finestra.present(self)

    def password(self, sbagliata):
        """Chiede la password e aspetta la risposta. La chiama chi sta facendo il lavoro, da un altro thread."""
        pronta, risposta = threading.Event(), []

        def chiedi():
            campo = Adw.PasswordEntryRow(title=dico("Password di {0}", GLib.get_user_name()), activates_default=True)
            gruppo = Adw.PreferencesGroup()
            gruppo.add(campo)
            finestra = Adw.AlertDialog(heading=dico("Serve la tua password"), body=dico("Quella di prima non andava. Riprova.") if sbagliata else dico("È quella con cui accedi: questa modifica riguarda tutto il PC."), extra_child=gruppo)
            finestra.add_response("no", dico("Annulla"))
            finestra.add_response("si", dico("Continua"))
            finestra.set_response_appearance("si", Adw.ResponseAppearance.SUGGESTED)
            finestra.set_default_response("si")
            finestra.connect("response", lambda _f, r: (risposta.append(campo.get_text() if r == "si" else None), pronta.set()))
            self.present()
            finestra.present(self)
            campo.grab_focus()

        GLib.idle_add(lambda: chiedi() and False)
        pronta.wait()
        return risposta[0]

    # --- Voci di Bazzite ---

    def occupato(self, chiave):
        compito = self.compiti.get(chiave)
        return compito is not None and compito.stato in ("coda", "lavoro")

    def chiedi_stato(self, azione, davvero=False):
        """Com'è messa una voce. Si chiede una volta, quando si vede; davvero=True la richiede dopo che è cambiata."""
        if azione.id in self.chiesti and not davvero or not azione.si_legge:
            return
        self.chiesti.add(azione.id)

        def ecco(valore, dopo):
            self.stati[azione.id] = dopo or valore
            (self.dal_riavvio.add if dopo else self.dal_riavvio.discard)(azione.id)
            for una in self.righe.get(azione.id, ()):
                una.aggiorna()

        self.fila.submit(lambda: GLib.idle_add(ecco, bazzite.stato(azione), bazzite.dal_riavvio(azione)))

    def esegui(self, azione, scelta="", sicuro=False):
        """Fa quello che dice una voce di Bazzite, dopo aver chiesto se serve."""
        voce = azione.voce
        if voce.id == "check-anticheat":
            sistema.subprocess.Popen(["neferos-gaming-center", "--sezione", "ottimizza"], start_new_session=True)
            return
        if voce.chiedi and not sicuro and scelta not in bazzite.TOLTO:
            self.domanda(f"{voce.nome}?" if scelta else voce.nome, voce.chiedi, azione.opzioni[scelta][0] if scelta else voce.pulsante, lambda: self.esegui(azione, scelta, True), lambda: self._rimetti(azione))
            return
        comando = bazzite.comando(azione, scelta)
        if comando.startswith("xdg-open "):
            self.apri_sito(comando.removeprefix("xdg-open "))
            return
        if comando.startswith("setsid ") or scelta == "portal":
            sistema.subprocess.Popen(["bash", "-lc", comando], start_new_session=True)
            return
        if voce.terminale:
            self._nel_terminale(azione, comando)
            return
        togli = scelta in bazzite.TOLTO
        titolo = dico("Tolgo {0}", voce.nome) if scelta == "uninstall" else dico("Installo {0}", voce.nome) if azione.tipo == "programma" and scelta == "install" else voce.nome
        fine = dico("{0}: fatto", voce.nome) if not (azione.tipo == "programma" and scelta in ("install", "uninstall")) else dico("{0} non c'è più", voce.nome) if togli else dico("{0} è installato", voce.nome)
        self.lavora(azione.id, titolo, lambda c: bazzite.fai(c, azione, scelta), dico("{0}. Vale dal prossimo riavvio.", fine) if voce.riavvio else dico("{0}. Vale dal prossimo accesso.", fine) if voce.accesso else fine, dico("{0}: è rimasto com'era", voce.nome),
                    poi=lambda c: self._avanza(c, azione))

    def _avanza(self, compito, azione):
        for una in self.righe.get(azione.id, ()):
            una.aggiorna()
        if compito.stato not in ("coda", "lavoro"):
            self.chiedi_stato(azione, True)

    def _rimetti(self, azione):
        for una in self.righe.get(azione.id, ()):
            una.aggiorna()

    def _nel_terminale(self, azione, comando):
        try:
            processo = bazzite.in_terminale(azione.voce.nome, comando)
        except OSError as errore:
            self.dimmi_errore(dico("Il terminale non si apre"), *sistema.in_parole_semplici(errore))
            return
        self.avvisa(dico("Continua nel terminale che si è aperto."))
        threading.Thread(target=lambda: (processo.wait(), GLib.idle_add(lambda: self.chiedi_stato(azione, True) and False)), daemon=True).start()

    def _in_steam(self, voce):
        """La stessa cosa che fa "Get Media Apps" di Bazzite: il servizio diventa una voce di Steam, comoda con il controller."""
        titoli = {a["id"]: a["title"] for s in bazzite.yaml.safe_load(bazzite.FILE.read_text(encoding="utf-8"))["screens"] for a in s["actions"]}
        nome = titoli.get(voci.IN_STEAM[voce.id], voce.nome)
        self.lavora(f"steam-{voce.id}", dico("Metto {0} in Steam", voce.nome), lambda c: bazzite.esegui(c, f'ujust get-media-app "{nome}"'),
                    dico("{0} è in Steam, fra i giochi che non sono di Steam.", voce.nome), dico("{0} non è entrato in Steam", voce.nome))

    # --- Stato ---

    def _visti(self, presenti, _errore):
        self.da_sapere.discard("presenti")
        if presenti is None or presenti == self.presenti:
            return
        self.presenti = presenti
        for scheda in self.schede:
            scheda.aggiorna()

    def guarda(self):
        super().guarda()
        self.guarda_la_versione()

    # --- Ricerca ---

    def _scelta(self, _elenco, scelta):
        if not scelta:
            return
        nome = self.nomi[scelta.get_index()]
        if self.cerca.get_text():
            self.cerca.set_text("")
        self._apri_pagina(nome)
        self.contenuto.set_title(next((t for n, t, *_ in voci.SEZIONI if n == nome), dico("Inizio")))
        self.divisa.set_show_content(True)

    def _dimentica_le_trovate(self):
        self.dimentica(self.trovati)
        vecchia = self.trovate.get_first_child()
        if vecchia:
            for elenco in (*self.righe.values(), self.accensioni, self.canali):
                elenco[:] = [r for r in elenco if not r.is_ancestor(vecchia)]
            self.trovate.remove(vecchia)

    def _cercato(self, campo):
        testo = campo.get_text().strip()
        if not testo:
            scelta = self.elenco.get_selected_row() or self.elenco.get_row_at_index(0)
            self.elenco.select_row(scelta)
            self._apri_pagina(self.nomi[scelta.get_index()])
            self._dimentica_le_trovate()
            return
        parole = gc.semplice(testo).split()

        def quanto(nome, resto):
            nome, resto = gc.semplice(nome), gc.semplice(resto)
            return 0 if all(p in nome for p in parole) else 1 if all(p in nome or p in resto for p in parole) else None

        tutte = [v for *_x, gruppi in (*voci.SEZIONI, (voci.SVILUPPO,)) for g in gruppi if isinstance(g, voci.Gruppo) for v in g.voci]
        punti = sorted(((q, i, v) for i, v in enumerate(tutte) if (q := quanto(v.nome, f"{v.cerca} {v.testo}")) is not None), key=lambda x: x[:2])
        # Quelle che il Gaming Center manda qui ci sono già, fra le righe
        cards = sorted(((q, i, v) for i, v in enumerate(VOCI.values()) if v.tipo != "portale" and (q := quanto(v.nome, f"{v.cerca} {v.testo}")) is not None), key=lambda x: x[:2])
        windows = [w for w in DA_WINDOWS if quanto(w[0], w[1]) is not None]
        self._dimentica_le_trovate()
        righe = [r for r in (self.riga(v) for _q, _i, v in punti[:12]) if r and r.get_visible()] + [self._riga_windows(*w) for w in windows]
        if righe:
            scatola = Adw.PreferencesGroup()
            for una in righe:
                scatola.add(una)
            self.trovate.append(scatola)
        self.trovate.set_visible(bool(righe))
        self.trovati.riempi([self.scheda(v) for _q, _i, v in cards[:12]])
        self.programmi_trovati.set_visible(bool(cards))
        self.trovati_testo.set_label(dico("Per «{0}»", testo) if righe or cards else dico("Qui non trovo niente per «{0}»", testo))
        self.fra_i_giochi.set_title(dico("È un gioco? Cerca «{0}» nella guida", testo))
        self.pagine.set_visible_child_name("cerca")

    def _fra_i_giochi(self):
        sistema.subprocess.Popen(["neferos-gaming-center", "--cerca", self.cerca.get_text().strip()], start_new_session=True)


class App(gc.App):
    """Come quella del Gaming Center: cambiano la finestra e gli argomenti."""

    def __init__(self):
        Adw.Application.__init__(self, application_id=ID, flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
        self.finestra = None

    def do_startup(self):
        gc.App.do_startup(self)
        schermo = Gdk.Display.get_default()
        Gtk.IconTheme.get_for_display(schermo).add_search_path(str(CARTELLA / "icone"))
        stile = Gtk.CssProvider()
        stile.load_from_path(str(CARTELLA / "stile.css"))
        Gtk.StyleContext.add_provider_for_display(schermo, stile, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
        self.colori.connect("changed", lambda *_: self.finestra and self.finestra.tema_da_fuori())

    def do_command_line(self, riga_di_comando):
        argomenti = riga_di_comando.get_arguments()[1:]
        if argomenti == ["--windows"]:
            self.riavvia_in_windows()
            return 0
        if not self.finestra:
            self.finestra = Portale(self)
            self.finestra.aspetta_le_risposte()
        if argomenti == ["--benvenuto"]:
            self.finestra.saluto.set_label(dico("Benvenuto in NeferOS, {0}", pc.come_ti_chiami()))
            if not pc.GNOME:
                self.finestra.chiedi_la_barra()
        elif len(argomenti) == 2 and argomenti[0] == "--sezione" and argomenti[1] in self.finestra.nomi:
            self.finestra.vai(argomenti[1])
        self.finestra.present()
        if len(argomenti) == 2 and argomenti[0] == "--cerca":
            self.finestra.cerca_questo(argomenti[1])
        return 0

    def riavvia_in_windows(self):
        """La domanda sta sopra al Portale, se è aperto. Dal menu dei programmi sta da sola, e poi il programma si chiude."""
        self.hold()
        if self.finestra:
            self.finestra.present()

        def finestra(titolo, testo, scritta="", fai=None):
            nuova = Adw.AlertDialog(heading=titolo, body=testo)
            nuova.add_response("no", dico("Annulla") if scritta else dico("Chiudi"))
            if scritta:
                nuova.add_response("si", scritta)
                nuova.set_response_appearance("si", Adw.ResponseAppearance.SUGGESTED)
            nuova.connect("response", lambda _f, r: fai() if r == "si" else self.release())
            nuova.present(self.finestra)

        def vai():
            in_disparte(pc.riavvia_in_windows, lambda _e, errore: finestra(dico("Windows non si apre da qui"), errore[0]) if errore else self.release())

        if not pc.c_e_windows():
            finestra(dico("Non trovo Windows"), dico("La scheda madre non lo ha fra i sistemi da avviare. Se è su un disco appena collegato, riavvia una volta e riprova."))
        elif pc.GNOME:
            vai()  # prima di riavviare GNOME chiede già da sé, e aspetta un minuto
        else:
            finestra(dico("Riavviare in Windows?"), dico("Il PC si riavvia subito: prima salva quello che stai facendo."), dico("Riavvia"), vai)


def main(argomenti):
    if len(argomenti) == 3 and argomenti[1] == "--browser" and argomenti[2] in VOCI:
        # È quello che fa una voce del menu: si apre il servizio senza aprire il Portale
        try:
            sistema.avvia_web(VOCI[argomenti[2]])
            return 0
        except sistema.Problema as problema:
            sistema.subprocess.run(["notify-send", "-a", dico("Portale NeferOS"), "-i", ID, VOCI[argomenti[2]].nome, str(problema)], check=False)
            return 1
    if argomenti[1:] == ["--benvenuto"]:
        # Si apre da solo una volta, al primo accesso. Dopo sta nel menu
        if SEGNO.exists() or pc.dal_vivo():
            return 0
        SEGNO.parent.mkdir(parents=True, exist_ok=True)
        SEGNO.touch()
    GLib.set_prgname(ID)
    GLib.set_application_name(dico("Portale NeferOS"))
    return App().run(argomenti)


assert catalogo.VOCI is VOCI and gc.VOCI is VOCI and sistema.VOCI is VOCI  # le nostre voci devono valere anche per loro

if __name__ == "__main__":
    sys.exit(main(sys.argv))
