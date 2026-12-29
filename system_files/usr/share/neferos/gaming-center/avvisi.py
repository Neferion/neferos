"""Avvisa quando da Steam comincia ad arrivare un gioco che ha bisogno di qualcosa, prima che finisca di scaricarsi.

Lo sveglia neferos-guida.path ogni volta che Steam tocca una cartella dei giochi. Resta acceso il tempo di guardare e di
aspettare un clic, poi si spegne. Se il gioco parte da solo non dice niente.

Con l'interruttore «Prepara da solo i giochi nuovi» acceso, quando trova Steam chiuso imposta anche quello che manca.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gi.repository import Gio, GLib  # noqa: E402

import guida  # noqa: E402
import prepara  # noqa: E402
import steam  # noqa: E402
from lingua import dico  # noqa: E402

ICONA = "org.neferos.GamingCenter"
NOTIFICHE = ("org.freedesktop.Notifications", "/org/freedesktop/Notifications", "org.freedesktop.Notifications")
VISTI = Path(GLib.get_user_data_dir()) / "neferos/giochi-visti.json"
SERVIZI = Path(GLib.get_user_config_dir()) / "systemd/user"
PAUSA, PAZIENZA = 15, 600  # secondi fra uno sguardo e l'altro, e secondi per cui si aspetta un clic
# Quanti sguardi a vuoto prima di spegnersi. Mentre scarica Steam tocca le cartelle di continuo: conviene restare svegli che riaccendersi ogni volta
FERMO, SCARICA = 1, 20
GUAI = ("blocco", "no", "solo", "capricci")


def giochi_nuovi(adesso):
    """{numero: Installato} di quelli comparsi dall'ultimo sguardo. La prima volta in assoluto quelli che ci sono già non contano."""
    try:
        visti = set(json.loads(VISTI.read_text()))
    except (OSError, ValueError):
        visti = {n for n, g in adesso.items() if not g.arriva}
    if set(adesso) != visti or not VISTI.exists():
        VISTI.parent.mkdir(parents=True, exist_ok=True)
        VISTI.write_text(json.dumps(sorted(adesso)))
    # Se si riattacca un disco pieno di giochi, tornano tutti insieme: le loro schede però sono vecchie
    return {n: g for n, g in adesso.items() if n not in visti and time.time() - g.quando < 600}


def scegli_quando():
    """neferos-guida.path conosce solo la cartella principale di Steam: qui gli si aggiungono quelle sugli altri dischi.

    Se i giochi si preparano da soli, anche il file che Steam riscrive uscendo: è il momento buono. E un'occhiata
    all'accesso, per chi spegne il PC con Steam aperto."""
    da_solo = prepara.DA_SOLO.exists()
    regole, accesso = SERVIZI / "neferos-guida.path.d/librerie.conf", SERVIZI / "graphical-session.target.wants/neferos-guida.service"
    altro = [*guida.librerie()[1:], *([steam.CONFIG] if da_solo else [])]
    testo = "[Path]\n" + "".join(f"PathChanged={str(c).replace('%', '%%')}\n" for c in altro) if altro else ""
    if testo == (regole.read_text() if regole.exists() else "") and da_solo == accesso.is_symlink():
        return
    for file, serve, scrivi in ((regole, testo, lambda: regole.write_text(testo)),
                                (accesso, da_solo, lambda: accesso.symlink_to("/usr/lib/systemd/user/neferos-guida.service"))):
        file.unlink(missing_ok=True)
        if serve:
            file.parent.mkdir(parents=True, exist_ok=True)
            scrivi()
    for comando in (["daemon-reload"], ["restart", "neferos-guida.path"]):
        subprocess.run(["systemctl", "--user", *comando], check=False)


