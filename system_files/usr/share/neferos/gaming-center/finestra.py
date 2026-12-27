"""La finestra del Gaming Center."""

import shutil
import sys
import urllib.parse
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk, Pango  # noqa: E402

import ffxiv  # noqa: E402
import guida  # noqa: E402
import prepara  # noqa: E402
import sistema  # noqa: E402
import steam  # noqa: E402
from catalogo import CONSIGLIATI, SEZIONI, VOCI  # noqa: E402
from giochi import Gioco, PaginaGuida, SchedaGioco  # noqa: E402
from pezzi import Comando, Griglia, blocco, etichetta, in_disparte, pagina, pulsante, riga, testata  # noqa: E402

ID = "org.neferos.GamingCenter"
COMANDO_LSFG = "ujust get-lsfg"
CARTELLA = Path(__file__).resolve().parent
RISERVA = {"emulatori": "gc-emulatore", "strumenti": "gc-strumento", "proton": "gc-proton", "cloud": "gc-nube-blu", "ai": "gc-ai"}
SEZIONE_DI = {v.id: nome for nome, _t, _s, _d, gruppi in SEZIONI for g in gruppi for v in g.voci}


class Icona(Gtk.Image):
    """L'icona di una voce: dal tema se c'è, altrimenti da Flathub, e intanto una nostra."""

    def __init__(self, voce, misura):
        super().__init__(pixel_size=misura, accessible_role=Gtk.AccessibleRole.PRESENTATION)
        tema = Gtk.IconTheme.get_for_display(Gdk.Display.get_default())
        if voce.icona:
            self.set_from_icon_name(voce.icona if tema.has_icon(voce.icona) else "gc-gioco")
        elif tema.has_icon(voce.rif):
            self.set_from_icon_name(voce.rif)
        else:
            self.set_from_icon_name(RISERVA.get(SEZIONE_DI.get(voce.id), "gc-gioco"))
            if voce.tipo == "flatpak":
                in_disparte(lambda: sistema.icona_da_flathub(voce.rif), self._arrivata)
        if voce.logo:
            if pronto := sistema.logo_pronto(voce):
                self._arrivata(pronto, None)
            else:
                # Il sito del produttore si contatta solo quando l'icona si vede davvero
                self.attesa = self.connect("map", self._chiedi_il_logo, voce)

    def _chiedi_il_logo(self, _icona, voce):
        self.disconnect(self.attesa)
        in_disparte(lambda: sistema.logo_ufficiale(voce), self._arrivata)

    def _arrivata(self, file, _errore):
        if file:
            try:
                self.set_from_paintable(Gdk.Texture.new_from_filename(str(file)))
            except GLib.Error:
                pass


class Scheda(Gtk.Box):
    """Una voce del catalogo: icona, nome, a cosa serve e il pulsante giusto per il suo stato."""

    def __init__(self, finestra, voce):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=10, css_classes=["scheda"], width_request=236)
        self.finestra, self.voce = finestra, voce

        testa = Gtk.Box(spacing=12)
        testa.append(Icona(voce, 48))
        testa.append(etichetta(voce.nome, "nome", hexpand=True, valign=Gtk.Align.CENTER, lines=2, max_width_chars=14))
        menu = Gio.Menu()
        self.altro = Gtk.MenuButton(icon_name="gc-altro-symbolic", valign=Gtk.Align.START, menu_model=menu,
                                    tooltip_text="Altro", css_classes=["flat", "circular"])
        self.menu = menu
        testa.append(self.altro)
        self.append(testa)

        self.append(etichetta(voce.testo, "testo", vexpand=True, valign=Gtk.Align.START, max_width_chars=30))

        self.barra = Gtk.ProgressBar(opacity=0, pulse_step=0.12)  # c'è sempre, così la scheda non cambia altezza
        self.append(self.barra)
        self.piede = Gtk.Box(spacing=8)
        self.stato = etichetta("", "testo", hexpand=True, valign=Gtk.Align.CENTER, lines=1, ellipsize=Pango.EllipsizeMode.END)
        self.piede.append(self.stato)
        self.azione = Gtk.Button(css_classes=["azione"], halign=Gtk.Align.END)
        self.azione.connect("clicked", self._premuto)
        self.piede.append(self.azione)
        self.append(self.piede)
        self.aggiorna()

    def aggiorna(self):
        compito = self.finestra.compiti.get(self.voce.id)
        presente = self.voce.id in self.finestra.presenti
        al_lavoro = compito is not None and compito.stato in ("coda", "lavoro")
        self.barra.set_opacity(1 if al_lavoro else 0)
        self.azione.remove_css_class("suggested-action")
        self.stato.remove_css_class("acceso")
        self.altro.set_visible(not al_lavoro)
        self._scrivi_menu(presente)
        if al_lavoro:
            self.stato.set_label(compito.testo)
            self.azione.set_label("Annulla")
            if compito.frazione is None:
                self.barra.pulse()
            else:
                self.barra.set_fraction(compito.frazione)
        elif presente:
            self.stato.set_label("Già in NeferOS" if self.voce.tipo == "sistema" else "Spento" if self.voce.tipo == "ffxiv" and not ffxiv.acceso() else "Installato")
            self.azione.set_label("Come si usa" if self.voce.tipo == "ffxiv" else "Avvia")
            self.azione.add_css_class("suggested-action")
        else:
            self.stato.set_label("")
            self.azione.set_label("Installa")

    def _scrivi_menu(self, presente):
        self.menu.remove_all()
        if presente and self.voce.tipo == "ffxiv":
            self.menu.append("Spegni" if ffxiv.acceso() else "Accendi", f"win.interruttore::{self.voce.id}")
            self.menu.append("Aggiorna", f"win.installa::{self.voce.id}")
        if presente and self.voce.tipo in ("flatpak", "web", "steam", "appimage", "pacchetto", "ffxiv"):
            self.menu.append("Disinstalla", f"win.disinstalla::{self.voce.id}")
        if self.voce.browser:
            self.menu.append("Apri nel browser", f"win.browser::{self.voce.id}")
        if self.voce.sito:
            self.menu.append("Sito", f"win.sito::{self.voce.id}")
        self.altro.set_sensitive(self.menu.get_n_items() > 0)

    def _premuto(self, _bottone):
        compito = self.finestra.compiti.get(self.voce.id)
        if compito and compito.stato in ("coda", "lavoro"):
            compito.annulla.cancel()
            self.stato.set_label("Annullo")
        elif self.voce.id in self.finestra.presenti:
            self.finestra.avvia(self.voce)
        else:
            self.finestra.installa(self.voce)


