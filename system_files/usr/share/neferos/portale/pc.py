"""Com'è messo questo PC, e quello che cambia fra KDE e GNOME: aspetto, sfondi, programmi da aprire, riavvio."""

import contextlib
import functools
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from gi.repository import Gio, GLib

import sistema
from lingua import ITALIANO, dico, ordinale

GNOME = shutil.which("plasmashell") is None
SFONDI = Path("/usr/share/wallpapers")
STILI = {"neferos": "NeferOS", "whitesur": "WhiteSur"}
# Il tema globale di KDE e quello delle app GTK 3 di GNOME: dicono quale stile c'e' e se e' quello di notte o di giorno
TEMI = {("neferos", "notte"): ("org.neferos.desktop", "NeferOS-Notte"), ("neferos", "giorno"): ("org.neferos.giorno.desktop", "NeferOS-Giorno"),
        ("whitesur", "notte"): ("org.neferos.whitesur.scuro.desktop", "WhiteSur-Scuro"), ("whitesur", "giorno"): ("org.neferos.whitesur.chiaro.desktop", "WhiteSur-Chiaro")}
MESI = dico("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre").split()
CANALI = {"latest": dico("Stabile"), "testing": dico("Di prova")}
SEGNO_EDIZIONE = sistema.CONFIG / "neferos/edizione-scelta"

APRI = {
    "file": ("org.kde.dolphin", "org.gnome.Nautilus"), "impostazioni": ("systemsettings", "org.gnome.Settings"),
    "attivita": ("org.neferos.Attivita",) * 2, "bazaar": ("io.github.kolunmi.Bazaar",) * 2, "gaming-center": ("org.neferos.GamingCenter",) * 2,
    "virt-manager": ("virt-manager",) * 2, "portale-bazzite": ("io.github.ublue_os.yafti_gtk",) * 2,
    # Pagine delle impostazioni
    "bluetooth": ("kcm_bluetooth", "gnome-bluetooth-panel"), "schermo": ("kcm_kscreen", "gnome-display-panel"),
    "suono": ("kcm_pulseaudio", "gnome-sound-panel"), "stampanti": ("kcm_printer_manager", "gnome-printers-panel"),
    "lingua": ("kcm_regionandlang", "gnome-region-panel"),
}


def apri(cosa, gettone=None):
    sistema._apri(APRI[cosa][GNOME], None, gettone)


def _leggi(*comando, tempo=10):
    try:
        return subprocess.run(comando, capture_output=True, text=True, timeout=tempo).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


# --- Aspetto -----------------------------------------------------------------------------------


def _interfaccia():
    return Gio.Settings.new("org.gnome.desktop.interface")


def temi():
    """I modi fra cui scegliere. L'automatico, che segue il sole, per ora ce l'ha solo KDE."""
    return ("notte", "giorno") if GNOME else ("notte", "giorno", "auto")


def tema():
    """(stile, modo) di adesso, per esempio ("whitesur", "notte"). Con un tema che non e' nostro lo stile e' vuoto."""
    if GNOME:
        ora = _interfaccia().get_string("gtk-theme")
        stile = next((stile for (stile, _modo), temi in TEMI.items() if temi[1] == ora), "")
        return stile, "notte" if _interfaccia().get_string("color-scheme") == "prefer-dark" else "giorno"
    dice = functools.partial(_leggi, "kreadconfig6", "--file", "kdeglobals", "--group", "KDE", "--key")
    da_solo = dice("AutomaticLookAndFeel") == "true"
    ora = dice("DefaultDarkLookAndFeel" if da_solo else "LookAndFeelPackage")
    stile, modo = next((chi for chi, temi in TEMI.items() if temi[0] == ora), ("", ""))
    return stile, "auto" if da_solo else modo


