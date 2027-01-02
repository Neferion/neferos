"""Gli aggiornamenti, nella nostra finestra. A farli è uupd di Bazzite, lo stesso che parte da solo ogni giorno: qui si fa partire, si
ascolta quello che scrive nel registro e lo si racconta. Va avanti per conto suo: la finestra si può chiudere, e chi la riapre lo
ritrova a quel punto."""

import json
import math
import re
import subprocess
import threading
import time
from pathlib import Path

from gi.repository import Adw, Gio, GLib, Graphene, Gsk, Gtk

import pc
import sistema
from lingua import decimale, dico
from pezzi import etichetta, in_disparte, pulsante, riga

A_MANO, DA_SOLO = "uupd-manual.service", "uupd.service"
AIUTANTE = "/usr/libexec/neferos-aggiornamenti"
SYSTEMD, GESTORE, UNITA = "org.freedesktop.systemd1", "/org/freedesktop/systemd1", "org.freedesktop.systemd1.Unit"
# I pezzi di cui si occupa uupd, nell'ordine in cui li fa. I primi due ci sono sempre, gli altri solo per chi li usa
PEZZI = {
    "system": ("NeferOS", dico("Il sistema, con i driver e il desktop.")),
    "brew": (dico("Programmi da terminale"), dico("Quelli presi con Homebrew.")),
    "flatpak": (dico("Programmi"), dico("Quelli presi da Bazaar e dal Gaming Center.")),
    "distrobox": (dico("Contenitori"), dico("Quelli fatti con Distrobox.")),
    "firmware": (dico("Firmware"), dico("Quello dei componenti del PC.")),
}
SEMPRE = ("system", "flatpak")
# Quando il deposito delle immagini sbaglia una risposta, un momento dopo quella giusta arriva
INCIAMPO = re.compile(r"blob unknown|manifest unknown|unexpected (EOF|end of file)|connection reset|50[0234] |bad gateway|too many requests|toomanyrequests", re.I)
RIPROVE, PAUSA = 2, 20
# Lo tocca systemd quando un giro di uupd arriva in fondo senza errori, e l'installatore quando ha messo l'ultima versione. Lo può leggere
# chiunque, mentre il registro lo legge solo chi amministra il PC
CONTROLLATO = Path("/var/lib/neferos/controllato")
# Dopo quanti secondi non si può più dire che NeferOS è aggiornato
FRESCO = 2 * 24 * 3600


class Racconto:
    """Quello che si capisce dalle righe di uupd, una dopo l'altra."""

    def __init__(self):
        self.pezzo, self.fase = "", ""  # che cosa sta facendo, e a che punto: cerca, scarica, prepara
        self.fatti, self.guasti = set(), {}
        self.arrivati, self.tutti = 0, 0  # i byte della versione nuova
        self.finito = None  # vero se è andata bene, falso se no

    def leggi(self, testo):
        """Vero se la riga ha cambiato qualcosa."""
        try:
            cosa = json.loads(testo)
        except ValueError:
            return False
        if not isinstance(cosa, dict):
            return False
        prima = self.com_e()
        messaggio, pezzo, stato = str(cosa.get("msg", "")), str(cosa.get("module", "")), cosa.get("status")
        if messaggio == "Updating" and pezzo in PEZZI:
            if pezzo != self.pezzo:
                self.pezzo, self.fase = pezzo, "cerca"
            if pezzo == "system":
                self.fase = {"Downloading": "scarica", "Importing": "prepara", "Deploying": "prepara"}.get(cosa.get("description"), self.fase)
        elif messaggio == "Command output":
            self.da_bootc(cosa.get("output"))
        elif messaggio == "module_fail" and pezzo:
            self.guasti[pezzo] = "\n".join(filter(None, (self.guasti.get(pezzo), str(cosa.get("output", "")).strip())))
            self.fatti.discard(pezzo)
        elif stato == "finished" and pezzo in PEZZI:
            if cosa.get("exit_code"):
                self.guasti.setdefault(pezzo, "")
            else:
                self.fatti.add(pezzo)
        elif messaggio == "Updates Completed Successfully":
            self.finito = True
        elif messaggio == "Updates finished with errors!":
            self.finito = False
        return self.com_e() != prima

    def da_bootc(self, testo):
        """bootc dice quanti byte ha preso e quanti sono in tutto, senza contare quelli che c'erano già."""
        try:
            passo = json.loads(testo)
            if passo.get("type") == "ProgressBytes" and passo.get("task") == "pulling" and passo["bytesTotal"] > 0:
                self.tutti = int(passo["bytesTotal"])
                self.arrivati = min(int(passo["bytes"]), self.tutti)
        except (ValueError, KeyError, TypeError, AttributeError):
            pass

    def com_e(self):
        return self.pezzo, self.fase, self.arrivati, self.tutti, len(self.fatti), len(self.guasti), self.finito


