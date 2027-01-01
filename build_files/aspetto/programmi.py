#!/usr/bin/env python3
"""Ogni programma con la sua icona. Lo chiama icone.sh, e serve sia a KDE sia a GNOME.

I programmi degli altri mostrano l'icona ufficiale, quella che portano con se': dal tema se ne vanno i loro disegni rifatti.
Quelli di sistema, le cartelle e il cestino prendono le nostre: foto di modelli in 3D, da 512 punti, che stanno nella cartella
icone/ del progetto. Qui si riducono a tutte le misure.

programmi.py CARTELLA_DELLE_FOTO
"""

import base64
import io
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

ICONE = Path("/usr/share/icons")
TEMA = ICONE / "WhiteSur"
KDE = Path("/usr/bin/plasmashell").exists()
GRANDI = (32, 48, 64, 96, 128, 256, 512)
PICCOLE = (16, 22, 24)

# A sinistra la nostra foto, a destra i nomi con cui la cercano KDE e GNOME
PROGRAMMI = {
    "file": "system-file-manager file-manager org.kde.dolphin org.gnome.Nautilus",
    "terminale": "utilities-terminal terminal konsole org.kde.konsole org.gnome.Ptyxis org.gnome.Console org.gnome.Terminal",
    "impostazioni": "preferences-system systemsettings org.gnome.Settings gnome-control-center system-settings",
    "monitor": "utilities-system-monitor org.kde.plasma-systemmonitor org.gnome.SystemMonitor gnome-system-monitor system-monitor",
    "dischi": "gnome-disks org.gnome.DiskUtility gnome-disk-utility partitionmanager org.kde.partitionmanager",
    "spazio": "baobab org.gnome.baobab filelight org.kde.filelight",
    "testo": "text-editor accessories-text-editor kwrite org.kde.kwrite org.gnome.TextEditor",
    "codice": "kate org.kde.kate",
    "telefono": "preferences-kde-connect kdeconnect org.kde.kdeconnect",
    "processore": "hwinfo preferences-devices-cpu org.kde.kinfocenter",
    "menu": "menu-editor kmenuedit org.kde.kmenuedit",
    "web": "webapp-manager",
    "schermo_remoto": "remote-desktop krdc org.kde.krdc krfb org.kde.krfb virt-viewer remote-viewer org.gnome.Connections",
    "cattura": "accessories-screenshot spectacle org.kde.spectacle org.gnome.Screenshot",
    "lucchetto": "keyring-manager",
    "suono": "multimedia-volume-control preferences-desktop-sound",
    "notifiche": "preferences-desktop-notification",
    "tastiera": "preferences-desktop-keyboard",
    "mouse": "preferences-desktop-mouse preferences-desktop-peripherals",
    "archivi": "ark org.kde.ark file-roller org.gnome.FileRoller utilities-file-archiver accessories-archiver",
    "calcolatrice": "accessories-calculator kcalc org.kde.kcalc org.gnome.Calculator",
    "immagini": "gwenview org.kde.gwenview org.gnome.Loupe",
    "documenti": "okular org.kde.okular org.gnome.Papers accessories-document-viewer",
    "firewall": "firewall-config",
    "macchine": "virt-manager",
    "cerca": "kfind org.kde.kfind system-search",
    "aiuto": "help-browser help-about khelpcenter org.kde.khelpcenter org.gnome.Yelp system-help",
    "portafoglio": "kwalletmanager org.kde.kwalletmanager",
    "emoji": "preferences-desktop-emoticons org.kde.plasma.emojier",
    "copie": "btrfs-assistant",
    "aspetto": "kvantum preferences-desktop-theme",
    "famiglia": "org.freedesktop.MalcontentControl preferences-system-parental-control preferences-system-parental-controls",
    "video": "org.kde.haruna haruna org.gnome.Showtime",
    "caratteri": "accessories-character-map kcharselect org.kde.kcharselect org.gnome.Characters",
    "font": "preferences-desktop-font org.gnome.font-viewer kfontview org.kde.kfontview",
    "registro": "utilities-log-viewer org.gnome.Logs org.kde.kjournaldbrowser",
    "firmware": "org.gnome.Firmware",
    "calendario": "office-calendar org.gnome.Calendar",
    "orologio": "preferences-system-time org.gnome.clocks",
    "meteo": "weather-app org.gnome.Weather",
    "contatti": "office-address-book org.gnome.Contacts",
}
NEFEROS = {"gaming_center": "org.neferos.GamingCenter", "portale": "org.neferos.Portale", "attivita": "org.neferos.Attivita", "windows": "org.neferos.Windows"}
LUOGHI = {
    "folder": "folder inode-directory gtk-directory folder-blue",
    "user-home": "user-home folder-home folder_home",
    "user-desktop": "user-desktop desktop",
    "folder-documents": "folder-documents",
    "folder-download": "folder-download folder-downloads",
    "folder-pictures": "folder-pictures folder-images folder-image",
    "folder-music": "folder-music folder-sound",
    "folder-videos": "folder-videos folder-video",
    "folder-games": "folder-games",
    "folder-templates": "folder-templates",
    "folder-network": "folder-network folder-remote network-workgroup",
    "folder-publicshare": "folder-publicshare folder-public",
    "user-trash": "user-trash trashcan_empty trash-empty",
    "user-trash-full": "user-trash-full trashcan_full trash-full",
}
DISPOSITIVI = {
    "disco": "drive-harddisk device-harddisk-usb",
    "disco_sistema": "drive-harddisk-root",
    "chiavetta": "drive-removable-media drive-removable-media-usb media-removable",
    "scheda": "media-flash media-memory-sd",
    "dischetto": "media-optical media-optical-cd media-optical-dvd media-optical-blu-ray media-cdrom",
    "cellulare": "phone smartphone",
    "tastierina": "input-keyboard",
    "topo": "input-mouse",
    "joypad": "input-gaming input-gamepad",
    "stampante": "printer printer-network",
    "cuffie": "audio-headphones audio-headset",
    "server": "network-server server",
    "computer": "computer",
    "portatile": "computer-laptop laptop",
    "fotocamera": "camera-photo camera",
}
# Fra i disegni del tema restano solo quelli senza padrone: impostazioni, categorie, strumenti di sistema
SENZA_PADRONE = re.compile(
    r"^(preferences-|system-|utilities-|accessories-|applications-|application-|help|start-here|distributor-logo|kcm|cs-|csd-|input-|network-|"
    r"printer|bluetooth|display|desktop|session|config-|default-|document-|multimedia-|office-|internet-|x-|dialog-|package-|update-|gnome-settings|"
    r"gnome-dev|user-|emblem|status|computer|drive-|mail-client|web-browser|lock|password|stock_|keyboard|key_bindings|kmix$|archive-manager)"
)