def metti_tema(stile, modo):
    if GNOME:
        try:
            # Le impostazioni le cambia la nostra estensione, da dentro GNOME Shell: cambiate da fuori ogni tanto lo bloccano. Vedi extension.js
            Gio.bus_get_sync(Gio.BusType.SESSION).call_sync("org.gnome.Shell", "/org/neferos/Stile", "org.neferos.Stile", "Scegli",
                                                            GLib.Variant("(ss)", (stile, modo)), None, Gio.DBusCallFlags.NONE, 30000, None)
        except GLib.Error:
            # Chi l'ha spenta cambia almeno i temi delle app: tutte e due le impostazioni insieme, con un avviso solo
            interfaccia = _interfaccia()
            interfaccia.delay()
            interfaccia.set_string("gtk-theme", TEMI[stile, modo][1])
            interfaccia.set_string("color-scheme", "prefer-dark" if modo == "notte" else "default")
            interfaccia.apply()
            Gio.Settings.sync()
        # Il resto, dalle app GTK 4 al terminale. Lo fa anche l'estensione, ma cosi' quando si torna di qui e' tutto a posto
        subprocess.run(["/usr/libexec/neferos-aggiorna-utente", "--subito"], check=True, timeout=60)
        return
    # Su un PC lento può volerci parecchio, e fermarlo a metà lascerebbe mezzo desktop di un colore e mezzo di un altro
    subprocess.run(["/usr/libexec/neferos-tema", stile, modo], check=True, capture_output=True, timeout=900)


def anteprima(stile, modo):
    """La foto della scrivania con quello stile, per la tessera del Portale."""
    return Path(__file__).parent / f"{'gnome' if GNOME else 'kde'}-{'' if stile == 'neferos' else f'{stile}-'}{modo}.jpg"


def sfondi():
    """[(nome, anteprima, cartella)] degli sfondi NeferOS."""
    trovati = []
    for cartella in sorted(SFONDI.glob("NeferOS-*")):
        dati = json.loads((cartella / "metadata.json").read_text(encoding="utf-8"))["KPlugin"]
        nome = dati.get("Name[it]", dati["Name"]) if ITALIANO else dati["Name"]
        trovati.append((nome.removeprefix("NeferOS").strip(" -:") or nome, cartella / "contents/screenshot.jpg", cartella))
    return trovati


def sfondo():
    """La cartella dello sfondo in uso, se è uno dei nostri."""
    if GNOME:
        ora = Gio.Settings.new("org.gnome.desktop.background").get_string("picture-uri-dark" if tema()[1] == "notte" else "picture-uri")
    else:
        try:
            ora = " ".join(re.findall(r"^Image=(.*)$", (sistema.CONFIG / "plasma-org.kde.plasma.desktop-appletsrc").read_text(encoding="utf-8"), re.M))
        except OSError:
            ora = ""
    trovato = re.search(r"/wallpapers/(NeferOS-\w+)", ora)
    return SFONDI / trovato[1] if trovato else SFONDI / "NeferOS-Dune" if not ora else None


def metti_sfondo(cartella):
    if not GNOME:
        subprocess.run(["plasma-apply-wallpaperimage", str(cartella)], check=True, capture_output=True, timeout=120)
        return
    chiaro = cartella / "contents/images/3840x2160.jxl"
    scuro = cartella / "contents/images_dark/3840x2160.jxl"
    impostazioni = Gio.Settings.new("org.gnome.desktop.background")
    impostazioni.set_string("picture-uri", chiaro.as_uri())
    impostazioni.set_string("picture-uri-dark", (scuro if scuro.exists() else chiaro).as_uri())
    Gio.Settings.sync()


