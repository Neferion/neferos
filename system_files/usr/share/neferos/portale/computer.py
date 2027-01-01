"""La pagina Questo PC: i dischi con lo spazio che resta, e le cartelle. Come la finestra di Windows con lo stesso nome.

I dischi li dice lsblk, che li vede tutti, anche quelli dei giochi che Bazzite apre all'avvio: l'elenco di GTK questi ultimi li nasconde."""

import json
import os
import re
import subprocess
from dataclasses import dataclass

from gi.repository import Gdk, Gio, GLib, Gtk, Pango

import pc
import scrivania
import sistema
from lingua import decimale, dico
from pezzi import Griglia, blocco, etichetta, in_disparte, pulsante, riga

COLONNE = "PATH,LABEL,FSTYPE,SIZE,MOUNTPOINTS,TYPE,PARTTYPE,RM,HOTPLUG,TRAN"
# Pezzi di altri dischi, memoria di scambio e partizioni cifrate: da soli non si aprono
NON_SI_APRONO = {None, "", "swap", "crypto_LUKS", "BitLocker", "LVM2_member", "linux_raid_member", "zfs_member"}
# La partizione EFI e il ripristino di Windows, nei dischi di oggi e in quelli di una volta
DI_AVVIO = {"c12a7328-f81f-11d2-ba4b-00a0c93ec93b", "de94bba4-06d1-4d40-a16a-bfd50179d6ac", "0xef", "0x27"}
# E quella che Windows tiene per sé, che c'è anche nei dischi di soli dati
DI_SERVIZIO = DI_AVVIO | {"e3c9e316-0b5c-4db8-817d-f92df00215ae"}


@dataclass(frozen=True)
class Disco:
    nome: str
    disegno: str
    dispositivo: str
    dove: str  # vuoto finché nessuno lo apre
    totale: int
    libero: int = -1


def misura(byte):
    """312 GB, 1,8 TB."""
    return f"{decimale(byte / 1e12)} TB" if byte >= 1e12 else f"{byte / 1e9:.0f} GB" if byte >= 1e10 else f"{decimale(byte / 1e9)} GB"


def _elenco():
    return json.loads(subprocess.run(["lsblk", "--json", "--bytes", "--output", COLONNE], capture_output=True, text=True, timeout=10, check=True).stdout)["blockdevices"]


def dischi(elenco=None):
    """Prima quello di NeferOS, poi gli altri dentro il PC, e in fondo quelli che si staccano."""
    trovati = []

    def guarda(pezzi, sopra):
        # Windows al suo disco non dà un nome: è la partizione più grande, accanto a quelle che gli servono per partire
        grandi = [p["size"] or 0 for p in pezzi if p.get("fstype") == "ntfs"] if any(p.get("parttype") in DI_AVVIO for p in pezzi) else []
        for pezzo in pezzi:
            pezzo = {**pezzo, "tran": pezzo.get("tran") or sopra.get("tran"), "mobile": pezzo.get("rm") or pezzo.get("hotplug") or sopra.get("mobile")}
            guarda(pezzo.get("children", ()), pezzo)
            aperto = [d for d in pezzo.get("mountpoints") or () if d]
            nostro = any(d in ("/", "/sysroot", "/var") for d in aperto)
            si_stacca = bool(pezzo["mobile"]) and pezzo["tran"] in ("usb", None)
            # Senza nome, chiusa e piccola, dentro il PC: e' un'altra partizione di servizio, con il tipo sbagliato
            avanzo = not (aperto or si_stacca or pezzo.get("label")) and (pezzo["size"] or 0) < 2e9
            if (avanzo or pezzo.get("fstype") in NON_SI_APRONO or pezzo.get("parttype") in DI_SERVIZIO or pezzo.get("type") == "loop"
                    or any(d.startswith("/boot") for d in aperto) and not nostro or pezzo.get("label") in ("bazzite_xboot", "VTOYEFI")):
                continue
            dove = "/var" if nostro else aperto[0] if aperto else ""
            totale, libero = pezzo["size"] or 0, -1
            if dove:
                try:
                    spazio = os.statvfs(dove)
                    totale, libero = spazio.f_blocks * spazio.f_frsize, spazio.f_bavail * spazio.f_frsize
                except OSError:
                    dove = ""
            disegno = ("drive-harddisk-root" if nostro else "media-optical" if pezzo.get("type") == "rom" else "drive-removable-media" if si_stacca else "drive-harddisk")
            di_windows = pezzo.get("fstype") == "ntfs" and grandi and pezzo["size"] == max(grandi)
            nome = "NeferOS" if nostro else pezzo.get("label") or ("Windows" if di_windows else dico("Disco da {0}", misura(pezzo["size"] or 0)))
            trovati.append(((not nostro, si_stacca), Disco(nome, disegno, pezzo["path"], "/" if nostro else dove, totale, libero)))

    guarda(_elenco() if elenco is None else elenco, {})
    return [disco for _ordine, disco in sorted(trovati, key=lambda t: t[0])]