class Ascolto:
    """Sa se un aggiornamento è in corso, lo fa partire e lo segue. A ogni cambiamento chiama cambia(), e alla fine finito(), nel filo della
    finestra."""

    def __init__(self, cambia, finito):
        self.cambia, self.finito, self.racconto, self.in_corso, self.andato = cambia, finito, Racconto(), "", None
        self.a_mano = False  # se quello in corso, o l'ultimo, l'ha chiesto la persona
        self.stati, self.riprove, self.attesa, self.voluto = {}, 0, 0, False
        self.rete, self.chiama = None, False
        self._chiama_systemd()

    # --- systemd: quando comincia e quando finisce ---

    def _chiama_systemd(self):
        if not self.chiama:
            self.chiama = True
            in_disparte(self._collega, self._collegato)

    def _collega(self):
        """Fuori dal filo della finestra: su un PC lento systemd può tardare a rispondere."""
        rete = Gio.bus_get_sync(Gio.BusType.SYSTEM)
        rete.call_sync(SYSTEMD, GESTORE, f"{SYSTEMD}.Manager", "Subscribe", None, None, Gio.DBusCallFlags.NONE, 10000)
        posti = {u: rete.call_sync(SYSTEMD, GESTORE, f"{SYSTEMD}.Manager", "LoadUnit", GLib.Variant("(s)", (u,)), None, Gio.DBusCallFlags.NONE, 10000).unpack()[0]
                 for u in (A_MANO, DA_SOLO)}
        return rete, posti, {u: self._com_e_messa(rete, posto) for u, posto in posti.items()}

    @staticmethod
    def _com_e_messa(rete, posto):
        return {nome: rete.call_sync(SYSTEMD, posto, "org.freedesktop.DBus.Properties", "Get", GLib.Variant("(ss)", (UNITA, nome)), None, Gio.DBusCallFlags.NONE, 10000).unpack()[0]
                for nome in ("ActiveState", "InvocationID")}

    def _collegato(self, esito, errore):
        self.chiama = False
        if not esito:
            # Senza systemd non si aggiorna niente. Se la persona l'aveva chiesto deve saperlo, altrimenti la finestra resta com'è
            if self.voluto:
                self._non_parte(errore[1] or errore[0])
            self.cambia()
            return
        self.rete, posti, self.stati = esito
        for unita, posto in posti.items():
            self.rete.signal_subscribe(SYSTEMD, "org.freedesktop.DBus.Properties", "PropertiesChanged", posto, UNITA, Gio.DBusSignalFlags.NONE,
                                       lambda _r, _c, _p, _i, _s, dati, u=unita: self._cambiata(u, dati.unpack()[1]))
        self._guarda()
        if self.voluto and not self.in_corso:
            self._parti()  # il pulsante è arrivato prima di systemd

    def _cambiata(self, unita, nuove):
        self.stati[unita].update({n: v for n, v in nuove.items() if n in ("ActiveState", "InvocationID")})
        self._guarda()

    def _guarda(self):
        adesso = next((u for u in (A_MANO, DA_SOLO) if self.stati[u]["ActiveState"] not in ("inactive", "failed")), "")
        if adesso and adesso != self.in_corso:
            self.in_corso, self.a_mano, self.andato, self.racconto = adesso, adesso == A_MANO, None, Racconto()
            self._segui(self.stati[adesso]["InvocationID"])
        elif not adesso and self.in_corso:
            self.in_corso = ""
        self.cambia()

    # --- Il registro: che cosa sta facendo ---

    def _segui(self, giro):
        """Le righe di questo giro, dalla prima. Se la persona non può leggere il registro non ne arriva nessuna, e si vede solo che è in corso."""
        numero, racconto, prima = "".join(f"{b:02x}" for b in giro), self.racconto, controllato()

        def leggi():
            try:
                registro = subprocess.Popen(["journalctl", "-f", "-n", "all", "-o", "cat", f"_SYSTEMD_INVOCATION_ID={numero}"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors="replace")
            except OSError:
                return
            threading.Thread(target=aspetta_la_fine, args=(registro,), daemon=True).start()
            for testo in registro.stdout:
                if racconto.leggi(testo):
                    GLib.idle_add(lambda: self.racconto is racconto and self.cambia() and False)
            registro.wait()
            while self.racconto is racconto and self.in_corso:  # chi non può leggere il registro arriva qui subito
                time.sleep(0.5)
            if racconto.finito is None:
                # Manca l'ultima riga: o non si poteva leggere, o il giro si è interrotto. Se è arrivato in fondo, systemd ha toccato il file
                racconto.finito = not racconto.guasti and controllato() != prima
            GLib.idle_add(lambda: self._finito(racconto) and False)

        def aspetta_la_fine(registro):
            """journalctl aspetta sempre altre righe: lo si ferma quando il giro è finito, dopo avergli lasciato leggere le ultime."""
            fermo = 0
            while registro.poll() is None and fermo < 3:
                time.sleep(0.5)
                fermo = 3 if racconto.finito is not None else fermo + 1 if self.racconto is not racconto or not self.in_corso else 0
            registro.terminate()

        threading.Thread(target=leggi, daemon=True).start()

    def _finito(self, racconto):
        if racconto is not self.racconto:
            return
        if racconto.finito is False and self.voluto and self.riprove < RIPROVE and INCIAMPO.search(racconto.guasti.get("system", "")):
            self.riprove += 1
            self.attesa = GLib.timeout_add_seconds(PAUSA, self._riprova)
        else:
            self.andato, self.voluto, self.riprove = racconto.finito, False, 0
            self.finito()
        self.cambia()

    def _riprova(self):
        self.attesa = 0
        self._parti()
        return GLib.SOURCE_REMOVE

    def comincia(self):
        self.voluto, self.a_mano, self.riprove, self.andato = True, True, 0, None
        self._parti()

    def _parti(self):
        def partito(rete, risposta):
            try:
                rete.call_finish(risposta)
            except GLib.Error as errore:
                self._non_parte(errore.message)
                self.cambia()

        if self.rete:
            self.rete.call(SYSTEMD, GESTORE, f"{SYSTEMD}.Manager", "StartUnit", GLib.Variant("(ss)", (A_MANO, "replace")), None, Gio.DBusCallFlags.NONE, 30000, None, partito)
        else:
            self._chiama_systemd()
        self.cambia()

    def _non_parte(self, perche):
        self.andato, self.voluto = False, False
        self.racconto = Racconto()
        self.racconto.guasti["system"] = perche
        self.finito()

    @property
    def occupato(self):
        return bool(self.in_corso or self.attesa or self.voluto)


def controllato():
    try:
        return CONTROLLATO.stat().st_mtime
    except OSError:
        return None


def ultimo_controllo():
    """Quando è andato bene l'ultimo, fatto a mano o da solo. Il file c'è dalla RC 2: prima lo sa solo il registro, se lo ricorda e se questa
    persona lo può leggere. None se non si sa."""
    if segnato := controllato():
        return segnato
    comando = ["journalctl", "-q", "-n", "1", "-r", "-o", "json", "--output-fields=__REALTIME_TIMESTAMP", "-u", A_MANO, "-u", DA_SOLO, "-g", "Updates Completed Successfully"]
    try:
        return int(json.loads(subprocess.run(comando, capture_output=True, text=True, timeout=20).stdout)["__REALTIME_TIMESTAMP"]) / 1e6
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError):
        return None