def altre_impostazioni():
    comando = ["gnome-control-center", "background"] if GNOME else ["systemsettings", "kcm_lookandfeel"]
    subprocess.Popen(comando, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# --- Versione e canale -------------------------------------------------------------------------


def giorno(secondi):
    quando = time.localtime(secondi)
    return f"{ordinale(quando.tm_mday)} {MESI[quando.tm_mon - 1]}{'' if quando.tm_year == time.localtime().tm_year else f' {quando.tm_year}'}"


def versione(testo=None):
    """{"immagine", "canale", "data", "pronta", "in_arrivo", "prima"}: cosa c'è acceso, la data e l'immagine di quella che aspetta il
    riavvio, e la data di quella di prima."""
    if testo is None:
        testo = _leggi("rpm-ostree", "status", "--json", tempo=30)
    try:
        elenco = json.loads(testo)["deployments"]
        accesa = next(d for d in elenco if d["booted"])
    except (ValueError, KeyError, StopIteration, TypeError):
        return None
    dove, dopo = (re.search(r"([\w.-]+(?:/[\w.-]+)+):([\w.-]+)$", d.get("container-image-reference") or "") for d in (accesa, elenco[0]))
    posto = elenco.index(accesa)
    pronta = next((d for d in elenco[:posto]), None)
    prima = next((d for d in elenco[posto + 1:]), None)
    return {"immagine": dove[1] if dove else "", "canale": dove[2] if dove else "", "data": giorno(accesa["timestamp"]),
            "pronta": giorno(pronta["timestamp"]) if pronta else "", "in_arrivo": dopo[1] if pronta and dopo else "", "prima": giorno(prima["timestamp"]) if prima else ""}


def edizione_giusta():
    """Il nome dell'immagine fatta per la scheda video di questo PC, se non è quella accesa. Vuoto se va già bene, o se non si capisce."""
    esito = subprocess.run(["/usr/libexec/bazzite-detect-nvidia-support-status"], capture_output=True, text=True, timeout=30)
    serve = {"supported": "-nvidia", "legacy": "-nvidia-legacy", "unsupported": "", "": ""}.get(esito.stdout.strip())
    if esito.returncode or serve is None or serve == edizione_accesa():
        return ""
    giusta = ("neferos-gnome" if GNOME else "neferos") + serve
    return giusta if giusta != _leggi_segno() else ""


def edizione_accesa(nome=None):
    """Quali driver ha dentro quella accesa: lo dice il nome della Bazzite da cui è nata. L'immagine che il PC segue può essere già un'altra."""
    nome = nome or json.loads(Path("/usr/share/ublue-os/image-info.json").read_text())["image-name"]
    return "-nvidia" if nome.endswith("-nvidia-open") else "-nvidia-legacy" if nome.endswith("-nvidia") else ""


def _leggi_segno():
    try:
        return SEGNO_EDIZIONE.read_text().strip()
    except OSError:
        return ""


def lascia_questa(giusta):
    """La persona sa quello che fa: per quella scheda non se ne parla più."""
    SEGNO_EDIZIONE.parent.mkdir(parents=True, exist_ok=True)
    SEGNO_EDIZIONE.write_text(giusta + "\n")


def nome_edizione():
    numero = Path("/usr/share/neferos/versione").read_text().strip()
    return dico("NeferOS {0} con GNOME", numero) if GNOME else dico("NeferOS {0} con KDE", numero)


def con_permesso(compito, *comando):
    codice, testo = sistema._comando(compito, *comando)
    if codice in (126, 127) or "not authorized" in testo.lower() or "access denied" in testo.lower():
        raise sistema.Problema(dico("Serve la password di un amministratore, e non è arrivata."))
    if codice:
        raise OSError(testo[-600:])


def torna_indietro(compito):
    compito.avanti(None, dico("Preparo la versione precedente"))
    con_permesso(compito, "rpm-ostree", "rollback")


def si_gioca():
    return subprocess.run(["/usr/libexec/neferos-aggiorna-ora", "--si-gioca"], timeout=20).returncode == 0


def riavvia():
    """Passa dal desktop, che chiude i programmi e fa salvare quello che è aperto. False se lì qualcuno ha annullato."""
    chi, dove, cosa = ("org.gnome.SessionManager", "/org/gnome/SessionManager", "Reboot") if GNOME else ("org.kde.Shutdown", "/Shutdown", "logoutAndReboot")
    try:
        Gio.bus_get_sync(Gio.BusType.SESSION).call_sync(chi, dove, chi, cosa, None, None, Gio.DBusCallFlags.NONE, GLib.MAXINT)
    except GLib.Error as errore:
        # GNOME aspetta la risposta di chi è davanti al PC, e un «Annulla» arriva qui come errore. Il riavvio senza passare
        # dal desktop, che non fa salvare niente, è solo per quando il desktop non sa rispondere
        if not any(errore.matches(Gio.dbus_error_quark(), e) for e in (Gio.DBusError.SERVICE_UNKNOWN, Gio.DBusError.NAME_HAS_NO_OWNER, Gio.DBusError.UNKNOWN_METHOD)):
            return False
        subprocess.run(["systemctl", "reboot"], check=False)
    return True


# --- Windows sullo stesso PC -------------------------------------------------------------------

WINDOWS = "/usr/libexec/neferos-windows"


@functools.cache
def c_e_windows():
    return bool(_leggi(WINDOWS, "c-e"))


def riavvia_in_windows():
    detto = subprocess.run(["pkexec", WINDOWS, "prossimo"], capture_output=True, text=True, timeout=300)
    if detto.returncode == 3:
        raise sistema.Problema(dico("Il prossimo avvio è già prenotato, di solito per un aggiornamento del firmware. Riavvia il PC normalmente, lascialo finire, poi riprova."))
    if detto.returncode:
        raise sistema.Problema(dico("La scheda madre non ha accettato il cambio, e il PC non si è riavviato. Puoi scegliere Windows dal suo menu: accendi il PC e premi subito il tasto giusto, di solito F8, F11 o F12."))
    if not riavvia():
        subprocess.run(["pkexec", WINDOWS, "prossimo", "no"], capture_output=True, timeout=300)


def ora_di_windows():
    """Windows tiene l'orologio del PC sull'ora locale, Linux su quella di Greenwich. Vero se qui si fa come Windows: lo decide già
    l'installatore quando lo vede, ma se il suo disco era scollegato non può saperlo."""
    return _leggi("timedatectl", "show", "--property=LocalRTC", "--value") == "yes"


def metti_ora_di_windows(compito, acceso):
    con_permesso(compito, "timedatectl", "set-local-rtc", "1" if acceso else "0")


ACCENSIONE = "/usr/libexec/neferos-accensione"


def accensione():
    """Com'è messo il menu che si vede quando si accende il PC, o None se questo PC non lo può avere: lo scrive neferos-accensione."""
    try:
        return json.loads(Path("/var/lib/neferos/accensione.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def metti_accensione(compito, com_e):
    con_permesso(compito, "pkexec", ACCENSIONE, *(("chiedi", str(com_e["secondi"]), com_e["chi"]) if com_e["chiede"] else ("diretto",)))


# --- Interruttori nostri -----------------------------------------------------------------------


def macchine_virtuali():
    return _leggi("systemctl", "is-enabled", "virtqemud.socket") == "enabled"


def accendi_macchine(compito, acceso):
    con_permesso(compito, "pkexec", "/usr/libexec/neferos-virt", "on" if acceso else "off")


RIPOSO = ("--file", "powerdevilrc", "--group", "AC", "--group", "SuspendAndShutdown")


def riposo():
    """Dopo quanti secondi il PC si addormenta da solo, se nessuno lo tocca e la corrente è attaccata. 0: mai."""
    if GNOME:
        energia = Gio.Settings.new("org.gnome.settings-daemon.plugins.power")
        return 0 if energia.get_string("sleep-inactive-ac-type") == "nothing" else energia.get_int("sleep-inactive-ac-timeout")
    if _leggi("kreadconfig6", *RIPOSO, "--key", "AutoSuspendAction", "--default", "1") == "0":
        return 0
    return int(_leggi("kreadconfig6", *RIPOSO, "--key", "AutoSuspendIdleTimeoutSec", "--default", "900"))


def metti_riposo(secondi):
    if GNOME:
        energia = Gio.Settings.new("org.gnome.settings-daemon.plugins.power")
        energia.set_string("sleep-inactive-ac-type", "suspend" if secondi else "nothing")
        if secondi:
            energia.set_int("sleep-inactive-ac-timeout", secondi)
        Gio.Settings.sync()
        return
    for chiave, valore in (("AutoSuspendAction", 1 if secondi else 0), ("AutoSuspendIdleTimeoutSec", secondi or 900)):
        subprocess.run(["kwriteconfig6", *RIPOSO, "--key", chiave, str(valore)], check=True, timeout=20)
    # Chi gestisce l'energia legge il file quando parte, oppure quando glielo si dice
    try:
        Gio.bus_get_sync(Gio.BusType.SESSION).call_sync("org.kde.Solid.PowerManagement", "/org/kde/Solid/PowerManagement", "org.kde.Solid.PowerManagement", "refreshStatus", None, None, Gio.DBusCallFlags.NONE, 10000)
    except GLib.Error as errore:
        if not errore.matches(Gio.DBusError.quark(), Gio.DBusError.SERVICE_UNKNOWN):
            raise


def ha_una_batteria():
    """Quella del PC. Ne hanno una anche mouse e cuffie, ma è del dispositivo e non conta."""
    def dice(cosa):
        try:
            return cosa.read_text().strip()
        except OSError:
            return ""
    return any(dice(b / "type") == "Battery" and dice(b / "scope") != "Device" for b in Path("/sys/class/power_supply").glob("*"))


# L'icona sta nel vassoio, dove gli script di Plasma non arrivano. Ci arriva il nostro orologio, che ricorda la scelta: vedi il suo Batteria.qml
NELL_OROLOGIO = """panels().forEach(barra => barra.widgets("org.neferos.orologio").forEach(orologio => {
    orologio.currentConfigGroup = ["General"];
    if ("%s") { orologio.writeConfig("percentuale", "%s"); orologio.reloadConfig(); }
    print("percentuale=" + orologio.readConfig("percentuale", "") + ";");
}));"""


def percentuale(accesa=None):
    """Se la barra in alto dice quanta batteria resta. Con accesa la mostra o la toglie. None se qui non si può sapere."""
    if GNOME:
        if accesa is not None:
            _interfaccia().set_boolean("show-battery-percentage", accesa)
            Gio.Settings.sync()
        return _interfaccia().get_boolean("show-battery-percentage")
    scelta = "" if accesa is None else "si" if accesa else "no"
    detto = Gio.bus_get_sync(Gio.BusType.SESSION).call_sync("org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell", "evaluateScript",
                                                            GLib.Variant("(s)", (NELL_OROLOGIO % (scelta, scelta),)), None, Gio.DBusCallFlags.NONE, 20000).unpack()[0]
    return {"si": True, "no": False}.get((re.findall(r"percentuale=(\w*);", detto) or [""])[0])


STEAM = Path("/usr/share/neferos/autostart/steam.desktop")


def steam_all_avvio(acceso=None):
    file = sistema.CONFIG / "autostart/steam.desktop"
    if acceso:
        file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(STEAM, file)
    elif acceso is False:
        file.unlink(missing_ok=True)
    return file.exists()


def rapporto():
    return _leggi("ujust", "neferos-rapporto", tempo=60)


def com_e_fatto():
    """Le caratteristiche del PC, nella pagina del desktop."""
    subprocess.Popen(["gnome-control-center", "system", "about"] if GNOME else ["systemsettings", "kcm_about-distro"], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def come_ti_chiami():
    nome = GLib.get_real_name()
    if not nome or nome == "Unknown":
        nome = GLib.get_user_name()
    return nome.split()[0].capitalize() if nome.islower() else nome.split()[0]


def aspetta_il_desktop():
    """Appena entrati il desktop sta ancora finendo di accendersi. Colori, caratteri e pulsanti li dice un suo servizio: se la
    finestra si apre prima che risponda, li prende sbagliati. Va chiamata prima di caricare Gtk, che glieli chiede subito."""
    with contextlib.suppress(GLib.Error):
        Gio.bus_get_sync(Gio.BusType.SESSION).call_sync("org.freedesktop.portal.Desktop", "/org/freedesktop/portal/desktop", "org.freedesktop.portal.Settings",
                                                        "ReadAll", GLib.Variant("(as)", (["org.gnome.desktop.interface"],)), None, Gio.DBusCallFlags.NONE, 120000)


def dal_vivo():
    """Sulla chiavetta, prima di installare, il benvenuto lo dà già l'installatore."""
    return GLib.get_user_name() == "liveuser" or os.path.exists("/run/initramfs/live")