class Finestra(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Gaming Center", default_width=1180, default_height=800,
                         width_request=360, height_request=420, icon_name=ID)
        self.operaio = sistema.Operaio()
        self.compiti = {}
        self.presenti = set()
        self.schede = []
        self.scheda_video = None
        self.guida = None       # vedi guida.py
        self.di_steam = {}      # i giochi installati, per numero
        self.scelte = steam.Scelte()  # cosa hanno già impostato in Steam
        self.gia = {}           # e cosa abbiamo impostato noi: vedi prepara.fatti()
        self.da_preparare, self.a_posto = {}, set()
        self.ha_ge = self.nostro_ge = False
        self.visti = None       # l'ultima lettura di tutto questo
        self.da_mostrare = None  # il gioco chiesto prima che fosse finita
        self.aperta = None      # la scheda di gioco aperta

        for nome, fai in (("disinstalla", self._disinstalla), ("sito", self._sito), ("browser", self.nel_browser), ("installa", self.installa), ("interruttore", self._interruttore)):
            azione = Gio.SimpleAction.new(nome, GLib.VariantType.new("s"))
            azione.connect("activate", lambda _a, p, f=fai: f(VOCI[p.get_string()]))
            self.add_action(azione)
        azione = Gio.SimpleAction.new("vai", GLib.VariantType.new("s"))
        azione.connect("activate", lambda _a, p: self.vai(p.get_string()))
        self.add_action(azione)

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

        self.connect("notify::is-active", lambda *_: self.is_active() and self.guarda())
        self.connect("close-request", self._la_chiudono)
        self.guarda()
        in_disparte(sistema.scheda_video, self._ecco_la_scheda)
        self.prepara_la_guida()

    # --- Struttura ---

    def _fai_lato(self):
        self.elenco = Gtk.ListBox(css_classes=["navigation-sidebar", "lato"], vexpand=True)
        self.nomi = []
        for nome, titolo, simbolo in (("inizio", "Inizio", "gc-casa-symbolic"), *((n, t, s) for n, t, s, _d, _g in SEZIONI)):
            riga = Gtk.Box(spacing=12, margin_start=4)
            riga.append(Gtk.Image(icon_name=simbolo))
            riga.append(Gtk.Label(label=titolo, xalign=0))
            if nome == "cloud":
                # Da qui in giù non si gioca su questo PC: cloud gaming e assistenti stanno per conto loro
                self.elenco.append(Gtk.ListBoxRow(child=Gtk.Separator(valign=Gtk.Align.CENTER), selectable=False, activatable=False, css_classes=["stacco"]))
                self.nomi.append(None)
            self.elenco.append(riga)
            self.nomi.append(nome)
        self.elenco.connect("row-selected", self._scelta)

        self.lavori = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, css_classes=["lavori"], visible=False)
        self.lavori_testo = etichetta("", "testo", lines=2, ellipsize=Pango.EllipsizeMode.END)
        self.lavori_barra = Gtk.ProgressBar()
        self.lavori.append(self.lavori_testo)
        self.lavori.append(self.lavori_barra)

        colonna = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        colonna.append(Gtk.ScrolledWindow(child=self.elenco, hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True))
        colonna.append(self.lavori)
        vista = Adw.ToolbarView(content=colonna)
        vista.add_top_bar(Adw.HeaderBar())
        self.divisa.set_sidebar(Adw.NavigationPage(child=vista, title="Gaming Center"))

    def _fai_contenuto(self):
        self.cerca = Gtk.SearchEntry(placeholder_text="Cerca un gioco o un programma", hexpand=True)
        self.cerca.connect("search-changed", self._cercato)
        self.cerca.connect("stop-search", lambda c: c.set_text(""))
        testa = Adw.HeaderBar(title_widget=Adw.Clamp(child=self.cerca, maximum_size=420))
        self.pagine.add_named(self._pagina_inizio(), "inizio")
        for nome, titolo, _simbolo, testo, gruppi in SEZIONI:
            if nome == "ottimizza":
                contenuto = Ottimizzazioni(self)
            elif nome == "guida":
                contenuto = PaginaGuida(self)
            elif nome == "proton":
                self.proton = Proton(self)
                contenuto = self._pagina_gruppi(titolo, testo, gruppi, prima=self.proton)
            else:
                contenuto = self._pagina_gruppi(titolo, testo, gruppi)
            self.pagine.add_named(contenuto, nome)
        self.trovati, self.trovati_giochi = Griglia(3), Griglia(3)
        self.trovati_testo = etichetta("", "titolo-sezione")
        self.programmi_trovati = blocco("Programmi", self.trovati)
        self.giochi_trovati = blocco("Giochi", self.trovati_giochi, testo="Aprine uno per sapere come farlo partire.")
        self.protondb = Gtk.Button(halign=Gtk.Align.START)
        self.protondb.connect("clicked", self._su_protondb)
        self.pagine.add_named(pagina(self.trovati_testo, self.programmi_trovati, self.giochi_trovati, self.protondb), "cerca")
        vista = Adw.ToolbarView(content=self.pagine)
        vista.add_top_bar(testa)
        self.contenuto = Adw.NavigationPage(child=vista, title="Inizio")
        self.divisa.set_content(self.contenuto)
        self.elenco.select_row(self.elenco.get_row_at_index(0))

    def scheda(self, voce):
        scheda = Scheda(self, voce)
        self.schede.append(scheda)
        return scheda

    def dimentica(self, griglia):
        """Le schede di una griglia che sta per sparire non vanno più tenute aggiornate."""
        vecchie = {f.get_child() for f in griglia}
        self.schede = [s for s in self.schede if s not in vecchie]

    def _pagina_gruppi(self, titolo, testo, gruppi, prima=None):
        parti = [testata(titolo, testo)]
        if prima:
            parti.append(prima)
        for gruppo in gruppi:
            griglia = Griglia(3)
            griglia.riempi([self.scheda(v) for v in gruppo.voci])
            parti.append(blocco(gruppo.titolo, griglia, testo=gruppo.testo))
        return pagina(*parti)

    def _pagina_inizio(self):
        quadro = Gtk.Overlay(css_classes=["testata"], overflow=Gtk.Overflow.HIDDEN)
        self.quadro = Gtk.Picture(content_fit=Gtk.ContentFit.COVER, can_shrink=True)
        quadro.set_child(self.quadro)
        stile = Adw.StyleManager.get_default()
        stile.connect("notify::dark", lambda *_: self._scegli_quadro())
        self._scegli_quadro()
        velo = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, css_classes=["velo"])
        una_riga = {"wrap": False, "ellipsize": Pango.EllipsizeMode.END}  # a capo, dentro un Overlay, si allungherebbe all'infinito
        velo.append(etichetta("Cosa giochi oggi?", "titolo", vexpand=True, valign=Gtk.Align.END, **una_riga))
        self.pc = Gtk.Box(spacing=10, css_classes=["riga"])
        self.pc.append(Gtk.Image(icon_name="gc-scheda-symbolic"))
        self.pc_testo = etichetta("Guardo la scheda video", hexpand=True, **una_riga)
        self.pc.append(self.pc_testo)
        velo.append(self.pc)
        velo.append(Gtk.Button(label="Guida ai giochi", halign=Gtk.Align.START, margin_top=8, css_classes=["suggested-action"], action_name="win.vai", action_target=GLib.Variant("s", "guida")))
        quadro.add_overlay(velo)
        quadro.add_overlay(Gtk.Image(icon_name=ID, pixel_size=128, halign=Gtk.Align.END, valign=Gtk.Align.CENTER, margin_end=40,
                                     accessible_role=Gtk.AccessibleRole.PRESENTATION))

        self.pronti = Griglia(8)
        self.pronti.set_homogeneous(True)
        self.per_cominciare = Griglia(3)
        self.blocco_consigli = blocco("Per cominciare", self.per_cominciare)
        return pagina(quadro, blocco("Pronti da avviare", self.pronti, testo="Quello che installi compare qui."), self.blocco_consigli)

    def _scegli_quadro(self):
        ora = "notte" if Adw.StyleManager.get_default().get_dark() else "giorno"
        self.quadro.set_filename(str(CARTELLA / f"testata-{ora}.jpg"))

    # --- Stato ---

    def guarda(self):
        """Rilegge cosa è installato: a ogni ritorno sulla finestra, e alla fine di ogni lavoro."""
        in_disparte(sistema.presenti, self._visti)

    def _visti(self, presenti, _errore):
        if presenti is None or presenti == self.presenti:
            return
        self.presenti = presenti
        self.pronti.riempi([self._tessera(v) for v in VOCI.values() if v.id in presenti])
        self.dimentica(self.per_cominciare)
        consigli = [VOCI[i] for i in CONSIGLIATI if i not in presenti][:6]
        self.per_cominciare.riempi([self.scheda(v) for v in consigli])
        self.blocco_consigli.set_visible(bool(consigli))
        for scheda in self.schede:
            scheda.aggiorna()

    def _tessera(self, voce):
        dentro = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        dentro.append(Icona(voce, 64))
        nome = Gtk.Label(label=voce.nome, wrap=True, justify=Gtk.Justification.CENTER, lines=2, ellipsize=Pango.EllipsizeMode.END, max_width_chars=12)
        dentro.append(nome)
        tessera = Gtk.Button(child=dentro, css_classes=["flat", "tessera"], tooltip_text=f"Avvia {voce.nome}", width_request=112)
        tessera.connect("clicked", lambda _b: self.avvia(voce))
        return tessera

    def _ecco_la_scheda(self, scheda, _errore):
        self.scheda_video = scheda
        if scheda and scheda["vera"]:
            testo = f"{scheda['nome']}, driver {scheda['driver']}: pronta."
        elif sistema.macchina_virtuale():
            testo = "Sei in una macchina virtuale: qui installi e provi, per giocare serve un PC vero."
        else:
            testo = "La scheda video non risponde. Riavvia, e se non basta controlla di avere l'immagine giusta per la tua."
        self.pc_testo.set_label(testo)
        self.pagine.get_child_by_name("ottimizza").ecco_la_scheda(scheda)
        if self.visti:
            self._rifai_i_giochi()  # certi consigli valgono solo per una marca

    # --- Guida ai giochi ---

    def prepara_la_guida(self):
        in_disparte(guida.leggi, self._ecco_la_guida)

    def _ecco_la_guida(self, letta, _errore):
        self.guida = letta
        self.pagine.get_child_by_name("guida").arrivata()
        if letta:
            self.guarda_i_giochi()
            if self.cerca.get_text():
                self._cercato(self.cerca)  # chi ha già scritto qualcosa aspettava anche i giochi

    def guarda_i_giochi(self):
        """Rilegge i giochi di Steam su questo PC e quello che hanno impostato."""
        in_disparte(lambda: (guida.di_steam(), steam.scelte(), prepara.fatti(), sistema.ha_ge(), sistema.versione_ge() is not None), self._ecco_i_giochi)

    def _ecco_i_giochi(self, esito, _errore):
        if not esito or not self.guida:
            return
        if esito != self.visti:
            self.visti = esito
            self.di_steam, self.scelte, self.gia, self.ha_ge, self.nostro_ge = esito
            self._rifai_i_giochi()
        if self.da_mostrare:
            quale, self.da_mostrare = self.da_mostrare, None
            self.mostra_gioco(*quale)

    def _rifai_i_giochi(self):
        self.da_preparare, self.a_posto = prepara.da_preparare(self.di_steam, self.guida, self.marca(), self.scelte, self.gia)
        self.pagine.get_child_by_name("guida").aggiorna()
        if self.aperta:
            self.aperta.riempi()

    def marca(self):
        """La marca della scheda video su cui girano i giochi: alcuni consigli valgono solo per una."""
        if not self.scheda_video:
            return prepara.marca()
        return self.scheda_video["marca"] if self.scheda_video["vera"] else ""

    def mostra_gioco(self, chiave, nome="", subito=False):
        """Apre la scheda di un gioco. Con subito, se c'è qualcosa da preparare comincia a farlo: lo chiede il pulsante degli avvisi."""
        if not self.visti:
            self.da_mostrare = chiave, nome, subito
            return
        if self.aperta:
            self.aperta.force_close()
        self.aperta = SchedaGioco(self, chiave, nome or (self.di_steam[chiave].nome if chiave in self.di_steam else ""))
        self.aperta.connect("closed", self._chiusa)
        self.aperta.present(self)
        if subito and chiave in self.da_preparare:
            self.prepara({chiave: self.da_preparare[chiave]})

    def _chiusa(self, scheda):
        if self.aperta is scheda:
            self.aperta = None

    def al_lavoro_su(self, *numeri):
        """Il lavoro in corso, o in coda, che sta cambiando in Steam uno di questi giochi."""
        return next((c for c in self.compiti.values() if c.stato in ("coda", "lavoro") and not c.giochi.isdisjoint(numeri)), None)

    def prepara(self, lavori):
        """Imposta in Steam Proton e opzioni di avvio di uno o più giochi: {numero: prepara.Lavoro}"""
        nomi = [lavoro.nome for lavoro in lavori.values()]
        uno = len(nomi) == 1
        chi = nomi[0] if uno else f"{len(nomi)} giochi"
        self._cambia_steam(lavori, f"Preparo {chi}", lambda c, riapri: prepara.prepara(c, lavori, riapri),
                           f"{chi} è pronto" if uno else f"{chi} sono pronti", f"{chi} non è cambiato" if uno else "I giochi non sono cambiati")

    def rimetti(self, numero, nome):
        """Toglie da Steam quello che abbiamo impostato noi per quel gioco."""
        self._cambia_steam([numero], f"Rimetto {nome} com'era", lambda c, riapri: prepara.a_steam_chiuso(c, lambda: prepara.rimetti(numero), riapri),
                           f"{nome} è tornato com'era", f"{nome} non è cambiato")

    def _cambia_steam(self, numeri, titolo, lavoro, finito, fallito):
        gettone, numeri = self.gettone(), frozenset(numeri)
        # Steam si riapre sul gioco, se è uno solo: manca solo da premere Gioca
        dove = f"steam://nav/games/details/{next(iter(numeri))}" if len(numeri) == 1 else None

        def via():
            self.lavora(f"steam {' '.join(sorted(numeri))}", titolo, lambda c: lavoro(c, lambda: sistema._apri("steam", dove, gettone)),
                        finito, fallito, poi=self._avanza_in_steam, giochi=numeri)

        def chiedi(aperto, _errore):
            if not aperto:
                via()
                return
            domanda = Adw.AlertDialog(heading="Chiudo e riapro Steam?", body="Queste impostazioni le legge solo quando parte. Se sta scaricando, poi riprende da dov'era.")
            domanda.add_response("no", "Non ora")
            domanda.add_response("si", "Sì, fai tu")
            domanda.set_response_appearance("si", Adw.ResponseAppearance.SUGGESTED)
            domanda.set_default_response("si")
            domanda.connect("response", lambda _d, r: r == "si" and via())
            domanda.present(self)

        in_disparte(steam.aperto, chiedi)

    def _avanza_in_steam(self, compito):
        self.pagine.get_child_by_name("guida").avanza()
        if self.aperta:
            self.aperta.avanza()
        if compito.stato not in ("coda", "lavoro"):
            self.guarda_i_giochi()

    def da_solo(self, acceso):
        """L'interruttore che lascia preparare i giochi nuovi senza chiedere: lo legge avvisi.py."""
        if acceso:
            prepara.DA_SOLO.parent.mkdir(parents=True, exist_ok=True)
            prepara.DA_SOLO.touch()
        else:
            prepara.DA_SOLO.unlink(missing_ok=True)
        # Gli avvisi devono accorgersi anche di quando Steam si chiude, o smettere di farlo
        sistema.subprocess.Popen(["systemctl", "--user", "start", "--no-block", "neferos-guida.service"], stdout=sistema.subprocess.DEVNULL, stderr=sistema.subprocess.DEVNULL)

    # --- Navigazione e ricerca ---

    def vai(self, nome):
        self.elenco.select_row(self.elenco.get_row_at_index(self.nomi.index(nome)))

    def _scelta(self, _elenco, riga):
        if not riga:
            return
        nome = self.nomi[riga.get_index()]
        if self.cerca.get_text():
            self.cerca.set_text("")
        self.pagine.set_visible_child_name(nome)
        self.contenuto.set_title(next((t for n, t, *_ in SEZIONI if n == nome), "Inizio"))
        self.divisa.set_show_content(True)

    def _cercato(self, campo):
        testo = campo.get_text().strip()
        if not testo:
            riga = self.elenco.get_selected_row() or self.elenco.get_row_at_index(0)
            self.elenco.select_row(riga)
            self.pagine.set_visible_child_name(self.nomi[riga.get_index()])
            return
        parole = semplice(testo).split()
        punti = []
        for voce in VOCI.values():
            nome, resto = semplice(voce.nome), semplice(f"{voce.cerca} {voce.testo}")
            if all(p in nome or p in resto for p in parole):
                punti.append((0 if all(p in nome for p in parole) else 1, voce))
        trovate = [v for _p, v in sorted(punti, key=lambda x: x[0])]
        giochi = self.guida.cerca(testo) if self.guida else []
        self.dimentica(self.trovati)
        self.trovati.riempi([self.scheda(v) for v in trovate])
        self.trovati_giochi.riempi([Gioco(self, chiave) for chiave in giochi])
        self.programmi_trovati.set_visible(bool(trovate))
        self.giochi_trovati.set_visible(bool(giochi))
        self.trovati_testo.set_label(f"Per «{testo}»" if trovate or giochi else f"Non trovo niente per «{testo}»")
        self.protondb.set_label(f"Cerca «{testo}» su ProtonDB")
        self.protondb.set_visible(not giochi)
        self.pagine.set_visible_child_name("cerca")

    def _su_protondb(self, _bottone):
        self.apri_sito("https://www.protondb.com/search?q=" + urllib.parse.quote(self.cerca.get_text().strip()))

    def apri_sito(self, indirizzo):
        Gtk.UriLauncher.new(indirizzo).launch(self, None, None)

    # --- Azioni ---

    def gettone(self):
        """Il permesso di KDE perché il programma avviato venga davanti invece di aprirsi dietro."""
        try:
            info = Gio.AppInfo.create_from_commandline("kstart", None, Gio.AppInfoCreateFlags.SUPPORTS_STARTUP_NOTIFICATION)
            return self.get_display().get_app_launch_context().get_startup_notify_id(info, [])
        except (GLib.Error, TypeError):
            return None

    def installa_ge(self):
        self.vai("proton")
        self.proton.installa()

    def _interruttore(self, _voce):
        """Spegne ReShade per una partita, o lo riaccende: dopo un aggiornamento del gioco può volerci un po' prima che ci vada d'accordo."""
        acceso = ffxiv.acceso()
        ffxiv.accendi(not acceso)
        for scheda in self.schede:
            scheda.aggiorna()
        self.avvisa("ReShade è spento. Il gioco parte come se non ci fosse." if acceso else "ReShade è acceso.")

    def avvia(self, voce):
        if voce.tipo == "ffxiv":
            self.spiega("Come si usa", "Fai partire il gioco con XIVLauncher. La prima volta prepara tutti i filtri, e può metterci qualche minuto.\n\n"
                        "Maiusc + F2 apre ReShade, per scegliere un preset. Maiusc + F3 accende e spegne i filtri.\n\n"
                        "I preset di GShade vanno nella cartella dei preset. Quelli che avevi già li trovi nella cartella GShade.",
                        ("Apri la cartella dei preset", lambda: Gtk.FileLauncher.new(Gio.File.new_for_path(str(ffxiv.cartella_preset()))).launch(self, None, None)))
            return
        gettone = self.gettone()
        if voce.id != "geforcenow":
            self._avvia(voce, gettone)
            return
        # Senza decodifica video nella scheda il programma di NVIDIA si chiude con un codice: meglio saperlo prima
        in_disparte(sistema.decodifica_video, lambda c_e, _errore: self._avvia(voce, gettone) if c_e is not False else self.nel_browser(
            voce, "La scheda video non basta al programma: apro GeForce NOW nel browser"))

    def nel_browser(self, voce, avviso=""):
        """Apre lo stesso servizio nel browser. Se manca un browser adatto, prima lo installa."""
        if not sistema.browser_adatto():
            self.lavora("browser", f"Installo Chrome per {voce.nome}", lambda c: sistema.installa_web(c, voce), "Chrome è pronto", "Chrome non è stato installato",
                        poi=lambda c: c.stato == "fatto" and self.nel_browser(voce))
            return
        in_disparte(lambda: (sistema.installa_web(None, voce), sistema.avvia_web(voce)),
                    lambda _e, errore: self.dimmi_errore(f"{voce.nome} non si apre", *errore) if errore else None)
        self.avvisa(avviso or f"Apro {voce.nome} nel browser")

    def _avvia(self, voce, gettone):
        try:
            sistema.avvia(voce, gettone)
        except (OSError, sistema.Problema) as errore:
            self.dimmi_errore(f"{voce.nome} non si apre", *sistema.in_parole_semplici(errore))
            return
        if voce.id == "xlcore":
            self.spiega("Come usarlo", "In Steam, tasto destro su Final Fantasy XIV, poi Proprietà e Compatibilità. "
                        "Spunta la casella e scegli XLCore [XLM].")
        else:
            self.avvisa(f"Apro {voce.nome}")

    def installa(self, voce):
        if voce.tipo == "lutris":
            sistema.installa_con_lutris(voce, self.gettone())
            self.avvisa(f"Continua nella finestra di Lutris. {voce.nome} comparirà qui quando ha finito.")
            return
        self.lavora(voce.id, f"Installo {voce.nome}", lambda c: sistema.installa(c, voce),
                    f"{voce.nome} è pronto", f"{voce.nome} non è stato installato", voce=voce)

    def _disinstalla(self, voce):
        resta = "I tuoi salvataggi e le impostazioni restano, così se lo reinstalli li ritrovi."
        if SEZIONE_DI.get(voce.id) == "ai":
            resta = "Le conversazioni e le impostazioni restano, così se lo reinstalli le ritrovi."
        elif voce.tipo == "ffxiv":
            resta = "I preset e le impostazioni restano nella cartella del gioco, che torna a partire senza filtri."
        finestra = Adw.AlertDialog(heading=f"Disinstallare {voce.nome}?", body=resta)
        finestra.add_response("no", "Annulla")
        finestra.add_response("si", "Disinstalla")
        finestra.set_response_appearance("si", Adw.ResponseAppearance.DESTRUCTIVE)
        finestra.connect("response", lambda _f, r: r == "si" and self.lavora(
            voce.id, f"Tolgo {voce.nome}", lambda c: sistema.togli(c, voce), f"{voce.nome} non c'è più", f"{voce.nome} è ancora installato"))
        finestra.present(self)

    def _sito(self, voce):
        self.apri_sito(voce.sito)

    def lavora(self, chiave, titolo, lavoro, finito, fallito, voce=None, poi=None, giochi=frozenset()):
        """Mette in fila un lavoro. finito e fallito sono le due cose da dire alla fine; voce, se c'è, si può avviare subito;
        giochi sono i numeri di quelli di Steam che cambia."""
        attuale = self.compiti.get(chiave)
        if attuale and attuale.stato in ("coda", "lavoro"):
            return
        compito = sistema.Compito(chiave, titolo, lavoro, self._cambiato)
        compito.finito, compito.fallito, compito.da_avviare, compito.poi, compito.giochi = finito, fallito, voce, poi, giochi
        compito.riprova = lambda: self.lavora(chiave, titolo, lavoro, finito, fallito, voce, poi, giochi)
        self.compiti[chiave] = compito
        self.operaio.aggiungi(compito)
        self._cambiato(compito)

    def _la_chiudono(self, _finestra):
        """Con un lavoro a metà si nasconde e basta, e si chiude quando ha finito: Steam non deve restare chiuso, né un programma a metà."""
        if not any(c.stato in ("coda", "lavoro") for c in self.compiti.values()):
            return False
        self.set_visible(False)
        return True

    def _cambiato(self, compito):
        for scheda in self.schede:
            if scheda.voce.id == compito.voce:
                scheda.aggiorna()
        self._mostra_lavori()
        if compito.poi:
            compito.poi(compito)
        if compito.stato == "fatto":
            self.guarda()
            self.avvisa(compito.finito, compito.da_avviare)
        elif compito.stato == "errore":
            self.guarda()
            self.present()  # se era nascosta, questo si deve sapere
            self.dimmi_errore(compito.fallito, compito.errore, compito.tecnico, compito.riprova)
        if not self.get_visible():
            self.close()  # e se ce n'è un altro in coda resta ancora nascosta

    def _mostra_lavori(self):
        vivi = [c for c in self.compiti.values() if c.stato in ("coda", "lavoro")]
        self.lavori.set_visible(bool(vivi))
        if not vivi:
            return
        attivo = next((c for c in vivi if c.stato == "lavoro"), vivi[0])
        altri = len(vivi) - 1
        self.lavori_testo.set_label(attivo.titolo + ("" if not altri else ", poi un altro" if altri == 1 else f", poi altri {altri}"))
        if attivo.frazione is None:
            self.lavori_barra.pulse()
        else:
            self.lavori_barra.set_fraction(attivo.frazione)

    # --- Messaggi ---

    def avvisa(self, testo, voce=None):
        avviso = Adw.Toast(title=testo, timeout=5, use_markup=False)
        if voce:
            avviso.set_button_label("Avvia")
            avviso.connect("button-clicked", lambda _a: self.avvia(voce))
        self.avvisi.add_toast(avviso)

    def spiega(self, titolo, testo, altro=None):
        finestra = Adw.AlertDialog(heading=titolo, body=testo)
        if altro:
            finestra.add_response("altro", altro[0])
            finestra.connect("response", lambda _f, r: r == "altro" and altro[1]())
        finestra.add_response("ok", "Ho capito")
        finestra.present(self)

    def dimmi_errore(self, titolo, testo, tecnico="", riprova=None):
        finestra = Adw.AlertDialog(heading=titolo, body=testo)
        if tecnico:
            dettaglio = Gtk.Expander(label="Dettagli tecnici")
            dettaglio.set_child(etichetta(tecnico[:900], "dim-label", selectable=True, margin_top=8))
            finestra.set_extra_child(dettaglio)
        finestra.add_response("ok", "Chiudi")
        if riprova:
            finestra.add_response("riprova", "Riprova")
            finestra.set_response_appearance("riprova", Adw.ResponseAppearance.SUGGESTED)
            finestra.connect("response", lambda _f, r: r == "riprova" and riprova())
        finestra.present(self)