def quando(secondi):
    """oggi alle 17:20, ieri alle 9:05, il 28 dicembre."""
    allora, adesso = GLib.DateTime.new_from_unix_local(int(secondi)), GLib.DateTime.new_now_local()
    ora = f"{allora.get_hour()}:{allora.get_minute():02d}"
    giorni = (GLib.Date.new_dmy(adesso.get_day_of_month(), adesso.get_month(), adesso.get_year()).get_julian()
              - GLib.Date.new_dmy(allora.get_day_of_month(), allora.get_month(), allora.get_year()).get_julian())
    if giorni in (0, 1):
        return dico("oggi alle {0}", ora) if not giorni else dico("ieri alle {0}", ora)
    return dico("il {0}", pc.giorno(secondi))


def da_soli():
    """Se gli aggiornamenti partono da soli."""
    return subprocess.run(["systemctl", "is-enabled", "--quiet", "uupd.timer"], timeout=10).returncode == 0


def metti_da_soli(compito, acceso):
    pc.con_permesso(compito, "pkexec", AIUTANTE, "da-soli", "si" if acceso else "no")


def passa_a(compito, immagine):
    """Un altro canale, o l'edizione per un'altra scheda: si scarica adesso, e parte al prossimo riavvio."""
    compito.avanti(None, dico("Cerco l'altra versione"))
    racconto = Racconto()
    with subprocess.Popen(["pkexec", AIUTANTE, "passa", immagine], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace") as processo:
        for testo in processo.stdout:
            racconto.da_bootc(testo)
            if racconto.tutti:
                manca = racconto.arrivati < racconto.tutti
                compito.avanti(racconto.arrivati / racconto.tutti if manca else None, dico("{0} di {1}.", quanto(racconto.arrivati, racconto.tutti), quanto(racconto.tutti)) if manca else dico("Preparo la versione nuova"))
        detto = processo.stderr.read().strip()
    if processo.returncode in (126, 127):
        raise sistema.Problema(dico("Serve la password di un amministratore, e non è arrivata."))
    if processo.returncode:
        raise OSError(detto[-600:])


class Anello(Gtk.Widget):
    """L'eclisse di NeferOS: l'anello è la strada già fatta, e il diamante sta in punta. Quando non si sa quanta ne manca, gira."""

    __gtype_name__ = "NeferosAnello"

    def __init__(self, lato=124):
        super().__init__(css_classes=["anello"], valign=Gtk.Align.CENTER, halign=Gtk.Align.CENTER)
        self.lato, self.parte, self.gira, self.angolo, self.battito, self.prima = lato, 1.0, False, 0.0, 0, 0

    def metti(self, parte=None):
        """Da 0 a 1; None quando non si sa."""
        self.gira = parte is None
        self.parte = 0.22 if self.gira else max(0.0, min(1.0, parte))
        if not self.gira:
            self.angolo = 0.0
        if self.gira and not self.battito and self.get_settings().get_property("gtk-enable-animations"):
            self.prima, self.battito = 0, self.add_tick_callback(self._passo)
        elif not self.gira and self.battito:
            self.remove_tick_callback(self.battito)
            self.battito = 0
        self.queue_draw()

    def _passo(self, _w, orologio):
        adesso = orologio.get_frame_time()
        self.angolo = (self.angolo + (adesso - (self.prima or adesso)) / 1e6 * 150) % 360
        self.prima = adesso
        self.queue_draw()
        return GLib.SOURCE_CONTINUE

    def do_measure(self, _verso, _spazio):
        return self.lato, self.lato, -1, -1

    def do_snapshot(self, foglio):
        colore, raggio, centro = self.get_color(), self.lato / 2 - 11, Graphene.Point().init(0, 0)
        foglio.save()
        foglio.translate(Graphene.Point().init(self.get_width() / 2, self.get_height() / 2))
        foglio.rotate(self.angolo - 90)
        giro = Gsk.PathBuilder()
        giro.add_circle(centro, raggio)
        giro = giro.to_path()
        sotto = colore.copy()
        sotto.alpha *= 0.2
        filo = Gsk.Stroke.new(5)
        filo.set_line_cap(Gsk.LineCap.ROUND)
        foglio.append_stroke(giro, filo, sotto)
        if self.parte >= 1:
            foglio.append_stroke(giro, filo, colore)
        elif self.parte > 0:
            lungo = Gsk.PathMeasure.new(giro).get_length()
            filo.set_dash([lungo * self.parte, lungo * 2])
            foglio.append_stroke(giro, filo, colore)
        foglio.restore()
        # Il diamante resta dritto, come nel logo
        verso = math.radians(self.angolo + 360 * self.parte)
        foglio.save()
        foglio.translate(Graphene.Point().init(self.get_width() / 2 + raggio * math.sin(verso), self.get_height() / 2 - raggio * math.cos(verso)))
        for largo, alto, forza in ((9.5, 12.5, 0.28), (6, 8.5, 1)):
            punta = Gsk.PathBuilder()
            punta.move_to(largo, 0)
            for x, y in ((0, alto), (-largo, 0), (0, -alto)):
                punta.line_to(x, y)
            punta.close()
            tinta = colore.copy()
            tinta.alpha *= forza
            foglio.append_fill(punta.to_path(), Gsk.FillRule.WINDING, tinta)
        foglio.restore()


class Aggiornamenti(Gtk.Box):
    """Il riquadro in cima alla pagina, e sotto quello che sta facendo, pezzo per pezzo."""

    def __init__(self, finestra):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=26)
        self.finestra, self.controllo, self.visto, self.rilegge = finestra, None, False, False
        quadro = Gtk.Box(spacing=26, css_classes=["aggiornamenti"])
        sopra = Gtk.Overlay(child=(anello := Anello()), valign=Gtk.Align.CENTER)
        self.anello = anello
        self.dentro = Gtk.Stack(halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER, can_target=False)
        self.quota = etichetta("", "quota", xalign=0.5, wrap=False)
        self.segno = Gtk.Image(icon_name="gc-fatto-symbolic", pixel_size=34)
        self.dentro.add_child(self.quota)
        self.dentro.add_child(self.segno)
        sopra.add_overlay(self.dentro)
        quadro.append(sopra)
        parole = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, valign=Gtk.Align.CENTER, hexpand=True)
        self.titolo, self.testo = etichetta("", "titolo-scheda"), etichetta("", "dim-label")
        parole.append(self.titolo)
        parole.append(self.testo)
        self.bottoni = Gtk.Box(spacing=10, margin_top=10)
        self.principale = pulsante("", lambda: self.fai(), True)
        self.cerca = pulsante(dico("Cerca adesso"), self.comincia)
        self.dettagli = pulsante(dico("Dettagli"), self._dettagli)
        for bottone in (self.principale, self.cerca, self.dettagli):
            self.bottoni.append(bottone)
        parole.append(self.bottoni)
        quadro.append(parole)
        self.append(quadro)

        self.righe = {}
        self.elenco = Adw.PreferencesGroup(title=dico("Che cosa controllo"))
        for pezzo, (nome, testo) in PEZZI.items():
            coda = Gtk.Box(spacing=8, valign=Gtk.Align.CENTER)
            una = riga(nome, testo, coda=coda)
            una.giro, una.detto = Adw.Spinner(visible=False), etichetta("", "dim-label", wrap=False)
            coda.append(una.giro)
            coda.append(una.detto)
            self.righe[pezzo] = una
            self.elenco.add(una)
        self.append(self.elenco)
        self.fai = self.comincia
        self.ascolto = Ascolto(self.mostra, self._finito)
        self.connect("map", lambda *_: self.guarda())
        self.mostra()

    def guarda(self):
        self.finestra.guarda_la_versione()
        in_disparte(ultimo_controllo, self._ecco_il_controllo)

    def _finito(self):
        """Prima di dire com'è andata si rilegge che versione c'è: adesso potrebbe essercene una pronta."""
        self.rilegge = True
        in_disparte(ultimo_controllo, self._ecco_il_controllo)
        self.finestra.guarda_la_versione(self._dillo)

    def _dillo(self):
        """Se c'è da riavviare lo si chiede, a chi ha voluto l'aggiornamento o lo sta guardando: quello che parte da solo non disturba nessuno. Se è
        andato male qui c'è scritto perché, e uupd manda già una notifica sua."""
        ascolto, guasti = self.ascolto, self.ascolto.racconto.guasti
        male = ascolto.andato is False and "system" in guasti
        if not male and (ascolto.a_mano or self.finestra.is_active() and self.get_mapped()) and (self.finestra.versione or {}).get("pronta"):
            self.finestra.chiedi_riavvio(dico("Aggiornamento di NeferOS completato"), dico("Per finire serve un riavvio. Vuoi riavviare adesso? Prima salva quello che hai aperto."))
        self.finestra.chiudi_se_nascosta()

    @property
    def da_dire(self):
        """Se la finestra si chiude adesso, la persona non saprebbe com'è andato quello che ha chiesto."""
        return self.ascolto.a_mano and (self.ascolto.occupato or self.rilegge)

    def versione_letta(self):
        self.rilegge = False
        self.mostra()

    def _ecco_il_controllo(self, secondi, _errore):
        self.controllo = secondi
        self.mostra()

    def comincia(self):
        self.visto = True
        self.ascolto.comincia()

    def _dettagli(self):
        guasti = self.ascolto.racconto.guasti
        self.finestra.dimmi_errore(self.titolo.get_label(), self.testo.get_label(), "\n\n".join(f"{PEZZI.get(p, (p,))[0]}\n{t}" for p, t in guasti.items() if t))

    # --- Com'è messo adesso ---

    def mostra(self):
        ascolto, racconto, versione = self.ascolto if hasattr(self, "ascolto") else None, None, self.finestra.versione
        if ascolto:
            racconto = ascolto.racconto
            self.visto = self.visto or bool(ascolto.in_corso)
        if not ascolto or not versione and not ascolto.occupato:
            self._scrivi(None, dico("Guardo la versione"), "")
        elif ascolto.attesa:
            self._scrivi(None, dico("Riprovo fra poco"), dico("Il deposito di NeferOS non ha risposto bene. Capita, e di solito la volta dopo va."))
        elif ascolto.occupato:
            self._in_corso(racconto)
        elif self.rilegge:
            self._scrivi(None, dico("Guardo la versione"), "")
        elif ascolto.andato is False and (racconto.guasti or not versione["pronta"]):
            self._andata_male(racconto)
        elif versione["pronta"]:
            self._scrivi(1, dico("La versione nuova è pronta"), dico("È quella del {0}. Parte quando riavvii: programmi, giochi e file restano dove sono.", versione["pronta"]),
                         "gc-novita-symbolic", dico("Riavvia adesso"), self.finestra.riavvia_e_aggiorna, cerca=True)
        else:
            controllo = dico("Ultimo controllo: {0}.", quando(self.controllo)) if self.controllo else dico("Non risulta ancora nessun controllo.")
            fresco = ascolto.andato or self.controllo and abs(time.time() - self.controllo) < FRESCO
            self._scrivi(1, dico("NeferOS è aggiornato") if fresco else dico("Controlla se ci sono aggiornamenti"), f"{dico('Versione del {0}.', versione['data'])} {controllo}",
                         "gc-fatto-symbolic" if fresco else "np-aggiorna-symbolic", dico("Cerca adesso"), self.comincia)
        self._i_pezzi(racconto)

    def _in_corso(self, racconto):
        continua = dico("Puoi continuare a usare il PC, e anche chiudere questa finestra.")
        if racconto.pezzo == "system" and racconto.fase == "scarica" and racconto.tutti:
            self._scrivi(racconto.arrivati / racconto.tutti, dico("Scarico la versione nuova"), f"{dico('{0} di {1}.', quanto(racconto.arrivati, racconto.tutti), quanto(racconto.tutti))} {continua}")
        elif racconto.pezzo == "system" and racconto.fase == "prepara":
            self._scrivi(None, dico("Preparo la versione nuova"), f"{dico('Manca poco.')} {continua}")
        elif racconto.pezzo in ("", "system"):
            self._scrivi(None, dico("Cerco una versione nuova"), continua)
        else:
            self._scrivi(None, dico("Aggiorno i programmi"), continua)

    def _andata_male(self, racconto):
        tecnico = "\n".join(racconto.guasti.values())
        if not racconto.guasti:
            titolo = dico("L'aggiornamento si è interrotto")
            testo = (dico("Non è arrivato alla fine. Il PC continua a funzionare come prima.") if self.ascolto.a_mano else
                     dico("Non è arrivato alla fine. Il PC continua a funzionare come prima, e l'aggiornamento riparte da solo quando non stai giocando."))
        elif "system" not in racconto.guasti:
            titolo, testo = dico("NeferOS è a posto, i programmi no"), dico("Qualcuno non si è aggiornato, e continua a funzionare com'era. Riprovo da solo domani.")
        else:
            titolo, testo = dico("L'aggiornamento non è finito"), f"{sistema.in_parole_semplici(OSError(tecnico))[0]} {dico('Il PC continua a funzionare come prima.')}"
        self._scrivi(1, titolo, testo, "gc-attenzione-symbolic", dico("Riprova"), self.comincia, dettagli=bool(tecnico), male=True)

    def _scrivi(self, parte, titolo, testo, segno="", scritta="", fai=None, cerca=False, dettagli=False, male=False):
        self.anello.metti(parte)
        self.anello.set_css_classes(["anello", "male"] if male else ["anello"])
        self.quota.set_label(f"{int(parte * 100)}%" if parte is not None and not segno else "")
        if segno:
            self.segno.set_from_icon_name(segno)
        self.segno.set_css_classes(["anello", "male"] if male else ["anello"])
        self.dentro.set_visible_child(self.segno if segno else self.quota)
        self.titolo.set_label(titolo)
        self.testo.set_label(testo)
        self.testo.set_visible(bool(testo))
        self.principale.set_visible(bool(scritta))
        if scritta:
            self.principale.set_label(scritta)
            self.fai = fai
        self.cerca.set_visible(cerca)
        self.dettagli.set_visible(dettagli)
        self.bottoni.set_visible(bool(scritta))

    def _i_pezzi(self, racconto):
        """L'elenco compare quando c'è un giro da raccontare."""
        self.elenco.set_visible(bool(racconto) and self.visto)
        if not racconto:
            return
        corre, ordine = self.ascolto.occupato, list(PEZZI)
        for pezzo, una in self.righe.items():
            adesso = corre and racconto.pezzo == pezzo and pezzo not in racconto.fatti and pezzo not in racconto.guasti
            una.set_visible(pezzo in SEMPRE or adesso or pezzo in racconto.fatti or pezzo in racconto.guasti)
            una.giro.set_visible(adesso)
            una.detto.set_label("" if adesso else dico("Non riuscito") if pezzo in racconto.guasti else dico("Fatto") if pezzo in racconto.fatti
                                else dico("In attesa") if corre and (not racconto.pezzo or ordine.index(pezzo) > ordine.index(racconto.pezzo)) else "")


def quanto(byte, di=None):
    """1,2 GB, 340 MB. Con di si usa la stessa unità del totale: 0,3 di 1,9 GB."""
    grande = (di or byte) >= 1e9
    numero = decimale(byte / 1e9) if grande else str(round(byte / 1e6))
    return numero if di else f"{numero} {'GB' if grande else 'MB'}"
