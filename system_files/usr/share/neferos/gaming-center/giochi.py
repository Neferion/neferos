"""La pagina della guida ai giochi, e la scheda che si apre su ognuno."""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk, Pango  # noqa: E402

import guida  # noqa: E402
import sistema  # noqa: E402
from catalogo import VOCI  # noqa: E402
from pezzi import Comando, Griglia, blocco, etichetta, in_disparte, pagina, pulsante, riga, testata  # noqa: E402

# Il simbolo e il colore di ogni giudizio: si riconoscono anche senza distinguere i colori
ASPETTO = {
    "bene": ("gc-fatto-symbolic", "bene"), "mano": ("gc-strumenti-symbolic", "mano"), "nuovo": ("gc-novita-symbolic", "mano"),
    "capricci": ("gc-attenzione-symbolic", "attento"), "solo": ("gc-attenzione-symbolic", "attento"), "online": ("gc-attenzione-symbolic", "attento"),
    "no": ("gc-no-symbolic", "male"), "blocco": ("gc-no-symbolic", "male"), "poche": ("gc-domanda-symbolic", "spento"),
}


class Gioco(Gtk.Button):
    """Un gioco in un elenco: nome, giudizio in tre parole, e un clic per il resto."""

    def __init__(self, finestra, chiave, nome=""):
        self.chiave = chiave
        voce = finestra.guida.voce(chiave, nome)
        consiglio = guida.consiglio(voce, finestra.guida, finestra.marca())
        simbolo, classe = ASPETTO[consiglio.stato]
        dentro = Gtk.Box(spacing=12)
        dentro.append(Gtk.Image(icon_name=simbolo, css_classes=[classe]))
        testi = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, valign=Gtk.Align.CENTER)
        una_riga = {"wrap": False, "ellipsize": Pango.EllipsizeMode.END, "max_width_chars": 22}
        testi.append(etichetta(nome or voce["t"], "nome", **una_riga))
        testi.append(etichetta(consiglio.breve, "testo", **una_riga))
        dentro.append(testi)
        super().__init__(child=dentro, css_classes=["scheda", "gioco"], width_request=236, tooltip_text=nome or voce["t"])
        self.connect("clicked", lambda _b: finestra.mostra_gioco(chiave, nome))


class PaginaGuida(Gtk.Box):
    """I giochi di questo PC, quelli online più cercati, e per tutti gli altri la ricerca in alto."""

    def __init__(self, finestra):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.finestra = finestra
        self.miei = Griglia(3)
        self.miei_vuoto = etichetta("Quando installi un gioco su Steam compare qui, con quello che gli serve per partire.", "dim-label")
        self.blocco_miei = blocco("I tuoi giochi di Steam", self.miei, self.miei_vuoto)
        self.evidenza = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=26)
        self.fonti = etichetta("", "piccolo")
        self.attesa = Adw.StatusPage(icon_name="gc-guida-symbolic", title="Preparo la guida", vexpand=True)
        self.pronta = pagina(testata("Guida ai giochi", "Cosa impostare per farli partire. Se un gioco non è qui sotto, scrivi il nome nella ricerca in alto."),
                             self.blocco_miei, self.evidenza, self.fonti)
        self.append(self.attesa)
        self.append(self.pronta)
        self.pronta.set_visible(False)
        self.connect("map", lambda *_: finestra.guarda_i_giochi())

    def arrivata(self):
        """La guida è stata letta, oppure non c'è modo di averla."""
        letta = self.finestra.guida
        self.attesa.set_visible(letta is None)
        self.pronta.set_visible(letta is not None)
        if letta is None:
            self.attesa.set_title("La guida non è ancora qui")
            self.attesa.set_description("Si scarica da sola la prima volta. Controlla la connessione e riprova.")
            self.attesa.set_child(pulsante("Riprova", self.finestra.prepara_la_guida, True, halign=Gtk.Align.CENTER))
            return
        while vecchio := self.evidenza.get_first_child():
            self.evidenza.remove(vecchio)
        for titolo, chiavi in letta.dati["evidenza"]:
            griglia = Griglia(3)
            griglia.riempi([Gioco(self.finestra, chiave) for chiave in chiavi])
            self.evidenza.append(blocco(titolo, griglia))
        quante, fino = letta.dati["segnalazioni"]
        self.fonti.set_label(
            f"Aggiornata il {guida.giorno(letta.dati['fatta'])}. Nasce da {quante:,} segnalazioni di ProtonDB, fino al {guida.giorno(fino)}, usate con licenza ODbL. "
            f"Anti-cheat da AreWeAntiCheatYet, correzioni da Valve e da GE-Proton. ProtonDB pubblica le sue una volta al mese, le altre fonti cambiano ogni giorno.".replace(",", ".", 1))

    def questi_sono(self, installati):
        """Aggiorna i giochi di Steam presenti su questo PC."""
        self.miei.riempi([Gioco(self.finestra, numero, gioco.nome) for numero, gioco in sorted(installati.items(), key=lambda g: g[1].nome.lower())])
        self.miei.set_visible(bool(installati))
        self.miei_vuoto.set_visible(not installati)