def semplice(testo):
    """Minuscole e senza accenti, per cercare senza pignolerie."""
    return GLib.str_to_ascii(testo.lower(), "it").replace("'", " ").replace(":", " ")


def in_giga(byte):
    return f"{byte / 1e9:.1f} GB".replace(".", ",")


class Proton(Gtk.Box):
    """La parte alta della pagina Proton: GE-Proton, versioni presenti e opzioni di avvio."""

    OPZIONI = (
        # chiave, titolo, spiegazione, testo prima del comando
        ("wayland", "HDR", "Solo con GE-Proton, e con l'HDR acceso nelle impostazioni dello schermo.", "PROTON_ENABLE_WAYLAND=1"),
        ("fps", "Contatore degli FPS", "FPS, temperature e consumi in un angolo dello schermo.", "mangohud"),
        ("dlss", "DLSS più recente", "Schede NVIDIA RTX, solo con GE-Proton.", "PROTON_DLSS_UPGRADE=1"),
        ("fsr4", "FSR 4 al posto di FSR 3.1", "Schede AMD recenti, solo con GE-Proton.", "PROTON_FSR4_UPGRADE=1"),
        ("gamescope", "Finestra protetta", "Per i giochi che perdono il mouse o sbagliano risoluzione.", "gamescope -f --force-grab-cursor --"),
        ("wined3d", "Grafica di riserva", "Per vecchi giochi che non partono o hanno colori strani.", "PROTON_USE_WINED3D=1"),
    )

    PERCHE_GE = "Con correzioni che in quello di Valve non ci sono ancora: video, HDR, giochi appena usciti."

    def __init__(self, finestra):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=26)
        self.finestra = finestra

        self.ge_riga = riga("GE-Proton", self.PERCHE_GE)
        self.ge_barra = Gtk.ProgressBar(visible=False, valign=Gtk.Align.CENTER, width_request=120)
        self.ge_azione = pulsante("Installa", self._ge)
        self.ge_togli = self._cestino("GE-Proton", prepara.GE)
        self.ge_riga.add_suffix(self.ge_barra)
        self.ge_riga.add_suffix(self.ge_togli)
        self.ge_riga.add_suffix(self.ge_azione)
        primo = Adw.PreferencesGroup()
        primo.add(riga("Proton di Valve", "Arriva con Steam e si aggiorna da solo. Per quasi tutti i giochi basta questo.", "gc-fatto-symbolic"))
        primo.add(self.ge_riga)
        self.versioni = Adw.PreferencesGroup(title="Versioni che hai aggiunto", description="In Steam le scegli con il tasto destro sul gioco, poi Proprietà e Compatibilità.", visible=False)
        self.righe = []

        scelte = Adw.PreferencesGroup(title="Opzioni di avvio per Steam",
                                      description="Accendi quello che ti serve, copia la riga e incollala in Steam: tasto destro sul gioco, Proprietà, Opzioni di avvio.")
        self.scelte = {}
        for chiave, titolo, testo, _comando in self.OPZIONI:
            interruttore = Adw.SwitchRow(title=titolo, subtitle=testo)
            interruttore.connect("notify::active", lambda *_: self._componi())
            self.scelte[chiave] = interruttore
            scelte.add(interruttore)
        self.comando = Comando(finestra, "Copiato. Ora incollalo nelle opzioni di avvio del gioco.")
        scelte.add(self.comando)

        for parte in (primo, self.versioni, scelte):
            self.append(parte)
        self.connect("map", lambda *_: self.guarda())
        self._componi()

    def guarda(self):
        in_disparte(lambda: (sistema.versione_ge(), *sistema.proton_installati()), self._visti)

    def _visti(self, esito, _errore):
        nostra, suo_peso, altre = esito or (None, 0, [])
        for vecchia in self.righe:
            self.versioni.remove(vecchia)
        self.righe = [riga(nome, in_giga(peso), coda=self._cestino(nome, nome)) for nome, peso in altre]
        for voce in self.righe:
            self.versioni.add(voce)
        self.versioni.set_visible(bool(altre))
        if not self._occupato():
            self.ge_azione.set_label("Aggiorna" if nostra else "Installa")
            self.ge_togli.set_visible(bool(nostra))
            self.ge_riga.set_subtitle(f"{nostra.removesuffix('-x86_64')}, {in_giga(suo_peso)}. Si aggiorna da solo ogni giorno." if nostra else self.PERCHE_GE)

    def _cestino(self, nome, cartella):
        togli = Gtk.Button(icon_name="gc-togli-symbolic", valign=Gtk.Align.CENTER, css_classes=["flat"], tooltip_text=f"Elimina {nome}")
        togli.connect("clicked", lambda _b: self._elimina(nome, cartella))
        return togli

    def _occupato(self):
        compito = self.finestra.compiti.get("ge-proton")
        return compito is not None and compito.stato in ("coda", "lavoro")

    def _ge(self):
        if self._occupato():
            self.finestra.compiti["ge-proton"].annulla.cancel()
        else:
            self.installa()

    def installa(self):
        self.finestra.lavora("ge-proton", "Installo GE-Proton", sistema.installa_ge,
                             "GE-Proton è aggiornato. Se Steam è aperto, riavvialo per vederlo.", "GE-Proton non è stato installato", poi=self._avanza)

    def _avanza(self, compito):
        al_lavoro = compito.stato in ("coda", "lavoro")
        self.ge_barra.set_visible(al_lavoro)
        if al_lavoro:
            self.ge_azione.set_label("Annulla")
            self.ge_togli.set_visible(False)
            self.ge_riga.set_subtitle(compito.testo)
            if compito.frazione is None:
                self.ge_barra.pulse()
            else:
                self.ge_barra.set_fraction(compito.frazione)
        else:
            self.guarda()

    def _elimina(self, nome, cartella):
        domanda = Adw.AlertDialog(heading=f"Eliminare {nome}?", body="I giochi che la usano in Steam torneranno a chiederti quale Proton usare.")
        domanda.add_response("no", "Annulla")
        domanda.add_response("si", "Elimina")
        domanda.set_response_appearance("si", Adw.ResponseAppearance.DESTRUCTIVE)
        domanda.connect("response", lambda _d, r: r == "si" and self.finestra.lavora(
            f"togli-{nome}", f"Elimino {nome}", lambda c: sistema.togli_proton(c, cartella), f"{nome} non c'è più", f"{nome} è ancora qui",
            poi=lambda c: c.stato == "fatto" and self.guarda()))
        domanda.present(self.finestra)

    def _componi(self):
        accese = [(chiave, comando) for chiave, _t, _s, comando in self.OPZIONI if self.scelte[chiave].get_active()]
        # Prima le variabili, poi i programmi che avvolgono il gioco, e il gioco per ultimo
        variabili = [c for _k, c in accese if "=" in c.split()[0]]
        programmi = [c for _k, c in accese if "=" not in c.split()[0]]
        if len(programmi) == 2:
            # Dentro gamescope il contatore si chiede a gamescope
            programmi = ["gamescope -f --force-grab-cursor --mangoapp --"]
        self.comando.componi([*variabili, *programmi])