class Avvisi:
    def __init__(self):
        self.giro = GLib.MainLoop()
        self.posta = Gio.bus_get_sync(Gio.BusType.SESSION)
        self.guida = None
        self.aperti, self.gettoni, self.a_vuoto, self.provato = {}, {}, 0, False
        nome, percorso, interfaccia = NOTIFICHE
        self.posta.signal_subscribe(nome, interfaccia, None, percorso, None, Gio.DBusSignalFlags.NONE, self._segnale)

    def comincia(self):
        self._guarda()
        GLib.timeout_add_seconds(PAUSA, self._guarda)
        GLib.timeout_add_seconds(PAZIENZA, self.giro.quit)
        self.giro.run()

    def _guarda(self):
        scegli_quando()
        giochi = guida.di_steam()
        nuovi = giochi_nuovi(giochi)
        for numero, gioco in nuovi.items():
            self._avvisa(numero, gioco)
        if prepara.DA_SOLO.exists():
            self._prepara_da_solo()
        self.a_vuoto = 0 if nuovi else self.a_vuoto + 1
        if self.a_vuoto > (SCARICA if any(g.arriva for g in giochi.values()) else FERMO) and not self.aperti:
            self.giro.quit()
        return True

    def _da_preparare(self, giochi, **altro):
        """({numero: prepara.Lavoro}, {numeri di quelli già a posto}), niente se la guida non c'è."""
        self.guida = self.guida or guida.leggi()
        return prepara.da_preparare(giochi, self.guida, prepara.marca(), steam.scelte(), prepara.fatti(), **altro) if self.guida else ({}, set())

    def _avvisa(self, numero, gioco):
        si_prepara, a_posto = self._da_preparare({numero: gioco})
        if not self.guida:
            return
        voce, scelte = {**self.guida.voce(numero), "t": gioco.nome}, steam.scelte()
        # Se il gioco ha già tutto, o la persona ha scelto per conto suo, si tace. I guai invece si dicono sempre
        deciso = numero in scelte.proton or numero in scelte.opzioni or "no" in prepara.fatti().get(numero, {})
        zitto = (numero in a_posto or (deciso and not si_prepara)) and voce["e"] not in GUAI
        avviso = None if zitto else guida.avviso(voce, self.guida, prepara.marca())
        print(f"{gioco.nome}: {avviso[0] if avviso else 'niente da dire'}", flush=True)
        if avviso:
            # KDE lo toglierebbe dopo cinque secondi, e con lui i pulsanti: resta finché qualcuno risponde
            self._manda(numero, *avviso, *(["prepara", dico("Prepara")] if si_prepara else []), durata=PAZIENZA * 1000)

    def _prepara_da_solo(self):
        """Imposta i giochi mai aperti a cui manca qualcosa. Se Steam è aperto se ne riparla quando si chiude."""
        lavori = {} if self.provato or steam.aperto() else self._da_preparare(guida.di_steam(), solo_nuovi=True)[0]
        if not lavori:
            return
        import sistema

        self.provato = True  # se non riesce, riprovare fra pochi secondi non serve
        nomi = [lavoro.nome for lavoro in lavori.values()]
        try:
            prepara.procura(sistema.in_silenzio(), lavori)
            prepara.scrivi(lavori)  # se nel frattempo Steam si è riaperto non scrive niente: ci pensa il prossimo giro
        except Exception as errore:
            print(f"{', '.join(nomi)}: non impostato.", *sistema.in_parole_semplici(errore), flush=True)
            return
        print(f"{', '.join(nomi)}: impostato", flush=True)
        self._manda(next(iter(lavori)), dico("{0} è pronto", nomi[0]) if len(nomi) == 1 else dico("{0} giochi sono pronti", len(nomi)),
                    dico("Nella guida vedi cosa ho impostato in Steam, e puoi tornare indietro."))

    def _manda(self, numero, titolo, testo, *pulsanti, durata=-1):
        contenuto = ("Gaming Center", 0, ICONA, titolo, testo, ["default", dico("Apri la guida"), *pulsanti, "apri", dico("Apri la guida")],
                     {"desktop-entry": GLib.Variant("s", ICONA)}, durata)
        risposta = self.posta.call_sync(*NOTIFICHE, "Notify", GLib.Variant("(susssasa{sv}i)", contenuto), GLib.VariantType("(u)"), Gio.DBusCallFlags.NONE, 10000)
        self.aperti[risposta.unpack()[0]] = numero

    def _segnale(self, _posta, _da, _percorso, _interfaccia, segnale, parametri):
        avviso, *resto = parametri.unpack()
        if avviso not in self.aperti:
            return
        if segnale == "ActivationToken":
            self.gettoni[avviso] = resto[0]
        elif segnale == "ActionInvoked":
            # Fuori da qui, altrimenti la finestra si chiuderebbe insieme a questo servizio. Con ExitType=cgroup, quando la si chiude,
            # quello che ha aperto resta aperto: Steam per primo. Il gettone le permette di venire davanti
            gettone = [f"--setenv=XDG_ACTIVATION_TOKEN={self.gettoni[avviso]}"] if avviso in self.gettoni else []
            subprocess.run(["systemd-run", "--user", "--collect", "--quiet", "--property=ExitType=cgroup", *gettone, "neferos-gaming-center",
                            "--prepara" if resto[0] == "prepara" else "--gioco", self.aperti.pop(avviso)], check=False)
        elif segnale == "NotificationClosed":
            self.aperti.pop(avviso, None)


if __name__ == "__main__":
    try:
        Avvisi().comincia()
    except GLib.Error as errore:
        sys.exit(dico("Non posso avvisare: {0}", errore.message))
