"""Avvisa quando da Steam comincia ad arrivare un gioco che ha bisogno di qualcosa, prima che finisca di scaricarsi.

Lo sveglia neferos-guida.path ogni volta che Steam tocca una cartella dei giochi. Resta acceso il tempo di guardare e di
aspettare un clic, poi si spegne. Se il gioco parte da solo non dice niente.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gi.repository import Gio, GLib  # noqa: E402

import guida  # noqa: E402

ICONA = "org.neferos.GamingCenter"
NOTIFICHE = ("org.freedesktop.Notifications", "/org/freedesktop/Notifications", "org.freedesktop.Notifications")
VISTI = Path(GLib.get_user_data_dir()) / "neferos/giochi-visti.json"
ALTRI_DISCHI = Path(GLib.get_user_config_dir()) / "systemd/user/neferos-guida.path.d/librerie.conf"
PAUSA, PAZIENZA = 15, 600  # secondi fra uno sguardo e l'altro, e secondi per cui si aspetta un clic


def giochi_nuovi():
    """{numero: Installato} di quelli comparsi dall'ultimo sguardo. La prima volta in assoluto quelli che ci sono già non contano."""
    adesso = guida.di_steam()
    try:
        visti = set(json.loads(VISTI.read_text()))
    except (OSError, ValueError):
        visti = {n for n, g in adesso.items() if not g.arriva}
    if set(adesso) != visti or not VISTI.exists():
        VISTI.parent.mkdir(parents=True, exist_ok=True)
        VISTI.write_text(json.dumps(sorted(adesso)))
    # Se si riattacca un disco pieno di giochi, tornano tutti insieme: le loro schede però sono vecchie
    return {n: g for n, g in adesso.items() if n not in visti and time.time() - g.quando < 600}


def guarda_anche_gli_altri_dischi():
    """neferos-guida.path conosce solo la cartella principale di Steam: qui gli si aggiungono quelle sugli altri dischi."""
    altre = guida.librerie()[1:]
    testo = "[Path]\n" + "".join(f"PathChanged={str(c).replace('%', '%%')}\n" for c in altre) if altre else ""
    if testo == (ALTRI_DISCHI.read_text() if ALTRI_DISCHI.exists() else ""):
        return
    if testo:
        ALTRI_DISCHI.parent.mkdir(parents=True, exist_ok=True)
        ALTRI_DISCHI.write_text(testo)
    else:
        ALTRI_DISCHI.unlink()
    for comando in (["daemon-reload"], ["restart", "neferos-guida.path"]):
        subprocess.run(["systemctl", "--user", *comando], check=False)


class Avvisi:
    def __init__(self):
        self.giro = GLib.MainLoop()
        self.posta = Gio.bus_get_sync(Gio.BusType.SESSION)
        self.guida = None
        self.aperti, self.gettoni, self.a_vuoto = {}, {}, 0
        nome, percorso, interfaccia = NOTIFICHE
        self.posta.signal_subscribe(nome, interfaccia, None, percorso, None, Gio.DBusSignalFlags.NONE, self._segnale)

    def comincia(self):
        guarda_anche_gli_altri_dischi()
        self._guarda()
        GLib.timeout_add_seconds(PAUSA, self._guarda)
        GLib.timeout_add_seconds(PAZIENZA, self.giro.quit)
        self.giro.run()

    def _guarda(self):
        nuovi = giochi_nuovi()
        for numero, gioco in nuovi.items():
            self._avvisa(numero, gioco)
        self.a_vuoto = 0 if nuovi else self.a_vuoto + 1
        if self.a_vuoto > 1 and not self.aperti:
            self.giro.quit()
        return True

    def _avvisa(self, numero, gioco):
        self.guida = self.guida or guida.leggi()
        if not self.guida:
            return
        marca = "nvidia" if Path("/proc/driver/nvidia/version").exists() else ""
        avviso = guida.avviso({**self.guida.voce(numero), "t": gioco.nome}, self.guida, marca)
        print(f"{gioco.nome}: {avviso[0] if avviso else 'niente da dire'}", flush=True)
        if avviso:
            contenuto = ("Gaming Center", 0, ICONA, *avviso, ["default", "Apri la guida", "apri", "Apri la guida"], {"desktop-entry": GLib.Variant("s", ICONA)}, -1)
            risposta = self.posta.call_sync(*NOTIFICHE, "Notify", GLib.Variant("(susssasa{sv}i)", contenuto), GLib.VariantType("(u)"), Gio.DBusCallFlags.NONE, 10000)
            self.aperti[risposta.unpack()[0]] = numero

    def _segnale(self, _posta, _da, _percorso, _interfaccia, segnale, parametri):
        avviso, *resto = parametri.unpack()
        if avviso not in self.aperti:
            return
        if segnale == "ActivationToken":
            self.gettoni[avviso] = resto[0]
        elif segnale == "ActionInvoked":
            # Fuori da qui, altrimenti la finestra si chiuderebbe insieme a questo servizio. Il gettone le permette di venire davanti
            gettone = [f"--setenv=XDG_ACTIVATION_TOKEN={self.gettoni[avviso]}"] if avviso in self.gettoni else []
            subprocess.run(["systemd-run", "--user", "--collect", "--quiet", *gettone, "neferos-gaming-center", "--gioco", self.aperti.pop(avviso)], check=False)
        elif segnale == "NotificationClosed":
            self.aperti.pop(avviso, None)


if __name__ == "__main__":
    try:
        Avvisi().comincia()
    except GLib.Error as errore:
        sys.exit(f"Non posso avvisare: {errore.message}")
