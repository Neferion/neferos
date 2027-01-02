"""La pagina della guida ai giochi, e la scheda che si apre su ognuno."""

import time

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk, Pango  # noqa: E402

import guida  # noqa: E402
import prepara  # noqa: E402
import sistema  # noqa: E402
from catalogo import VOCI  # noqa: E402
from lingua import decimale, dico, migliaia  # noqa: E402
from pezzi import Comando, Griglia, blocco, etichetta, in_disparte, pagina, pulsante, riga, testata  # noqa: E402

# Il simbolo e il colore di ogni giudizio: si riconoscono anche senza distinguere i colori
ASPETTO = {
    "bene": ("gc-fatto-symbolic", "bene"), "mano": ("gc-strumenti-symbolic", "mano"), "nuovo": ("gc-novita-symbolic", "mano"),
    "capricci": ("gc-attenzione-symbolic", "attento"), "solo": ("gc-attenzione-symbolic", "attento"), "online": ("gc-attenzione-symbolic", "attento"),
    "no": ("gc-no-symbolic", "male"), "blocco": ("gc-no-symbolic", "male"), "poche": ("gc-domanda-symbolic", "spento"), "quasi": ("gc-fatto-symbolic", "mano"),
}


def aspetto(c):
    return ASPETTO["quasi" if c.stato == "mano" and not c.serve else c.stato]


class Gioco(Gtk.Button):
    """Un gioco in un elenco: nome, giudizio in tre parole, e un clic per il resto."""

    def __init__(self, finestra, chiave, nome=""):
        self.chiave = chiave
        voce = finestra.guida.voce(chiave, nome)
        consiglio = guida.consiglio(voce, finestra.guida, finestra.marca())
        # Quello che gli serviva in Steam c'è già: resta solo da giocarci
        pronto = chiave in finestra.a_posto and consiglio.stato in ("mano", "nuovo")
        simbolo, classe = ASPETTO["bene"] if pronto else aspetto(consiglio)
        dentro = Gtk.Box(spacing=12)
        dentro.append(Gtk.Image(icon_name=simbolo, css_classes=[classe]))
        testi = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, valign=Gtk.Align.CENTER)
        una_riga = {"wrap": False, "ellipsize": Pango.EllipsizeMode.END, "max_width_chars": 22}
        testi.append(etichetta(nome or voce["t"], "nome", **una_riga))
        testi.append(etichetta(dico("Pronto") if pronto else consiglio.breve, "testo", **una_riga))
        dentro.append(testi)
        super().__init__(child=dentro, css_classes=["scheda", "gioco"], width_request=236, tooltip_text=nome or voce["t"])
        self.connect("clicked", lambda _b: finestra.mostra_gioco(chiave, nome))


class Azione(Adw.ActionRow):
    """Una riga con un pulsante, che durante il lavoro diventa la barra di avanzamento."""

    def __init__(self):
        super().__init__(use_markup=False)
        self.simbolo = Gtk.Image()
        self.barra = Gtk.ProgressBar(visible=False, valign=Gtk.Align.CENTER, width_request=110)
        self.bottone = Gtk.Button(valign=Gtk.Align.CENTER, width_request=96)
        self.bottone.connect("clicked", lambda _b: self.fai())
        self.add_prefix(self.simbolo)
        self.add_suffix(self.barra)
        self.add_suffix(self.bottone)

    def dici(self, come, titolo, testo, scritta="", fai=None):
        simbolo, classe = ASPETTO[come]
        self.simbolo.set_from_icon_name(simbolo)
        self.simbolo.set_css_classes([classe])
        self.set_title(titolo)
        self.set_subtitle(testo)
        self.barra.set_visible(False)
        self.bottone.set_visible(bool(scritta))
        self.bottone.set_label(scritta)
        self.bottone.set_css_classes(["suggested-action"])
        self.fai = fai

    def avanza(self, compito):
        self.dici("mano", compito.titolo, compito.testo, dico("Annulla"), compito.annulla.cancel)
        self.bottone.set_css_classes([])
        self.barra.set_visible(True)
        if compito.frazione is None:
            self.barra.pulse()
        else:
            self.barra.set_fraction(compito.frazione)