def salva(foto, cartella, nomi, misure):
    """una foto in tutte le misure, con tutti i suoi nomi"""
    grande = Image.open(foto).convert("RGBA")
    primo, *altri = nomi
    for misura in misure:
        dove = cartella(misura)
        dove.mkdir(parents=True, exist_ok=True)
        piccola = grande if misura == grande.width else grande.resize((misura, misura), Image.Resampling.LANCZOS)
        pronta = io.BytesIO()
        piccola.save(pronta, "PNG", optimize=True)
        tipi = {".png": pronta.getvalue()}
        if KDE and dove.is_relative_to(TEMA):
            # In questo tema KDE guarda solo gli SVG: la foto ci va dentro cosi' com'e', punto per punto
            dati = base64.b64encode(pronta.getvalue()).decode()
            tipi[".svg"] = (
                f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{misura}" height="{misura}" '
                f'viewBox="0 0 {misura} {misura}"><image width="{misura}" height="{misura}" xlink:href="data:image/png;base64,{dati}"/></svg>\n'
            ).encode()
        for tipo, contenuto in tipi.items():
            (dove / f"{primo}{tipo}").write_bytes(contenuto)
            for nome in altri:
                (dove / f"{nome}{tipo}").unlink(missing_ok=True)
                (dove / f"{nome}{tipo}").symlink_to(f"{primo}{tipo}")