class Ottimizzazioni(Gtk.ScrolledWindow):
    """Cosa è già acceso, letto dal PC e non dato per scontato, e cosa si può accendere."""

    def __init__(self, finestra):
        super().__init__(hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True)
        self.finestra, self.scheda, self.muto = finestra, None, True
        testa = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        testa.append(etichetta("Ottimizzazioni", "titolo-sezione"))
        testa.append(etichetta("Le più importanti sono già nel sistema. Qui vedi che ci sono davvero e accendi quelle che dipendono da te.", "dim-label"))

        self.gia = Adw.PreferencesGroup(title="Già attive")
        self.righe_gia = []

        self.tue = Adw.PreferencesGroup(title="Da accendere", description="Quelle per i giochi valgono dal prossimo accesso.")
        self.energia = Adw.ComboRow(title="Profilo di energia", subtitle="Prestazioni tiene alte le frequenze. Consuma e scalda di più.",
                                    model=Gtk.StringList.new(["Risparmio", "Bilanciato", "Prestazioni"]))
        self.energia.connect("notify::selected", self._energia)
        self.tue.add(self.energia)
        self.dlss = self._interruttore("DLSS più recente in tutti i giochi", "GE-Proton sostituisce il DLSS vecchio dei giochi con l'ultimo.", lambda a: sistema.accendi_ambiente("dlss", a))
        self.fsr4 = self._interruttore("FSR 4 nei giochi con FSR 3.1", "GE-Proton usa la versione nuova dove il gioco lo permette.", lambda a: sistema.accendi_ambiente("fsr4", a))
        self.vcache = self._interruttore("Giochi sui core con la 3D V-Cache", "", lambda a: self._con_password("vcache", "Cambio i core dei giochi", sistema.accendi_vcache, a))
        self.sched = self._interruttore("Scheduler LAVD, sperimentale", "Nato per Steam Deck: può togliere scatti, può non cambiare niente. Dura fino al riavvio.",
                                        lambda a: self._con_password("scheduler", "Cambio lo scheduler", sistema.accendi_scheduler, a))
        self.immagini = riga("Generazione di fotogrammi", "Lossless Scaling, con qualsiasi gioco. Devi averlo comprato su Steam.")
        apri = Gtk.Button(label="Installa", valign=Gtk.Align.CENTER, width_request=96)
        apri.connect("clicked", lambda _b: self._terminale(COMANDO_LSFG))
        self.immagini.add_suffix(apri)
        self.tue.add(self.immagini)

        self.anti = Adw.PreferencesGroup(title="Anti-cheat")
        self.anti_riga = riga("Easy Anti-Cheat per Linux", "Serve a Fortnite e agli altri giochi con la versione 2. Il controllo chiede la password.")
        self.anti_bottone = Gtk.Button(label="Controlla", valign=Gtk.Align.CENTER, width_request=96)
        self.anti_bottone.connect("clicked", lambda _b: self._anticheat(False))
        self.anti_riga.add_suffix(self.anti_bottone)
        self.anti.add(self.anti_riga)
        self.anti_righe = []

        self.set_child(pagina(testa, self.gia, self.tue, self.anti).get_child())
        self.connect("map", lambda *_: self.guarda())

    def _interruttore(self, titolo, testo, cambia):
        voce = Adw.SwitchRow(title=titolo, subtitle=testo)
        voce.connect("notify::active", lambda v, _p: self.muto or cambia(v.get_active()))
        self.tue.add(voce)
        return voce

    def ecco_la_scheda(self, scheda):
        self.scheda = scheda
        self.guarda()

    def guarda(self):
        in_disparte(lambda: {"core": sistema.core_vcache(), "gia": sistema.gia_attive(), "sched": sistema.scheduler_acceso(),
                             "dlss": sistema.ambiente_acceso("dlss"), "fsr4": sistema.ambiente_acceso("fsr4"),
                             "energia": profilo_energia()}, self._visto)

    def _visto(self, stato, _errore):
        if not stato:
            return
        self.muto = True
        core, vcache = stato["core"]
        for vecchia in self.righe_gia:
            self.gia.remove(vecchia)
        self.righe_gia = [riga(titolo, testo, "gc-fatto-symbolic" if c_e else "gc-attenzione-symbolic") for titolo, testo, c_e in stato["gia"]]
        if self.scheda and self.scheda["vera"]:
            self.righe_gia.insert(0, riga("Driver video", f"{self.scheda['nome']}, {self.scheda['driver']}", "gc-fatto-symbolic"))
        for nuova in self.righe_gia:
            self.gia.add(nuova)
        marca = self.scheda["marca"] if self.scheda else ""
        self.dlss.set_visible(marca == "nvidia")
        self.fsr4.set_visible(marca == "amd")
        self.dlss.set_active(stato["dlss"])
        self.fsr4.set_active(stato["fsr4"])
        self.vcache.set_visible(bool(core))
        self.vcache.set_subtitle(f"Su questo processore sono i core {core}.")
        self.vcache.set_active(vcache)
        self.sched.set_visible(stato["sched"] is not None and shutil.which("scxctl") is not None)
        self.sched.set_active(bool(stato["sched"]))
        self.energia.set_visible(stato["energia"] is not None)
        if stato["energia"] in PROFILI:
            self.energia.set_selected(PROFILI.index(stato["energia"]))
        self.muto = False

    def _energia(self, combo, _p):
        if not self.muto:
            in_disparte(lambda: imposta_energia(PROFILI[combo.get_selected()]), lambda _e, errore: self.guarda() if errore else None)

    def _con_password(self, chiave, titolo, lavoro, acceso):
        self.finestra.lavora(chiave, titolo, lambda c: lavoro(c, acceso), "Fatto", "Non è cambiato niente",
                             poi=lambda c: c.stato not in ("coda", "lavoro") and self.guarda())

    def _terminale(self, comando):
        sistema.subprocess.Popen(["konsole", "--hold", "-e", "bash", "-lc", comando], start_new_session=True)

    def _anticheat(self, prepara):
        self.anti_bottone.set_sensitive(False)
        self.anti_riga.set_subtitle("Controllo in corso")
        in_disparte(lambda: sistema.controlla_anticheat(prepara), lambda righe, errore: self._risposta_anticheat(righe, errore, prepara))

    def _risposta_anticheat(self, righe, errore, preparato):
        self.anti_bottone.set_sensitive(True)
        for vecchia in self.anti_righe:
            self.anti.remove(vecchia)
        self.anti_righe = []
        if errore:
            self.anti_riga.set_subtitle(errore[0])
            return
        mancano = [r for r in righe if r[0] == "FAIL"]
        for _esito, titolo, dove, dettaglio in mancano:
            rimedio = {"bios": "Si accende nel BIOS del PC.", "qui": "Lo sistema il pulsante Prepara."}.get(dove, dettaglio)
            voce = riga(titolo, rimedio, "gc-attenzione-symbolic")
            voce.set_tooltip_text(dettaglio)
            self.anti.add(voce)
            self.anti_righe.append(voce)
        secure_boot = not any(titolo == "Secure Boot acceso" for _e, titolo, _d, _x in mancano)
        if not mancano:
            self.anti_riga.set_subtitle("Questo PC è pronto.")
        elif preparato:
            self.anti_riga.set_subtitle("Impostazioni preparate. Riavvia il PC e controlla di nuovo.")
        else:
            self.anti_riga.set_subtitle("Manca una cosa." if len(mancano) == 1 else f"Mancano {len(mancano)} cose.")
        if any(d == "qui" for _e, _t, d, _x in mancano) and secure_boot and not preparato:
            prepara = Gtk.Button(label="Prepara", valign=Gtk.Align.CENTER, css_classes=["suggested-action"], width_request=96)
            prepara.connect("clicked", lambda _b: self._anticheat(True))
            voce = riga("Prepara questo PC", "Cambia le opzioni di avvio del kernel. Si torna indietro con ujust check-anticheat --unset-kargs.", coda=prepara)
            self.anti.add(voce)
            self.anti_righe.append(voce)