class SchedaGioco(Adw.Dialog):
    """Tutto quello che serve sapere per giocarci: cosa scegliere, cosa copiare, cosa aspettarsi."""

    def __init__(self, finestra, chiave, nome=""):
        super().__init__(content_width=640)
        self.finestra, self.chiave = finestra, chiave
        voce = finestra.guida.voce(chiave, nome)
        self.c = guida.consiglio(voce, finestra.guida, finestra.marca())
        self.su_steam = chiave.isdigit()
        self.installato = chiave in finestra.di_steam
        nome = nome or voce["t"]
        self.set_title(nome)

        colonna = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24, margin_top=6, margin_bottom=30, margin_start=24, margin_end=24)
        if self.su_steam and (immagine := guida.copertina(chiave)):
            colonna.append(Gtk.Picture(file=None, paintable=_quadro(immagine), content_fit=Gtk.ContentFit.COVER, height_request=190,
                                       css_classes=["copertina"], overflow=Gtk.Overflow.HIDDEN))
        colonna.append(self._giudizio())
        if nota := voce.get("nota"):
            colonna.append(etichetta(nota, "nota"))
        if self.c.proton:
            colonna.append(self._proton())
        if self.c.opzioni:
            colonna.append(self._opzioni())
        if programmi := self._programmi(voce):
            colonna.append(programmi)
        if self.c.sapere:
            sapere = Adw.PreferencesGroup(title="Buono a sapersi")
            for titolo, testo, attento in self.c.sapere:
                sapere.add(riga(titolo, testo, "gc-attenzione-symbolic" if attento else "gc-fatto-symbolic", classe="attento" if attento else "spento"))
            colonna.append(sapere)
        if self.c.proton:
            colonna.append(self._se_non_parte())
        colonna.append(self._fonti(voce))

        vista = Adw.ToolbarView(content=Gtk.ScrolledWindow(child=colonna, hscrollbar_policy=Gtk.PolicyType.NEVER, propagate_natural_height=True))
        vista.add_top_bar(Adw.HeaderBar())
        self.set_child(vista)
        if self.su_steam:
            in_disparte(lambda: guida.voto_di_oggi(chiave), self._ecco_il_voto)

    def _giudizio(self):
        simbolo, classe = ASPETTO[self.c.stato]
        scatola = Gtk.Box(spacing=16)
        scatola.append(Gtk.Image(icon_name=simbolo, pixel_size=26, css_classes=["bollo", classe], valign=Gtk.Align.START))
        testi = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, valign=Gtk.Align.CENTER)
        testi.append(etichetta(self.c.titolo, "titolo-scheda"))
        if self.c.testo:
            testi.append(etichetta(self.c.testo, "dim-label"))
        self.voto = etichetta("", "dim-label", visible=False)
        testi.append(self.voto)
        scatola.append(testi)
        return scatola

    def _ecco_il_voto(self, voto, _errore):
        if voto:
            self.voto.set_label(f"Voto di oggi su ProtonDB: {voto[0]}, da {voto[1]:,} segnalazioni.".replace(",", ".", 1) if voto[1] else f"Voto di oggi su ProtonDB: {voto[0]}.")
            self.voto.set_visible(True)

    def _apri_in_steam(self, cosa="gameproperties"):
        sistema._apri("steam", f"steam://{cosa}/{self.chiave}", self.finestra.gettone())

    def _proton(self):
        quale, titolo, testo = self.c.proton
        gruppo = Adw.PreferencesGroup(title="Quale Proton")
        da_scegliere = quale not in ("valve", "linux") or titolo == "Usa Proton"
        voce = riga(titolo, testo, "gc-proton-symbolic", classe="mano" if da_scegliere else "spento")
        if quale == "ge" and not self.finestra.ha_ge:
            voce.add_suffix(pulsante("Installa", lambda: (self.close(), self.finestra.installa_ge()), True))
        elif quale == "dw":
            pronto = "protonplus" in self.finestra.presenti
            voce.add_suffix(pulsante("ProtonPlus", lambda: (self.close(), (self.finestra.avvia if pronto else self.finestra.installa)(VOCI["protonplus"]))))
        elif da_scegliere and self.installato:
            voce.add_suffix(pulsante("Proprietà", self._apri_in_steam))
        gruppo.add(voce)
        return gruppo

    def _opzioni(self):
        serve = self.c.stato != "bene"
        gruppo = Adw.PreferencesGroup(
            title="Opzioni di avvio" if serve else "Opzioni di avvio, solo se servono",
            description="Accendi quello che ti serve, copia la riga e incollala in Steam: tasto destro sul gioco, Proprietà, Opzioni di avvio.")
        comando, accese = Comando(self.finestra, "Copiato. Ora incollalo nelle opzioni di avvio del gioco."), []

        def componi(*_):
            scelte = [(dove, scritta) for dove, scritta, interruttore in accese if interruttore.get_active()]
            comando.componi([s for d, s in scelte if d == "prima"], [s for d, s in scelte if d == "dopo"])
            comando.set_visible(bool(scelte))

        for dove, scritta, titolo, testo, percento in self.c.opzioni:
            interruttore = Adw.SwitchRow(title=titolo, subtitle=testo + (f" Lo usa il {percento}%." if percento else ""), use_markup=False,
                                         active=serve and percento >= 25, tooltip_text=scritta)
            interruttore.connect("notify::active", componi)
            accese.append((dove, scritta, interruttore))
            gruppo.add(interruttore)
        gruppo.add(comando)
        componi()
        return gruppo

    def _programmi(self, voce):
        elenco, titolo, testo = voce.get("voci"), "Programmi per questo gioco", ""
        if self.c.stato == "blocco" and not elenco:
            elenco, titolo = ["geforcenow"], "Per giocarci lo stesso"
            testo = "Alcuni giochi bloccati qui girano in streaming, su un PC a distanza. Cerca se c'è anche questo."
        elif not self.su_steam and not elenco:
            elenco, testo = ["lutris"], "Non è su Steam. Prova a cercarlo in Lutris, che ha le installazioni guidate."
        if not elenco:
            return None
        griglia = Griglia(2)
        griglia.riempi([self.finestra.scheda(VOCI[i]) for i in elenco if i in VOCI])
        self.connect("closed", lambda *_: self.finestra.dimentica(griglia))
        return blocco(titolo, griglia, testo=testo)

    def _se_non_parte(self):
        prossimo = {"ge": "GE-Proton", "exp": "Proton Experimental"}[self.c.se_no]
        passi = [riga("Aspetta qualche minuto", "La prima volta prepara la grafica, e intanto sembra fermo."),
                 riga(f"Prova {prossimo}", guida.DOVE),
                 riga("Controlla i file del gioco", "In Steam: Proprietà, File installati, Verifica integrità.",
                      coda=pulsante("Verifica", lambda: self._apri_in_steam("validate")) if self.installato else None),
                 riga("Leggi cosa ha fatto chi ci gioca", "Le segnalazioni complete, quasi tutte in inglese.",
                      coda=pulsante("ProtonDB", lambda: self.finestra.apri_sito(f"https://www.protondb.com/app/{self.chiave}")))]
        apribile = Adw.ExpanderRow(title="Se non parte")
        for passo in passi:
            apribile.add_row(passo)
        gruppo = Adw.PreferencesGroup()
        gruppo.add(apribile)
        return gruppo

    def _fonti(self, voce):
        dati = self.finestra.guida.dati
        testo = f"Segnalazioni di ProtonDB fino al {guida.giorno(dati['segnalazioni'][1])}. Anti-cheat e correzioni al {guida.giorno(dati['fatta'])}." if "g" in voce \
            else f"Dall'elenco degli anti-cheat, aggiornato al {guida.giorno(dati['fatta'])}." if "a" in voce else ""
        return etichetta(testo, "piccolo", visible=bool(testo))


def _quadro(file):
    try:
        return Gdk.Texture.new_from_filename(str(file))
    except GLib.Error:
        return None
