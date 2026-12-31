"""Le icone sul desktop, a scelta come su Windows: il PC, le cartelle, il cestino e i nostri programmi.

KDE mostra quello che c'è nella cartella del desktop: lì ogni icona è un file, e chi la butta via dal desktop la toglie anche di qui. GNOME sul
desktop non mostra niente: le icone le disegna la nostra estensione, e qui si scrive soltanto quali sono.
"""

import contextlib
import re
import threading
from dataclasses import dataclass
from pathlib import Path

from gi.repository import Gio, GLib

import pc
import sistema
from lingua import dico

ELENCO = sistema.CONFIG / "neferos/sul-desktop"
SEGNO = "X-NeferOS-Desktop"
# In colonna da in alto a sinistra, e libere di spostarsi, come su Windows: KDE di suo le mette in riga e in ordine alfabetico, e finché
# c'è un ordine non le lascia muovere. Chi ha già scelto se lo tiene
COME_SU_WINDOWS = """desktops().forEach(d => {
    d.currentConfigGroup = ["General"];
    const nuove = [["arrangement", 1], ["sortMode", -1]].filter(([voce]) => String(d.readConfig(voce, "")) === "");
    nuove.forEach(([voce, valore]) => d.writeConfig(voce, valore));
    if (nuove.length) d.reloadConfig();
});"""
_una_alla_volta = threading.Lock()


@dataclass(frozen=True)
class Icona:
    id: str
    nome: str
    disegno: str
    apre: str = ""  # un indirizzo,
    comando: str = ""  # oppure un programma
    sotto: str = ""  # il nome sul desktop, quando è un altro


def _cartella(id, quale, disegno):
    dove = GLib.get_user_special_dir(quale)
    # Chi l'ha tolta dalle sue cartelle se la ritrova uguale alla home
    return Icona(id, Path(dove).name, disegno, Path(dove).as_uri()) if dove and Path(dove) != Path.home() else None


def tutte():
    """Quelle fra cui scegliere, nell'ordine di Windows. Le cartelle hanno il nome che hanno davvero."""
    quale = GLib.UserDirectory
    return [i for i in (
        Icona("computer", dico("Questo PC"), "computer", comando="neferos-portale --sezione computer"),
        Icona("utente", dico("File dell'utente"), "user-home", Path.home().as_uri(), sotto=pc.come_ti_chiami()),
        _cartella("documenti", quale.DIRECTORY_DOCUMENTS, "folder-documents"),
        _cartella("scaricati", quale.DIRECTORY_DOWNLOAD, "folder-download"),
        _cartella("immagini", quale.DIRECTORY_PICTURES, "folder-pictures"),
        _cartella("musica", quale.DIRECTORY_MUSIC, "folder-music"),
        _cartella("video", quale.DIRECTORY_VIDEOS, "folder-videos"),
        Icona("rete", dico("Rete"), "folder-network", "network:///" if pc.GNOME else "remote:/"),
        Icona("cestino", dico("Cestino"), "user-trash", "trash:///" if pc.GNOME else "trash:/"),
        Icona("gaming-center", "Gaming Center", "org.neferos.GamingCenter", comando="neferos-gaming-center"),
        Icona("portale", dico("Portale NeferOS"), "org.neferos.Portale", comando="neferos-portale"),
    ) if i]


def _sul_desktop():
    """La cartella che KDE mostra sul desktop."""
    return Path(GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DESKTOP) or Path.home() / "Desktop")


def la_scrivania():
    """Il desktop come cartella, per la pagina Questo PC."""
    return _cartella("desktop", GLib.UserDirectory.DIRECTORY_DESKTOP, "user-desktop")


def _nostre():
    """{id: file}. Si riconoscono da una riga che hanno dentro: così anche se una persona le cambia nome."""
    trovate = {}
    for file in _sul_desktop().glob("*.desktop"):
        with contextlib.suppress(OSError, UnicodeDecodeError):
            if segno := re.search(rf"^{SEGNO}=(\S+)$", file.read_text(encoding="utf-8"), re.M):
                trovate[segno[1]] = file
    return trovate


def scelte():
    if not pc.GNOME:
        return set(_nostre())
    try:
        return set(ELENCO.read_text(encoding="utf-8").split())
    except OSError:
        return set()


def scritta(icona):
    """Il file di un'icona per KDE."""
    righe = ["Type=Application", f"Exec={icona.comando}"] if icona.comando else ["Type=Link", f"URL={icona.apre}"]
    # Del cestino KDE sa se è vuoto, e cambia il disegno da sola
    disegno = ["Icon=user-trash-full", "EmptyIcon=user-trash"] if icona.id == "cestino" else [f"Icon={icona.disegno}"]
    return "\n".join(["[Desktop Entry]", *righe, f"Name={icona.sotto or icona.nome}", *disegno, f"{SEGNO}={icona.id}", ""])


def metti(id, accesa):
    with _una_alla_volta:
        quelle = {i.id: i for i in tutte()}
        if pc.GNOME:
            ora = scelte() | {id} if accesa else scelte() - {id}
            ELENCO.parent.mkdir(parents=True, exist_ok=True)
            ELENCO.write_text("".join(f"{i}\n" for i in quelle if i in ora), encoding="utf-8")
            avvisa_gnome()
        elif not accesa:
            if file := _nostre().get(id):
                file.unlink(missing_ok=True)
        elif id not in (nostre := _nostre()):
            if not nostre:
                with contextlib.suppress(GLib.Error):
                    Gio.bus_get_sync(Gio.BusType.SESSION).call_sync("org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell", "evaluateScript",
                                                                    GLib.Variant("(s)", (COME_SU_WINDOWS,)), None, Gio.DBusCallFlags.NONE, 10000, None)
            file = _sul_desktop() / f"neferos-{id}.desktop"
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(scritta(quelle[id]), encoding="utf-8")
            # Senza questo permesso KDE, prima di aprire un programma, chiede se ci si fida
            file.chmod(0o755 if quelle[id].comando else 0o644)


def avvisa_gnome():
    try:
        Gio.bus_get_sync(Gio.BusType.SESSION).call_sync("org.gnome.Shell", "/org/neferos/Stile", "org.neferos.Stile", "Icone", None, None, Gio.DBusCallFlags.NONE, 10000, None)
    except GLib.Error as errore:
        raise sistema.Problema(dico("Le icone le disegna l'estensione NeferOS, che adesso è spenta. Riaccendila da Estensioni.")) from errore