def parenti(cartella, nomi, buono):
    """gli altri nomi che nel tema portano allo stesso disegno: dialog-password e' un lucchetto come keyring-manager"""
    disegni = {(cartella / f"{nome}.svg").resolve() for nome in nomi if (cartella / f"{nome}.svg").exists()}
    return [f.stem for f in sorted(cartella.iterdir()) if f.is_symlink() and f.resolve() in disegni and f.stem not in nomi and buono(f.stem)]


def via(cartella, nomi):
    for nome in nomi:
        for tipo in (".svg", ".png"):
            (cartella / f"{nome}{tipo}").unlink(missing_ok=True)


def togli_i_rifatti():
    """i programmi degli altri tornano alla loro icona. Conta quanti disegni se ne vanno"""
    tolti = set()
    for cartella in (TEMA / "apps/scalable", *ICONE.glob("WhiteSur*/apps/22"), *ICONE.glob("WhiteSur*/apps/32"), *ICONE.glob("WhiteSur*/apps/16")):
        if cartella.is_symlink():
            continue
        for file in sorted(cartella.iterdir()):
            nome = file.name.removesuffix(".svg")
            if not file.exists():  # il disegno a cui portava se n'e' gia' andato
                file.unlink()
                continue
            # Quelli piccoli in tinta unita servono alla barra: seguono il colore del tema
            if nome.endswith("-symbolic") or "tray" in nome or SENZA_PADRONE.match(nome):
                continue
            if cartella.name != "scalable" and "ColorScheme" in file.read_text(errors="replace"):
                continue
            file.unlink()
            tolti.add(nome)
        for file in list(cartella.iterdir()):
            if file.is_symlink() and not file.exists():
                file.unlink()
    # Le app di GNOME accettano anche il disegno in tinta unita, e lo preferiscono se e' nel tema: Steam restava bianco
    for cartella in ICONE.glob("WhiteSur*/apps/symbolic"):
        for file in [] if cartella.is_symlink() else list(cartella.iterdir()):
            if file.name.removesuffix(".svg").removesuffix("-symbolic") in tolti:
                file.unlink()
    return len(tolti)


def cartelle():
    """le cartelle del tema lasciano il posto alle nostre. Per quelle che non abbiamo il desktop usa la cartella semplice"""
    for luoghi in ICONE.glob("WhiteSur*/places/scalable"):
        for file in list(luoghi.iterdir()):
            if re.match(r"^((green|grey|orange|pink|purple|red|yellow|blue)-)?(folder|user-(home|desktop|trash))|^(default-|folder_|folders-|stock_(folder|trash|home)|trash|gnome-fs-(directory|home|desktop|trash)|gnome-(stock|dev)-trash|inode-directory|gtk-directory|desktop|other-desktop)", file.name):
                file.unlink()
        for file in list(luoghi.iterdir()):
            if file.is_symlink() and not file.exists():
                file.unlink()