class PaginaGuida(Gtk.Box):
    """I giochi di questo PC, quelli online più cercati, e per tutti gli altri la ricerca in alto."""

    def __init__(self, finestra):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.finestra = finestra
        self.da_fare = Azione()
        self.da_solo = Adw.SwitchRow(title=dico("Prepara da solo i giochi nuovi"), active=prepara.DA_SOLO.exists(),
                                     subtitle=dico("Lo fa quando Steam è chiuso. Non tocca quelli che hai già aperto, né quello che hai scelto tu."))
        self.da_solo.connect("notify::active", lambda i, _p: finestra.da_solo(i.get_active()))
        aiuto = Adw.PreferencesGroup()
        aiuto.add(self.da_fare)
        aiuto.add(self.da_solo)
        self.miei = Griglia(3)
        self.miei_vuoto = etichetta(dico("Quando installi un gioco su Steam compare qui, con quello che gli serve per partire."), "dim-label")
        self.blocco_miei = blocco(dico("I tuoi giochi di Steam"), aiuto, self.miei, self.miei_vuoto)
        self.evidenza = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=26)
        self.fonti = etichetta("", "piccolo")
        self.attesa = Adw.StatusPage(icon_name="gc-guida-symbolic", title=dico("Preparo la guida"), vexpand=True)
        self.pronta = pagina(testata(dico("Guida ai giochi"), dico("Cosa impostare per farli partire. Se un gioco non è qui sotto, scrivi il nome nella ricerca in alto.")),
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
            self.attesa.set_title(dico("La guida non è ancora qui"))
            self.attesa.set_description(dico("Si scarica da sola la prima volta. Controlla la connessione e riprova."))
            self.attesa.set_child(pulsante(dico("Riprova"), self.finestra.prepara_la_guida, True, halign=Gtk.Align.CENTER))
            return
        while vecchio := self.evidenza.get_first_child():
            self.evidenza.remove(vecchio)
        self.griglie = [(Griglia(3), titolo, chiavi) for titolo, chiavi in letta.dati["evidenza"]]
        for griglia, titolo, _chiavi in self.griglie:
            self.evidenza.append(blocco(dico(titolo), griglia))
        quante, fino = letta.dati["segnalazioni"]
        self.fonti.set_label(
            dico("Aggiornata il {0}. Nasce da {1} segnalazioni di ProtonDB, fino al {2}, usate con licenza ODbL. "
                 "Anti-cheat da AreWeAntiCheatYet, correzioni da Valve e da GE-Proton. ProtonDB pubblica le sue una volta al mese, le altre fonti cambiano ogni giorno.",
                 guida.giorno(letta.dati["fatta"]), migliaia(quante), guida.giorno(fino)))

    def aggiorna(self):
        """Riscrive gli elenchi: i giochi di Steam presenti su questo PC, quelli online, e se ce n'è qualcuno da preparare."""
        giochi = self.finestra.di_steam
        self.miei.riempi([Gioco(self.finestra, numero, gioco.nome) for numero, gioco in sorted(giochi.items(), key=lambda g: g[1].nome.lower())])
        self.miei.set_visible(bool(giochi))
        self.miei_vuoto.set_visible(not giochi)
        for griglia, _titolo, chiavi in self.griglie:
            griglia.riempi([Gioco(self.finestra, chiave) for chiave in chiavi])
        self.avanza()

    def avanza(self):
        lavori = self.finestra.da_preparare
        self.da_fare.set_visible(bool(lavori))
        if not lavori:
            return
        if compito := self.finestra.al_lavoro_su(*lavori):
            self.da_fare.avanza(compito)
            return
        nomi = sorted((lavoro.nome for lavoro in lavori.values()), key=str.lower)
        testo = ", ".join(nomi[:3]) + (dico(" e altri {0}", len(nomi) - 3) if len(nomi) > 4 else dico(" e {0}", nomi[3]) if len(nomi) == 4 else "")
        self.da_fare.dici("mano", dico("Un gioco da preparare") if len(nomi) == 1 else dico("{0} giochi da preparare", len(nomi)), testo, dico("Prepara"), lambda: self.finestra.prepara(lavori))


class SchedaGioco(Adw.Dialog):
    """Tutto quello che serve sapere per giocarci: cosa scegliere, cosa aspettarsi, e il pulsante che lo imposta in Steam."""

    def __init__(self, finestra, chiave, nome=""):
        super().__init__(content_width=640)
        self.finestra, self.chiave = finestra, chiave
        self.nome = nome or finestra.guida.voce(chiave)["t"]
        self.su_steam = chiave.isdigit()
        self.voto = self.programmi = None
        self.set_title(self.nome)
        self.connect("closed", lambda *_: self.dimentica())
        self.pagina = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, propagate_natural_height=True)
        vista = Adw.ToolbarView(content=self.pagina)
        vista.add_top_bar(Adw.HeaderBar())
        self.set_child(vista)
        self.riempi()
        if self.su_steam:
            in_disparte(lambda: guida.voto_di_oggi(chiave), self._ecco_il_voto)

    def dimentica(self):
        if self.programmi:
            self.finestra.dimentica(self.programmi)

    def riempi(self):
        """Scrive la scheda, o la riscrive quando in Steam è cambiato qualcosa."""
        self.dimentica()
        voce = self.finestra.guida.voce(self.chiave, self.nome)
        self.c = guida.consiglio(voce, self.finestra.guida, self.finestra.marca())
        self.gioco = self.finestra.di_steam.get(self.chiave)  # None se su questo PC non c'è
        self.accese = []
        colonna = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24, margin_top=6, margin_bottom=30, margin_start=24, margin_end=24)
        if self.su_steam and (immagine := guida.copertina(self.chiave)):
            colonna.append(Gtk.Picture(file=None, paintable=_quadro(immagine), content_fit=Gtk.ContentFit.COVER, height_request=190,
                                       css_classes=["copertina"], overflow=Gtk.Overflow.HIDDEN))
        colonna.append(self._giudizio())
        if nota := voce.get("nota"):
            colonna.append(etichetta(dico(nota), "nota"))
        self.azione = None
        if self.gioco:
            gruppo = Adw.PreferencesGroup()
            if self.c.proton:
                self.azione = Azione()
                gruppo.add(self.azione)
            gruppo.add(self._su_questo_pc())
            colonna.append(gruppo)
        if self.c.proton:
            colonna.append(self._proton())
        if self.c.opzioni:
            colonna.append(self._opzioni())
        if programmi := self._programmi(voce):
            colonna.append(programmi)
        if self.c.sapere:
            sapere = Adw.PreferencesGroup(title=dico("Buono a sapersi"))
            for titolo, testo, attento in self.c.sapere:
                sapere.add(riga(titolo, testo, "gc-attenzione-symbolic" if attento else "gc-fatto-symbolic", classe="attento" if attento else "spento"))
            colonna.append(sapere)
        if self.c.proton:
            colonna.append(self._se_non_parte())
        colonna.append(self._fonti(voce))
        self.avanza()
        self.pagina.set_child(colonna)

    def _giudizio(self):
        simbolo, classe = aspetto(self.c)
        scatola = Gtk.Box(spacing=16)
        scatola.append(Gtk.Image(icon_name=simbolo, pixel_size=26, css_classes=["bollo", classe], valign=Gtk.Align.START))
        testi = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, valign=Gtk.Align.CENTER)
        testi.append(etichetta(self.c.titolo, "titolo-scheda"))
        if self.c.testo:
            testi.append(etichetta(self.c.testo, "dim-label"))
        self.voto_riga = etichetta("", "dim-label", visible=False)
        testi.append(self.voto_riga)
        scatola.append(testi)
        self._ecco_il_voto(self.voto, None)
        return scatola

    def _ecco_il_voto(self, voto, _errore):
        self.voto = voto
        if voto:
            self.voto_riga.set_label(dico("Voto di oggi su ProtonDB: {0}, da {1} segnalazioni.", voto[0], migliaia(voto[1])) if voto[1] else
                                     dico("Voto di oggi su ProtonDB: {0}.", voto[0]))
            self.voto_riga.set_visible(True)

    def _su_questo_pc(self):
        """Quanto ci hai giocato e quanto spazio prende. Le ore le dice Steam, e sono quelle di chi ci è entrato per ultimo."""
        minuti, g, frasi = self.finestra.scelte.minuti.get(self.chiave, 0), self.gioco, []
        if minuti:
            frasi.append(dico("Ci hai giocato {0} ore.", migliaia(round(minuti / 60))) if minuti >= 90 else dico("Ci hai giocato {0} min.", minuti))
        elif not g.giocato:
            frasi.append(dico("Non l'hai ancora aperto."))
        if g.ultima:
            frasi.append(dico("L'ultima volta il {0}.", guida.giorno(time.strftime("%Y-%m-%d", time.localtime(g.ultima)))))
        if g.spazio:
            frasi.append(dico("Occupa {0} GB.", decimale(g.spazio / 1e9, 0 if g.spazio > 1e10 else 1)))
        return riga(dico("Su questo PC"), " ".join(frasi), "gc-emulatori-symbolic", coda=pulsante(dico("Disinstalla"), lambda: self._apri_in_steam("uninstall")))

    def _apri_in_steam(self, cosa):
        sistema._apri("steam", f"steam://{cosa}/{self.chiave}", self.finestra.gettone())

    # --- Prepararlo ---

    def _lavoro(self):
        """Cosa cambierebbe in Steam premendo il pulsante adesso."""
        f = self.finestra
        accese = [(dove, scritta, interruttore.get_active()) for dove, scritta, interruttore in self.accese]
        return prepara.Lavoro(self.nome, prepara.proton_da_mettere(self.chiave, self.c, f.guida, f.scelte, f.gia),
                              tuple((d, s) for d, s, si in accese if si), tuple((d, s) for d, s, si in accese if not si))

    def avanza(self, *_):
        """Riscrive la riga del pulsante: da preparare, al lavoro, oppure pronto."""
        if not self.azione:
            return
        if compito := self.finestra.al_lavoro_su(self.chiave):
            self.azione.avanza(compito)
            return
        lavoro, ora = self._lavoro(), self.finestra.scelte.proton.get(self.chiave, "")
        riga_ora = self.finestra.scelte.opzioni.get(self.chiave, "")
        nuove = sum(not prepara.accesa(riga_ora, *o) for o in lavoro.metti)
        in_meno = sum(prepara.accesa(riga_ora, *o) for o in lavoro.togli)
        if lavoro.proton is not None or nuove or in_meno:
            self.azione.dici("mano", dico("Da preparare"), self._cosa_faccio(lavoro, ora, nuove, in_meno), dico("Prepara"), lambda: self.finestra.prepara({self.chiave: lavoro}))
        elif self.c.proton[0] == "dw" and prepara.consigliato(self.c, self.finestra.guida) is None:
            self.azione.dici("mano", dico("Manca DW-Proton"), dico("Installalo con ProtonPlus, poi torna qui."), "ProtonPlus", self._protonplus)
        else:
            promosso = self.c.stato not in ("no", "capricci", "poche")
            testo = dico("Quando finisce di scaricarsi puoi giocare.") if self.gioco.arriva else \
                dico("In Steam c'è già {0}.", prepara.per_le_persone(ora)) if ora else dico("In Steam c'è già quello che serve.") if lavoro.metti else dico("Steam fa tutto da solo.")
            self.azione.dici("bene" if promosso else "poche", dico("Pronto") if promosso else dico("Niente da impostare"), testo,
                             "" if self.gioco.arriva else dico("Gioca") if promosso else dico("Prova"), lambda: self._apri_in_steam("rungameid"))

    def _cosa_faccio(self, lavoro, ora, nuove, in_meno):
        def quante(n):
            return dico("un'opzione di avvio") if n == 1 else dico("{0} opzioni di avvio", n)

        cambia = lavoro.proton is not None and lavoro.proton != ora
        metto = ([prepara.per_le_persone(lavoro.proton) if lavoro.proton else dico("il Proton di Steam")] if cambia else []) + ([quante(nuove)] if nuove else [])
        frasi = [dico("Metto {0}.", dico(" e ").join(metto))] if metto else []
        if in_meno:
            frasi.append(dico("Tolgo {0}.", quante(in_meno)))
        if ora and cambia:
            frasi.append(dico("Adesso c'è {0}.", prepara.per_le_persone(ora)))
        if lavoro.proton == prepara.GE and not self.finestra.nostro_ge:
            frasi.append(dico("Prima scarico GE-Proton, 600 MB."))
        if lavoro.proton and self.c.forza and not self.gioco.arriva:
            frasi.append(dico("Steam scaricherà la versione per Windows."))
        return " ".join(frasi)

    def _protonplus(self):
        self.close()
        pronto = "protonplus" in self.finestra.presenti
        (self.finestra.avvia if pronto else self.finestra.installa)(VOCI["protonplus"])

    # --- I dettagli ---

    def _proton(self):
        quale, titolo, testo = self.c.proton
        gruppo = Adw.PreferencesGroup(title=dico("Quale Proton"))
        da_scegliere = quale not in ("valve", "linux") or self.c.forza
        if da_scegliere and not self.gioco:
            testo = f"{testo} {guida.DOVE}".strip()
        voce = riga(titolo, testo, "gc-proton-symbolic", classe="mano" if da_scegliere else "spento")
        # Se il gioco è su questo PC ci pensa il pulsante qui sopra
        if not self.gioco and quale == "ge" and not self.finestra.ha_ge:
            voce.add_suffix(pulsante(dico("Installa"), lambda: (self.close(), self.finestra.installa_ge()), True))
        elif not self.gioco and quale == "dw":
            voce.add_suffix(pulsante("ProtonPlus", self._protonplus))
        gruppo.add(voce)
        return gruppo

    def _opzioni(self):
        serve = self.c.stato != "bene"
        come = dico("Accendi quelle che ti servono, poi premi Prepara.") if self.gioco else \
            dico("Accendi quello che ti serve, copia la riga e incollala in Steam: tasto destro sul gioco, Proprietà, Opzioni di avvio.")
        gruppo = Adw.PreferencesGroup(title=dico("Opzioni di avvio") if serve else dico("Opzioni di avvio, solo se servono"), description=come)
        comando = Comando(self.finestra, dico("Copiato. Ora incollalo nelle opzioni di avvio del gioco."))
        riga_ora, necessarie = self.finestra.scelte.opzioni.get(self.chiave, ""), guida.necessarie(self.c)

        def cambiato(*_):
            scelte = [(dove, scritta) for dove, scritta, interruttore in self.accese if interruttore.get_active()]
            comando.componi([s for d, s in scelte if d == "prima"], [s for d, s in scelte if d == "dopo"])
            comando.set_visible(bool(scelte) and not self.gioco)
            self.avanza()

        for dove, scritta, titolo, testo, percento in self.c.opzioni:
            # Se il gioco ha già una riga sua si parte da quella, altrimenti da quello che usano quasi tutti
            accesa = prepara.accesa(riga_ora, dove, scritta) if riga_ora else (dove, scritta) in necessarie
            interruttore = Adw.SwitchRow(title=titolo, subtitle=testo + (dico(" Lo usa il {0}%.", percento) if percento else ""), use_markup=False,
                                         active=accesa, tooltip_text=scritta)
            interruttore.connect("notify::active", cambiato)
            self.accese.append((dove, scritta, interruttore))
            gruppo.add(interruttore)
        gruppo.add(comando)
        cambiato()
        return gruppo

    def _programmi(self, voce):
        elenco, titolo, testo = voce.get("voci"), dico("Programmi per questo gioco"), ""
        if self.c.stato == "blocco" and not elenco:
            elenco, titolo = ["geforcenow"], dico("Per giocarci lo stesso")
            testo = dico("Alcuni giochi bloccati qui girano in streaming, su un PC a distanza. Cerca se c'è anche questo.")
        elif not self.su_steam and not elenco:
            elenco, testo = ["lutris"], dico("Non è su Steam. Prova a cercarlo in Lutris, che ha le installazioni guidate.")
        if not elenco:
            return None
        self.programmi = Griglia(2)
        self.programmi.riempi([self.finestra.scheda(VOCI[i]) for i in elenco if i in VOCI])
        return blocco(titolo, self.programmi, testo=testo)

    def _se_non_parte(self):
        f, altro = self.finestra, {"ge": prepara.GE, "exp": "proton_experimental"}[self.c.se_no]
        nome = prepara.per_le_persone(altro)
        apribile = Adw.ExpanderRow(title=dico("Se non parte"))
        apribile.add_row(riga(dico("Aspetta qualche minuto"), dico("La prima volta prepara la grafica, e intanto sembra fermo.")))
        if not self.gioco:
            apribile.add_row(riga(dico("Prova {0}", nome), guida.DOVE))
        elif f.scelte.proton.get(self.chiave) != altro:
            apribile.add_row(riga(dico("Prova {0}", nome), dico("Lo imposto io in Steam. Se va peggio si torna indietro."),
                                  coda=pulsante(dico("Prova"), lambda: f.prepara({self.chiave: prepara.Lavoro(self.nome, altro, prova=True)}))))
        if prepara.si_torna_indietro(f.gia.get(self.chiave, {}), f.scelte.account):
            apribile.add_row(riga(dico("Rimetti com'era"), dico("Tolgo da Steam quello che ho impostato io per questo gioco."),
                                  coda=pulsante(dico("Rimetti"), lambda: f.rimetti(self.chiave, self.nome))))
        apribile.add_row(riga(dico("Controlla i file del gioco"), dico("In Steam: Proprietà, File installati, Verifica integrità."),
                              coda=pulsante(dico("Verifica"), lambda: self._apri_in_steam("validate")) if self.gioco else None))
        apribile.add_row(riga(dico("Leggi cosa ha fatto chi ci gioca"), dico("Le segnalazioni complete, quasi tutte in inglese."),
                              coda=pulsante("ProtonDB", lambda: f.apri_sito(f"https://www.protondb.com/app/{self.chiave}"))))
        gruppo = Adw.PreferencesGroup()
        gruppo.add(apribile)
        return gruppo

    def _fonti(self, voce):
        dati = self.finestra.guida.dati
        testo = dico("Segnalazioni di ProtonDB fino al {0}. Anti-cheat e correzioni al {1}.", guida.giorno(dati['segnalazioni'][1]), guida.giorno(dati['fatta'])) if "g" in voce \
            else dico("Dall'elenco degli anti-cheat, aggiornato al {0}.", guida.giorno(dati['fatta'])) if "a" in voce else ""
        return etichetta(testo, "piccolo", visible=bool(testo))


def _quadro(file):
    try:
        return Gdk.Texture.new_from_filename(str(file))
    except GLib.Error:
        return None