PROFILI = ("power-saver", "balanced", "performance")
ENERGIA = ("net.hadess.PowerProfiles", "/net/hadess/PowerProfiles", "org.freedesktop.DBus.Properties")


def profilo_energia():
    try:
        esito = Gio.bus_get_sync(Gio.BusType.SYSTEM).call_sync(*ENERGIA, "Get", GLib.Variant("(ss)", (ENERGIA[0], "ActiveProfile")),
                                                              GLib.VariantType("(v)"), Gio.DBusCallFlags.NONE, 5000)
        return esito.unpack()[0]
    except GLib.Error:
        return None


def imposta_energia(profilo):
    Gio.bus_get_sync(Gio.BusType.SYSTEM).call_sync(*ENERGIA, "Set", GLib.Variant("(ssv)", (ENERGIA[0], "ActiveProfile", GLib.Variant("s", profilo))),
                                                  None, Gio.DBusCallFlags.ALLOW_INTERACTIVE_AUTHORIZATION, 60000)


class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id=ID, flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
        self.finestra = None

    def do_startup(self):
        Adw.Application.do_startup(self)
        schermo = Gdk.Display.get_default()
        Gtk.IconTheme.get_for_display(schermo).add_search_path(str(CARTELLA / "icone"))
        stile = Gtk.CssProvider()
        stile.load_from_path(str(CARTELLA / "stile.css"))
        Gtk.StyleContext.add_provider_for_display(schermo, stile, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        for nome, tasti, fai in (("cerca", ["<Control>f"], lambda *_: self.finestra and self.finestra.cerca.grab_focus()),
                                 ("esci", ["<Control>q"], lambda *_: self.finestra and self.finestra.close())):
            azione = Gio.SimpleAction.new(nome, None)
            azione.connect("activate", fai)
            self.add_action(azione)
            self.set_accels_for_action(f"app.{nome}", tasti)

    def do_command_line(self, riga_di_comando):
        argomenti = riga_di_comando.get_arguments()[1:]
        if not self.finestra:
            self.finestra = Finestra(self)
        if len(argomenti) == 2 and argomenti[0] == "--sezione" and argomenti[1] in self.finestra.nomi:
            self.finestra.vai(argomenti[1])
        elif len(argomenti) == 2 and argomenti[0] in ("--gioco", "--prepara"):
            self.finestra.vai("guida")
            self.finestra.mostra_gioco(argomenti[1], subito=argomenti[0] == "--prepara")
        self.finestra.present()
        if len(argomenti) == 2 and argomenti[0] == "--cerca":
            # Dopo che la finestra è comparsa: appena si apre sceglie la prima sezione, e la scelta svuota la ricerca
            self.finestra.cerca.grab_focus()
            self.finestra.cerca.set_text(argomenti[1])
            self.finestra.cerca.set_position(-1)
        return 0


def main(argomenti):
    if len(argomenti) == 3 and argomenti[1] in ("--avvia", "--browser") and argomenti[2] in VOCI:
        # È quello che fa una voce del menu: si avvia il servizio senza aprire il Gaming Center
        try:
            (sistema.avvia_web if argomenti[1] == "--browser" else sistema.avvia)(VOCI[argomenti[2]])
            return 0
        except sistema.Problema as problema:
            sistema.subprocess.run(["notify-send", "-a", "Gaming Center", "-i", ID, VOCI[argomenti[2]].nome, str(problema)], check=False)
            return 1
    if argomenti[1:] == ["--aggiorna"]:
        sistema.aggiorna_da_soli()
        return 0
    GLib.set_prgname(ID)
    GLib.set_application_name("Gaming Center")
    return App().run(argomenti)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