def indice(tema):
    """aggiunge al tema le nostre cartelle, prima delle altre. Ognuna vale per tutte le misure fino alla sua, senza buchi: il
    dock puo' chiedere 40 punti, e un disegno del tema che dice di andar bene per tutte le misure vincerebbe sul nostro.
    Con lo schermo ingrandito KDE guarda prima fra le cartelle @2x, e il tema ha le sue: ci vogliono anche le nostre, che sono le stesse
    con il doppio dei punti"""
    file = ICONE / tema / "index.theme"
    testo = file.read_text()
    voci, doppie, sezioni = [], [], []
    for gruppo, contesto, minima in (("programmi", "Applications", 1), ("luoghi", "Places", PICCOLE[-1] + 1), ("dispositivi", "Devices", PICCOLE[-1] + 1)):
        for misura in PICCOLE + GRANDI:
            if not (TEMA / "neferos" / gruppo / str(misura)).is_dir():
                continue
            nome = f"neferos/{gruppo}/{misura}"
            massima = 1024 if misura == GRANDI[-1] else misura
            voci.append(nome)
            quanto = f"Size={misura}\nMinSize={minima}\nMaxSize={massima}\nContext={contesto}\nType=Scalable\n"
            sezioni.append(f"[{nome}]\n{quanto}")
            doppie.append(f"neferos@2x/{gruppo}/{misura}")
            sezioni.append(f"[{doppie[-1]}]\n{quanto}Scale=2\n")
            if tema == "WhiteSur":
                collegamento = TEMA / doppie[-1]
                collegamento.parent.mkdir(parents=True, exist_ok=True)
                collegamento.symlink_to(f"../../neferos/{gruppo}/{next((m for m in GRANDI if m >= misura * 2), GRANDI[-1])}")
            minima = misura + 1
    for chiave, nostre in (("Directories", voci), ("ScaledDirectories", doppie)):
        testo, trovata = re.subn(rf"^{chiave}=", f"{chiave}={','.join(nostre)},", testo, count=1, flags=re.M)
        if not trovata:
            sys.exit(f"{file}: non c'e' piu' {chiave}")
    file.write_text(testo.rstrip("\n") + "\n\n" + "\n".join(sezioni))
    if tema != "WhiteSur":
        for nostra in ("neferos", "neferos@2x"):
            collegamento = ICONE / tema / nostra
            collegamento.unlink(missing_ok=True)
            collegamento.symlink_to(f"../WhiteSur/{nostra}")


def main(foto_dove):
    FOTO = Path(foto_dove)
    mancano = [f"{nome}.png" for nome in (*PROGRAMMI, *NEFEROS, *LUOGHI, *DISPOSITIVI) if not (FOTO / f"{nome}.png").exists()]
    if mancano:
        sys.exit("Mancano le foto delle icone: " + ", ".join(mancano))
    app, dispositivi = TEMA / "apps/scalable", TEMA / "devices/scalable"
    tutti = {foto: [*nomi.split(), *parenti(app, nomi.split(), SENZA_PADRONE.match)] for foto, nomi in PROGRAMMI.items()}
    apparecchi = {foto: [*nomi.split(), *parenti(dispositivi, nomi.split(), bool)] for foto, nomi in DISPOSITIVI.items()}
    print(f"Icone ufficiali: dal tema escono {togli_i_rifatti()} disegni di programmi degli altri")
    cartelle()
    for nostra in ("neferos", "neferos@2x"):
        shutil.rmtree(TEMA / nostra, ignore_errors=True)
    for foto, nomi in tutti.items():
        via(app, nomi)
        dove = lambda m: TEMA / f"neferos/programmi/{m}"  # noqa: E731
        salva(FOTO / f"{foto}.png", dove, nomi, GRANDI)
        # Le Impostazioni hanno una serie tutta loro da 22 punti: chi ne fa parte tiene quella
        for misura in PICCOLE:
            if soli := [nome for nome in nomi if not (TEMA / f"apps/{misura}/{nome}.svg").exists()]:
                salva(FOTO / f"{foto}.png", dove, soli, (misura,))
    # Il tema disegna qualche luogo e qualche apparecchio anche altrove, per esempio la chiavetta fra i programmi. Da 49 punti in su GTK
    # sceglieva quello: ne resta uno solo, il nostro
    altrove = (app, dispositivi, *ICONE.glob("WhiteSur*/places/scalable"))
    for foto, nomi in LUOGHI.items():
        for cartella in altrove:
            via(cartella, nomi.split())
        salva(FOTO / f"{foto}.png", lambda m: TEMA / f"neferos/luoghi/{m}", nomi.split(), GRANDI)
    for foto, nomi in apparecchi.items():
        for cartella in altrove:
            via(cartella, nomi)
        salva(FOTO / f"{foto}.png", lambda m: TEMA / f"neferos/dispositivi/{m}", nomi, GRANDI)
    for foto, nome in NEFEROS.items():
        salva(FOTO / f"{foto}.png", lambda m: ICONE / f"hicolor/{m}x{m}/apps", [nome], (*PICCOLE, *GRANDI))
    for tema in ("WhiteSur", "WhiteSur-dark", "WhiteSur-light"):
        indice(tema)


if __name__ == "__main__":
    main(sys.argv[1])