def monta(disco):
    """Apre un disco che non lo è ancora, e dice dove. Per quelli dentro il PC il sistema chiede la password."""
    esito = subprocess.run(["udisksctl", "mount", "--block-device", disco.dispositivo], capture_output=True, text=True, timeout=180)
    if dove := re.search(r" at (/.+?)\.?\s*$", esito.stdout):
        return dove[1]
    errore = esito.stderr.strip()
    if re.search(r"NotAuthorized|dismissed", errore, re.I):
        raise sistema.Problema(dico("Serve il permesso di un amministratore, e non è arrivato."))
    if re.search(r"ntfs|dirty|hibernat|wrong fs type|bad superblock", errore, re.I):
        raise sistema.Problema(dico("Se è il disco di Windows, di solito Windows non si è spento del tutto. Aprilo, scegli Riavvia invece di Spegni, e poi torna qui."))
    raise RuntimeError(errore or "udisksctl")


def apri(indirizzo):
    """Nel gestore dei file che la persona ha scelto."""
    gestore = Gio.AppInfo.get_default_for_type("inode/directory", False)
    if not gestore:
        raise sistema.Problema(dico("Qui non c'è un gestore dei file."))
    gestore.launch_uris([indirizzo], Gdk.Display.get_default().get_app_launch_context())


class Tessera(Gtk.Button):
    """Una cartella: l'icona e sotto il nome."""

    def __init__(self, nome, disegno, fai):
        dentro = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        dentro.append(Gtk.Image(icon_name=disegno, pixel_size=56))
        dentro.append(etichetta(nome, xalign=0.5, justify=Gtk.Justification.CENTER, lines=2, ellipsize=Pango.EllipsizeMode.END))
        super().__init__(child=dentro, css_classes=["flat", "tessera"])
        self.connect("clicked", lambda _b: fai())


class SchedaDisco(Gtk.Button):
    def __init__(self, disco, fai):
        lato = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5, valign=Gtk.Align.CENTER, hexpand=True)
        lato.append(etichetta(disco.nome, "nome", ellipsize=Pango.EllipsizeMode.END, wrap=False))
        if disco.libero >= 0:
            usato = 1 - disco.libero / max(disco.totale, 1)
            lato.append(Gtk.ProgressBar(fraction=usato, css_classes=["pieno"] if usato > .9 else []))
        lato.append(etichetta(dico("{0} liberi di {1}", misura(disco.libero), misura(disco.totale)) if disco.libero >= 0 else dico("{0}, da aprire", misura(disco.totale)), "testo"))
        dentro = Gtk.Box(spacing=14)
        dentro.append(Gtk.Image(icon_name=disco.disegno, pixel_size=52))
        dentro.append(lato)
        super().__init__(child=dentro, css_classes=["scheda", "disco"])
        self.connect("clicked", lambda _b: fai(disco))


class QuestoPC(Gtk.Box):
    def __init__(self, finestra):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=26)
        self.finestra, self.visti, self.ogni_tanto = finestra, None, 0
        self.dischi = Griglia(2)
        cartelle = Griglia(8)
        cartelle.set_column_spacing(4)
        cartelle.riempi([Tessera(i.sotto or i.nome, i.disegno, lambda i=i: self.vai(i.apre)) for i in (scrivania.la_scrivania(), *scrivania.tutte()) if i and i.apre])
        self.sui_dischi = blocco(dico("Dischi"), self.dischi)
        self.append(self.sui_dischi)
        self.append(blocco(dico("Cartelle"), cartelle))
        altro = Gtk.ListBox(css_classes=["boxed-list"], selection_mode=Gtk.SelectionMode.NONE)
        altro.append(riga(dico("Com'è fatto"), dico("Processore, memoria, scheda video e versione del sistema."), coda=pulsante(dico("Apri"), pc.com_e_fatto)))
        self.append(altro)
        # Una chiavetta che arriva deve comparire da sola, ma solo mentre qualcuno guarda
        self.connect("map", lambda *_: self.guarda(True))
        self.connect("unmap", lambda *_: self.guarda(False))

    def guarda(self, acceso):
        if self.ogni_tanto:
            GLib.source_remove(self.ogni_tanto)
            self.ogni_tanto = 0
        if acceso:
            self.rileggi()
            self.ogni_tanto = GLib.timeout_add_seconds(3, lambda: self.rileggi() or True)

    def rileggi(self):
        in_disparte(dischi, self._ecco)

    def _ecco(self, trovati, _errore):
        # Rifare le schede toglierebbe il mouse da sopra a quella che si sta per premere: solo se è cambiato qualcosa che si vede
        segno = [(d.nome, d.dispositivo, d.dove, misura(d.totale), misura(d.libero)) for d in trovati or ()]
        if trovati is not None and segno != self.visti:
            self.visti = segno
            self.dischi.riempi([SchedaDisco(d, self.apri_disco) for d in trovati])
            self.sui_dischi.set_visible(bool(trovati))

    def vai(self, indirizzo):
        try:
            apri(indirizzo)
        except Exception as errore:
            self.finestra.dimmi_errore(dico("Non si apre"), *sistema.in_parole_semplici(errore))

    def apri_disco(self, disco):
        def ecco(dove, errore):
            if errore:
                self.finestra.dimmi_errore(dico("«{0}» non si apre", disco.nome), *errore)
            else:
                self.vai(GLib.filename_to_uri(dove, None))
            self.rileggi()

        if disco.dove:
            ecco(disco.dove, None)
        else:
            in_disparte(lambda: monta(disco), ecco)
