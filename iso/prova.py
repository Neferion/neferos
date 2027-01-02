#!/usr/bin/env python3
"""Installa NeferOS dalla ISO in un PC virtuale, come farebbe una persona: guarda lo schermo, clicca e scrive.

    prova.py ISO CARTELLA IMMAGINE [--lingua it|en] [--accanto windows|bitlocker] [--aggiorna] [--guasto disco|chiavetta|spazio]
             [--internet si|no|cade|torna|salta|wifi]

Il PC virtuale ha Secure Boot acceso, come quasi tutti quelli con Windows 11. Si avvia dalla ISO, si installa sul disco
vuoto, si accetta la chiave nella schermata blu, si riavvia dal disco e si entra. In CARTELLA restano le schermate di ogni
passo. IMMAGINE è quella che c'è nella ISO. Il PC virtuale non ha una scheda NVIDIA: con le ISO per NVIDIA il sistema installato deve
seguire l'edizione senza quei driver, perché l'installatore sceglie quella giusta.

Le ISO Nvidia servono a un PC vero, quindi il PC virtuale gli somiglia: chiavetta USB, dischi NVMe e, accanto a quello
vuoto, uno con Windows che l'installazione non deve toccare. Quando si accende, un menu deve far scegliere fra i due, e tutti
e due devono partire. Le altre trovano quello che c'è in una macchina VMware:
lettore CD e un disco SCSI solo. Con queste si prova anche il disco cifrato: la password si scrive nella schermata di avvio.

Con --accanto il disco è uno solo e ha già le partizioni di Windows 11, con dello spazio libero in mezzo: NeferOS ci si
installa accanto. Al posto di Windows c'è un programma firmato che scrive il suo nome sullo schermo. Alla fine Windows deve
essere rimasto com'era e partire in tre modi: con il comando di Bazzite, dal menu di avvio e con «Riavvia in Windows», cercato
fra i programmi. Prima NeferOS si aggiorna, quindi quello che si prova è l'immagine di adesso. Con «bitlocker» al posto di C:
c'è un disco cifrato vero, fatto con Windows: è uno di quelli con cui si prova cryptsetup.

Con --guasto si guarda invece che cosa racconta l'installatore quando qualcosa non va: «disco» che a un certo punto non
scrive più, «chiavetta» copiata male, «spazio» che non basta. La prova riesce se l'installatore si ferma e dice perché.

Il PC virtuale ha il cavo di rete: la pagina Internet lo deve vedere, e mentre si installa arrivano gli aggiornamenti. Finita
l'installazione, sul disco accanto alla versione nuova ci deve essere quella della ISO, e al primo avvio il sistema deve essere già l'ultimo. Con «--internet no» si sceglie di non scaricarli, con
«cade» la rete sparisce a metà e con «salta» si preme il pulsante: in tutti e tre i casi il PC deve partire con la versione della ISO. Con
«torna» la rete sparisce per un minuto, e gli aggiornamenti devono arrivare lo stesso. Con «wifi» il cavo è staccato: si sceglie la rete di casa, fatta da giro/rete-finta.sh, si scrive la password e gli aggiornamenti arrivano da lì.
Nel sistema installato quella rete ci deve essere già.

La chiavetta parte in italiano. Con «--lingua en» si preme English nella prima finestra: la scrivania riparte, si torna una
volta all'italiano e si preme English di nuovo. Da lì in poi testi e tastiera sono quelli americani, fino al sistema installato.

Il sistema installato deve avere anche quello che da fuori non si vede: l'etichetta di SELinux giusta su ogni file, la
tastiera scelta e il suo nome. Se una di queste cose manca la prova va avanti, per raccontare tutto, e fallisce alla fine.

Con --aggiorna, prima di cominciare, nella chiavetta accesa si mettono i file di iso/installer/system_files, preparati da
adatta.py con quello che c'è adesso nel progetto: così si provano senza rifare la ISO.
"""
import argparse
import base64
import csv
import json
import re
import shutil
import socket
import subprocess
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

scelte = argparse.ArgumentParser()
for nome in ("iso", "cartella", "immagine"):
    scelte.add_argument(nome)
scelte.add_argument("--lingua", default="it", choices=["it", "en"])
scelte.add_argument("--accanto", default="", choices=["", "windows", "bitlocker"])
scelte.add_argument("--aggiorna", action="store_true")
scelte.add_argument("--guasto", default="", choices=["", "disco", "chiavetta", "spazio"])
scelte.add_argument("--internet", default="si", choices=["si", "no", "cade", "torna", "salta", "wifi"])
scelte = scelte.parse_args()
if scelte.lingua != "it" and scelte.accanto:
    raise SystemExit("la prova accanto a Windows si fa in italiano: cerca «Riavvia in Windows» fra i programmi")
ISO, CARTELLA, IMMAGINE, GUASTO = Path(scelte.iso).resolve(), Path(scelte.cartella).resolve(), scelte.immagine, scelte.guasto
SEGUE = re.sub(r"-nvidia(-legacy)?(?=:)", "", IMMAGINE)
LARGO, ALTO = 1280, 800
OVMF = Path("/usr/share/OVMF")
UTENTE, PASSWORD = "prova", "diamante2026"
# Il trattino sulla tastiera americana sta altrove: se all'avvio la tastiera non fosse quella scelta, il disco non si aprirebbe
FRASE = "eclisse-totale-2026"
# Il luogo e la tastiera che deve avere il sistema installato
LINGUE = {"it": ("it_IT", "it"), "en": ("en_US", "us")}
# Che cosa deve dire il riquadro quando si ferma
FERMA = {"disco": "il disco non risponde bene", "chiavetta": "la chiavetta non si legge bene"}
CARTELLA.mkdir(parents=True, exist_ok=True)


# Dove stanno i segni sulla tastiera della chiavetta
SEGNI = {
    "it": {" ": ("spc",), "-": ("slash",), "/": ("shift", "7"), ">": ("shift", "less"), "|": ("shift", "grave_accent"),
           ".": ("dot",), ",": ("comma",), "_": ("shift", "slash"), "=": ("shift", "0"), ";": ("shift", "comma"),
           "*": ("shift", "bracket_right"), "'": ("minus",)},
    "en": {" ": ("spc",), "-": ("minus",), "/": ("slash",), ">": ("shift", "dot"), "|": ("shift", "backslash"),
           ".": ("dot",), ",": ("comma",), "_": ("shift", "minus"), "=": ("equal",), ";": ("semicolon",),
           "*": ("shift", "8"), "'": ("apostrophe",)},
}
# Qui si cerca sempre la frase italiana. Quando lo schermo è in inglese, si cerca questa al suo posto
INGLESE = {
    "Benvenuto in NeferOS": "Welcome to NeferOS",
    "Benvenuto in NeferOS|Continua lo stesso": "Welcome to NeferOS|Continue anyway",
    "Continua lo stesso": "Continue anyway",
    "Installa NeferOS": "Install NeferOS",
    r"\bAvanti\b": r"\bNext\b",
    "Destinazione": "Destination",
    "Cambia destinazione": "Change destination",
    "85,9 GB": "85.9 GB",
    r"^Seleziona(?! la)\b": r"^Select(?! dest)\b",
    "intero disco": "entire disk",
    "Cifra i miei dati": "Encrypt my data",
    r"^Password\b": r"^Passphrase\b",
    "Nome utente": "User ?name",
    "Tipo di installazione": "Installation type",
    "Capisco": "I understand",
    "Cancella i dati e installa|Installa$": "Erase data and install|Install$",
    "Preparo il disco|Copio NeferOS": "Preparing the disk|Copying NeferOS",
    "il disco non risponde bene": "disk is not responding",
    "la chiavetta non si legge bene": "USB drive can.t be read",
    "Installazione riuscita": "Successfully installed",
    "Sei collegato con il cavo": "You are connected by cable",
    "Vuoi collegarti a Internet": "want to connect to the Internet",
    "Sei collegato a": "You are connected to",
    "Il sistema e i programmi, al|già l.ultima": "The system and the programs, [0-9]|already the latest",
    "Scarica gli aggiornamenti": "Download updates",
    "^Continua$": "^Continue$",
    "Scarico gli aggiornamenti|Aggiorno i programmi|Installazione riuscita": "Downloading the updates|Updating your apps|Successfully installed",
    "Preparo la versione nuova|Aggiorno i programmi": "Getting the new version ready|Updating your apps",
    "La rete non risponde": "network doesn.t respond",
    "Salta gli aggiornamenti": "Skip updates",
    "^Riavvio$": "^Reboot$",
}
schermo_in = "it"


def dice(testo):
    print(time.strftime("%H:%M:%S"), testo, flush=True)


def prepara_aggiunta():
    """Un CD con i file dell'installatore, e quello che ci fa la costruzione della ISO. E la rete finta, per chi prova con il Wi-Fi."""
    dentro, disco, qui = CARTELLA / "aggiunta", CARTELLA / "aggiunta.iso", Path(__file__).resolve().parent
    shutil.copytree(qui / "installer/system_files", dentro)
    shutil.copy(qui.parent / "giro/rete-finta.sh", dentro)
    (dentro / "wifi.sh").write_text(f"exec >/dev/ttyS0 2>&1; cd \"$(dirname \"$0\")\"\nbash rete-finta.sh prepara {PASSWORD} 52:54:00:00:03:01; bash rete-finta.sh accendi wlan1; echo router acceso\n")
    (dentro / "metti.sh").write_text(r"""
exec >/dev/ttyS0 2>&1; set -x; cd "$(dirname "$0")"
pkill -f on_gui_login.sh; pkill -x yad
metti() { cp -r --remove-destination "$1/." /; }
metti shared; if pgrep -x gnome-shell; then metti gnome; else metti kde; fi; metti overrides
restorecon -R /usr/share/cockpit /usr/share/anaconda /etc/anaconda /usr/share/neferos /usr/libexec/neferos-{installa*,lingua,edizione,internet,aggiorna} /usr/bin/on_gui_login.sh
sed -i '/secureboot-docs.ks/d' /usr/share/anaconda/interactive-defaults.ks
grep -q neferos-edizione /usr/share/anaconda/interactive-defaults.ks ||
    sed -i 's|^# Must run last because set-kargs.*|%include /usr/share/anaconda/post-scripts/neferos-edizione.ks\n&|' /usr/share/anaconda/interactive-defaults.ks
grep -q neferos-aggiorna /usr/share/anaconda/interactive-defaults.ks ||
    sed -i 's|^%include .*/set-vconsole-keymap.ks$|&\n%include /usr/share/anaconda/post-scripts/neferos-aggiorna.ks|' /usr/share/anaconda/interactive-defaults.ks
grep -n post-scripts /usr/share/anaconda/interactive-defaults.ks
/usr/libexec/neferos-riserbo; restorecon -v /usr/lib*/python3*/site-packages/pyanaconda/modules/network/network.py
sed -i 's|^Exec=liveinst$|Exec=/usr/libexec/neferos-installa|' /usr/share/applications/liveinst.desktop
time /usr/libexec/neferos-installazione --prepara "$(podman images --format '{{ index .Names 0 }}' 'neferos*' | head -1)"
(while sleep 5; do for p in $(pgrep -f "bootc.*to-filesystem|rsync.*flatpak|restorecon"); do
    echo "$(date +%T) $p $(tr '\0' ' ' </proc/$p/cmdline | cut -c1-40) $(tr '\n' ' ' </proc/$p/io) $(cut -d' ' -f14,15 /proc/$p/stat) $(ls -l /proc/$p/fd | grep -o '/[^ ]*/root/.*' | tail -1)"
done; done >/tmp/spia.log 2>/dev/null) &
grep neferos /usr/share/cockpit/anaconda-webui/index.html; ls -lZ /usr/share/cockpit/anaconda-webui/neferos* /usr/share/neferos
sessione=$(loginctl list-sessions --no-legend | awk '$3 == "liveuser" && $4 == "seat0" {print $1; exit}')
chvt "$(loginctl show-session "$sessione" -p VTNr --value)"
runuser -u liveuser -- env XDG_RUNTIME_DIR="/run/user/$(id -u liveuser)" systemd-run --user --quiet --collect on_gui_login.sh; echo aggiornata
""")
    subprocess.run(["genisoimage", "-quiet", "-R", "-J", "-V", "AGGIUNTA", "-o", disco, dentro], check=True)
    return disco


# Al posto dell'avvio di Windows c'è quello di Ubuntu, firmato anche lui da Microsoft, che mostra una scritta: così si vede se
# parte, con Secure Boot acceso. avvio_finto lo mette nella partizione aperta in /tmp/windows
FIRMATI = r"""
set -eu
mkdir -p /tmp/windows /tmp/firmati; cd /tmp/firmati
apt-get download -q shim-signed grub-efi-amd64-signed 2>/dev/null; for deb in *.deb; do dpkg -x "$deb" .; done
avvio_finto() {
    cd /tmp/windows; mkdir -p EFI/Microsoft/Boot/Fonts EFI/Boot EFI/ubuntu
    cp "$(find /tmp/firmati -name shimx64.efi.signed -o -name shimx64.efi.signed.latest | sort | tail -1)" EFI/Microsoft/Boot/bootmgfw.efi; cp EFI/Microsoft/Boot/bootmgfw.efi EFI/Boot/bootx64.efi
    cp "$(find /tmp/firmati -name grubx64.efi.signed)" EFI/Microsoft/Boot/grubx64.efi
    printf 'Windows 11' | iconv -t UTF-16LE >EFI/Microsoft/Boot/BCD
    printf 'clear\necho "QUESTO E WINDOWS"\necho "QUESTO E WINDOWS"\nsleep 3600\n' >EFI/ubuntu/grub.cfg
    df -h /tmp/windows; cd /
}
"""
# Le partizioni che fa Windows 11 su un disco vuoto, con C: già rimpicciolita
PARTIZIONI = FIRMATI + r"""
modprobe nbd max_part=8; qemu-nbd -c /dev/nbd0 "$1"
trap 'cd /; umount /tmp/windows 2>/dev/null || true; qemu-nbd -d /dev/nbd0 >/dev/null; while pgrep -x qemu-nbd >/dev/null; do sleep 0.3; done' EXIT
udevadm settle; sleep 1
sgdisk -n 1:0:+100M -t 1:ef00 -c '1:EFI system partition' -n 2:0:+16M -t 2:0c01 -c '2:Microsoft reserved partition' \
       -n 3:0:+50G -t 3:0700 -c '3:Basic data partition' -n 4:-750M:0 -t 4:2700 /dev/nbd0 >/dev/null
partprobe /dev/nbd0; udevadm settle; sleep 2
mkfs.vfat -F 32 /dev/nbd0p1 >/dev/null; mkfs.ntfs -Q -L Windows /dev/nbd0p3 >/dev/null; mkfs.ntfs -Q /dev/nbd0p4 >/dev/null
mount /dev/nbd0p3 /tmp/windows; mkdir -p /tmp/windows/Windows/System32/config /tmp/windows/Users/Anna/Documents
head -c 600M /dev/urandom >/tmp/windows/Users/Anna/Documents/foto.bin; umount /tmp/windows
if [ "$2" = bitlocker ]; then
    curl -fsSL -o bitlk.tar.xz https://raw.githubusercontent.com/mbroz/cryptsetup/5884d43fca874a64d1fbab3e951ee30433d07133/tests/bitlk-images.tar.xz
    echo "68bf5669f777668112d497234ebe2166b5feaf0e33b206b095b917f82937bd30  bitlk.tar.xz" | sha256sum -c -
    tar -xJOf bitlk.tar.xz bitlk-images/bitlk-aes-xts-128.img | dd of=/dev/nbd0p3 bs=1M conv=fsync status=none
    blkid -p /dev/nbd0p3 | grep BitLocker
fi
mount /dev/nbd0p1 /tmp/windows; avvio_finto; head -c 28M /dev/urandom >/tmp/windows/EFI/Microsoft/Boot/Fonts/altro.ttf
umount /tmp/windows; sgdisk -p /dev/nbd0
"""
IMPRONTE = r"""
sha256sum /dev/nbd0p2 /dev/nbd0p3 /dev/nbd0p4; mount -o ro /dev/nbd0p1 /tmp/windows
(cd /tmp/windows; find EFI/Microsoft EFI/ubuntu -type f -exec sha256sum {} +) | sort -k2; umount /tmp/windows
"""


def impronta(file):
    return subprocess.run(["sha256sum", file], capture_output=True, text=True, check=True).stdout.split()[0]


class PC:
    def __init__(self):
        self.disco, self.variabili, self.passo = CARTELLA / "disco.qcow2", CARTELLA / "variabili.fd", 0
        # Quello che non va ma non impedisce di continuare
        self.difetti = []
        self.vero, self.windows = "nvidia" in ISO.name, CARTELLA / "windows.raw"
        self.cifrato = not self.vero and not scelte.accanto
        grande = "14G" if GUASTO == "spazio" else "140G" if scelte.accanto else "80G"
        subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", self.disco, grande], check=True)
        if scelte.accanto:
            fatto = subprocess.run(["sudo", "bash", "-c", PARTIZIONI + "echo IMPRONTE" + IMPRONTE, "_", self.disco, scelte.accanto], capture_output=True, text=True)
            print(fatto.stdout, fatto.stderr, flush=True)
            fatto.check_returncode()
            self.intatto = fatto.stdout.partition("IMPRONTE\n")[2]
        self.file_disco = self.disco
        if GUASTO == "disco":
            # Il file cresce mentre si scrive: da 5 GB in su, un punto ogni 40 MB risponde con un errore. Con un punto solo
            # capitava che non ci passasse nessuno
            regole = CARTELLA / "guasto.conf"
            regole.write_text("".join(f'[inject-error]\nevent = "{quando}"\nerrno = "5"\nsector = "{(5 * 2**30 + n * 40 * 10**6) // 512}"\n'
                                      for quando in ("write_aio", "pwritev") for n in range(25)))
            self.file_disco = f"blkdebug:{regole}:{self.disco}"
        if GUASTO == "chiavetta":
            with open(ISO, "r+b") as copia:
                for giga in (3.5, 4.5, 5.5, 6.5):
                    copia.seek(int(giga * 2**30))
                    copia.write(bytes(65536))
        shutil.copyfile(OVMF / "OVMF_VARS_4M.ms.fd", self.variabili)
        if self.vero:
            script = FIRMATI + r"""
truncate -s 4G "$1"
sgdisk -n 1:0:+200M -t 1:ef00 -n 2:0:+16M -t 2:0c01 -n 3:0:0 -t 3:0700 "$1" >/dev/null
giro=$(losetup --find --show --partscan "$1"); udevadm settle
mkfs.vfat -F 32 "${giro}p1" >/dev/null; mkfs.ntfs -Q -L Windows "${giro}p3" >/dev/null
mount "${giro}p1" /tmp/windows; avvio_finto; umount /tmp/windows; losetup -d "$giro"; chmod 666 "$1"
"""
            subprocess.run(["sudo", "bash", "-c", script, "_", self.windows], check=True)
            self.intatto = impronta(self.windows)

    def accendi(self, iso=None):
        spina = CARTELLA / "qmp"
        spina.unlink(missing_ok=True)
        comando = [
            "qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "4", "-m", "10240", "-display", "none",
            "-machine", "q35,smm=on", "-global", "driver=cfi.pflash01,property=secure,value=on",
            "-drive", f"if=pflash,format=raw,unit=0,readonly=on,file={OVMF}/OVMF_CODE_4M.ms.fd",
            "-drive", f"if=pflash,format=raw,unit=1,file={self.variabili}",
            "-device", f"virtio-vga,xres={LARGO},yres={ALTO}", "-device", "qemu-xhci", "-device", "usb-tablet", "-device", "usb-kbd",
            "-drive", f"if=none,id=d,format=qcow2,file={self.file_disco},cache=unsafe,discard=unmap",
            "-nic", "user,model=virtio-net-pci,id=cavo", "-device", "virtio-rng-pci", "-rtc", "base=utc",
            "-qmp", f"unix:{spina},server=on,wait=off",
            "-chardev", f"file,id=s,path={CARTELLA}/seriale.txt,append=on", "-serial", "chardev:s",
        ]
        if self.vero:
            comando += ["-device", "nvme,drive=d,serial=VUOTO,bootindex=1",
                        "-drive", f"if=none,id=w,format=raw,file={self.windows}", "-device", "nvme,drive=w,serial=WINDOWS"]
        else:
            # Il firmware di Ubuntu non vede il controller SCSI di VMware (pvscsi): questo fa la stessa parte
            comando += ["-device", "virtio-scsi-pci,id=scsi", "-device", "scsi-hd,drive=d,bus=scsi.0,bootindex=1"]
        if iso:
            # Quando dalla chiavetta si riavvia, il PC virtuale si spegne: la chiavetta va tolta
            comando += ["-no-reboot", "-drive", f"if=none,id=c,snapshot=on,format=raw,file={iso}",
                        "-device", ("usb-storage,removable=on" if self.vero else "ide-cd") + ",drive=c,bootindex=2"]
        if iso and scelte.internet == "wifi":
            comando += ["-nic", "user,model=virtio-net-pci,net=10.0.3.0/24,mac=52:54:00:00:03:01"]
        if iso and (scelte.aggiorna or scelte.internet == "wifi"):
            comando += ["-drive", f"if=none,id=a,readonly=on,format=raw,file={prepara_aggiunta()}", "-device", "ide-cd,drive=a,bus=ide.1"]
        self.qemu = subprocess.Popen(comando)
        for _ in range(100):
            time.sleep(0.2)
            try:
                self.spina = socket.socket(socket.AF_UNIX)
                self.spina.connect(str(spina))
                break
            except OSError:
                continue
        self.voce = self.spina.makefile("rw")
        self.voce.readline()
        self.qmp("qmp_capabilities")

    def qmp(self, comando, **dati):
        self.voce.write(json.dumps({"execute": comando, "arguments": dati}) + "\n")
        self.voce.flush()
        while True:
            risposta = json.loads(self.voce.readline() or '{"error": "spento"}')
            if "return" in risposta or "error" in risposta:
                return risposta

    def spegni(self):
        self.qmp("system_powerdown")
        try:
            self.qemu.wait(90)
        except subprocess.TimeoutExpired:
            self.qmp("quit")
            self.qemu.wait(20)

    def torna(self, scritta):
        """Dalla console alla scrivania, che sta nella prima o nella seconda."""
        for console in ("f1", "f2", "f1"):
            self.tasto("ctrl", "alt", console)
            time.sleep(6)
            if self.cerca(scritta):
                return
        raise SystemExit(f"non ritrovo la scrivania con «{scritta}»")

    def riavvia(self):
        """Torna alla finestra dell'installatore e preme Riavvio, come farebbe una persona."""
        self.torna("Installazione riuscita")
        self.premi("^Riavvio$")
        try:
            self.qemu.wait(300)
        except subprocess.TimeoutExpired:
            self.schermo("NON-RIAVVIA")
            raise SystemExit("il pulsante Riavvio non riavvia")

    def schermo(self, nome=None):
        file = CARTELLA / "schermo.png"
        self.qmp("screendump", filename=str(file), format="png")
        for _ in range(20):
            try:
                foto = Image.open(file).convert("RGB")
                break
            except (OSError, SyntaxError):
                time.sleep(0.2)
        if nome:
            self.passo += 1
            foto.save(CARTELLA / f"{self.passo:02}-{nome}.png")
        return foto

    def leggi(self, foto=None):
        """Le righe scritte sullo schermo, con il loro posto. Due letture: com'è, e guardando solo quanto ogni punto si
        stacca da quello che ha intorno, senza le cornici: così si ritrova anche il testo scuro di un pulsante chiaro."""
        grigia = cv2.cvtColor(np.asarray(foto or self.schermo()), cv2.COLOR_RGB2GRAY)
        doppia = (grigia.shape[1] * 2, grigia.shape[0] * 2)
        grande = cv2.resize(grigia, doppia, interpolation=cv2.INTER_CUBIC)
        stacco = cv2.absdiff(grande, cv2.resize(cv2.medianBlur(grigia, 15), doppia, interpolation=cv2.INTER_LINEAR))
        _, pezzi, misure, _ = cv2.connectedComponentsWithStats((stacco > 32).astype(np.uint8), connectivity=8)
        cornici = (misure[:, cv2.CC_STAT_HEIGHT] > 60) | (misure[:, cv2.CC_STAT_WIDTH] > 240)
        cornici[0] = False
        cornici = cv2.dilate(cornici[pezzi].astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        stacco = cv2.convertScaleAbs(np.where(cornici, 0, stacco), alpha=1.8)
        righe = []
        for prova in (cv2.normalize(grande, None, 0, 255, cv2.NORM_MINMAX), 255 - stacco):
            cv2.imwrite(str(CARTELLA / "lettura.png"), prova)
            tabella = subprocess.run(["tesseract", CARTELLA / "lettura.png", "-", "-l", "ita+eng", "--psm", "11", "tsv"],
                                     capture_output=True, text=True, check=True).stdout
            gruppi = {}
            for voce in csv.DictReader(tabella.splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE):
                if voce["text"].strip() and float(voce["conf"]) > 30:
                    gruppi.setdefault((voce["block_num"], voce["par_num"], voce["line_num"]), []).append(voce)
            for parole in gruppi.values():
                righe.append((" ".join(p["text"] for p in parole), parole))
        return righe

    def cerca(self, frase, ultima=False):
        """Il centro della prima (o dell'ultima, dall'alto) scritta che contiene la frase."""
        frase = INGLESE.get(frase, frase) if schermo_in == "en" else frase
        trovate = []
        for testo, parole in self.leggi():
            dove = re.search(frase, testo, re.I)
            if not dove:
                continue
            prima = testo[:dove.start()].count(" ")
            scelte = parole[prima:prima + dove.group().count(" ") + 1]
            sinistra, destra = min(int(p["left"]) for p in scelte), max(int(p["left"]) + int(p["width"]) for p in scelte)
            sopra, sotto = min(int(p["top"]) for p in scelte), max(int(p["top"]) + int(p["height"]) for p in scelte)
            trovate.append(((sinistra + destra) // 4, (sopra + sotto) // 4))
        trovate.sort(key=lambda punto: punto[1])
        return trovate[-1 if ultima else 0] if trovate else None

    def aspetta(self, frase, secondi, ultima=False):
        fine, ogni = time.time() + secondi, time.time() + 40
        while time.time() < fine:
            if self.qemu.poll() is not None:
                raise SystemExit("il PC virtuale si è spento da solo")
            if time.time() > ogni:
                self.schermo("intanto")
                ogni += 60
            punto = self.cerca(frase, ultima)
            if punto:
                dice(f"  vedo «{frase}» in {punto}")
                return punto
            time.sleep(2)
        self.schermo("BLOCCATO")
        dice("Sullo schermo leggo: " + " | ".join(testo for testo, _ in self.leggi()))
        self.diagnosi()
        raise SystemExit(f"non compare «{frase}» in {secondi} secondi")

    def muovi(self, x, y):
        assi = [{"type": "abs", "data": {"axis": asse, "value": valore}}
                for asse, valore in (("x", int(x * 32767 / LARGO)), ("y", int(y * 32767 / ALTO)))]
        self.qmp("input-send-event", events=assi)
        time.sleep(0.3)

    def clicca(self, x, y):
        self.muovi(x, y)
        for premuto in (True, False):
            self.qmp("input-send-event", events=[{"type": "btn", "data": {"down": premuto, "button": "left"}}])
            time.sleep(0.12)
        # Un pulsante con il mouse sopra cambia colore, e si legge peggio
        self.muovi(LARGO - 6, ALTO // 2)

    def premi(self, frase, secondi=60, ultima=False):
        dice(f"Premo «{frase}»")
        self.clicca(*self.aspetta(frase, secondi, ultima))
        time.sleep(2)

    def tasto(self, *nomi):
        self.qmp("send-key", keys=[{"type": "qcode", "data": nome} for nome in nomi], **{"hold-time": 60})
        time.sleep(0.15)

    def scrivi(self, testo):
        for lettera in testo:
            self.tasto(*SEGNI[schermo_in].get(lettera, ("shift", lettera.lower()) if lettera.isupper() else (lettera,)))

    def scrivi_due_volte(self, password):
        """La password e la conferma. Fra i due campi c'è il pulsante che la mostra."""
        self.scrivi(password)
        self.tasto("tab")
        self.tasto("tab")
        self.scrivi(password)
        self.tasto("tab")
        time.sleep(2)

    def da_root(self, *comandi):
        """Dalla chiavetta si entra come root senza password, da un'altra console. Quello che si manda a ttyS0 finisce in seriale.txt."""
        self.tasto("ctrl", "alt", "f3")
        time.sleep(4)
        for comando in ("root", *comandi):
            self.scrivi(comando)
            self.tasto("ret")
            time.sleep(4)

    def diagnosi(self):
        self.da_root("journalctl -b -p 4 --no-pager -n 150 > /dev/ttyS0", "systemctl --failed --no-pager > /dev/ttyS0",
                     "loginctl --no-pager > /dev/ttyS0", "ps -eo pid,user,args > /dev/ttyS0", "tail -n 80 /tmp/anaconda.log > /dev/ttyS0",
                     "tail -n 30 /tmp/anacoda_custom_logs/* > /dev/ttyS0")
        self.schermo("diagnosi")

    def diari(self):
        """Il diario dell'installazione, in diari.tgz: serve a capire com'è andata senza rifarla."""
        self.da_root("cd /tmp; journalctl -b --no-pager -o short-iso-precise > diario.log; "
                     "tar cz diario.log ks-script-neferos.log spia.log anacoda_custom_logs | base64 > /dev/ttyS0; echo finito > /dev/ttyS0")
        for _ in range(300):
            time.sleep(2)
            if self.qemu.poll() is not None:
                raise SystemExit("mentre copiavo i diari, il PC virtuale è ripartito da solo")
            scritto = (CARTELLA / "seriale.txt").read_text(errors="replace").replace("\r", "")
            if "\nfinito\n" in scritto:
                break
        else:
            self.schermo("diari-incompleti")
            dice(f"I diari non sono arrivati interi, il PC virtuale è: {self.qmp('query-status')}")
        codice = "".join(re.findall(r"^(?:H4sI)?[A-Za-z0-9+/=]{40,76}$", scritto[scritto.rfind("H4sI"):], re.M))
        (CARTELLA / "diari.tgz").write_bytes(base64.b64decode(codice[:len(codice) // 4 * 4]))


def cambia_lingua(pc, lingua):
    """L'ultimo pulsante della finestra di benvenuto porta il nome dell'altra lingua."""
    global schermo_in
    pc.premi({"it": r"\bItaliano\b", "en": r"\bEnglish\b"}[lingua], ultima=True)
    schermo_in = lingua
    # Se la scrivania non ripartisse da sola, qui si resterebbe davanti alla schermata di accesso
    pc.aspetta("Benvenuto in NeferOS|Continua lo stesso", 240)
    time.sleep(10)
    pc.schermo(f"adesso-{lingua}")
    if pc.cerca("standard folders|cartelle standard"):
        raise SystemExit("GNOME chiede che cosa fare delle cartelle personali: doveva pensarci neferos-lingua")


def benvenuto(pc, lingua=scelte.lingua):
    # La ISO Nvidia, senza una scheda Nvidia, prima avvisa: è giusto così
    pc.aspetta("Benvenuto in NeferOS|Continua lo stesso", 420)
    if lingua != schermo_in:
        time.sleep(6)
        pc.schermo("altra-lingua")
        # Chi preme per sbaglio deve poter tornare indietro
        for altra in ("en", "it", "en"):
            cambia_lingua(pc, altra)
    if pc.cerca("Continua lo stesso"):
        pc.schermo("avviso")
        pc.premi("Continua lo stesso")
        pc.aspetta("Benvenuto in NeferOS", 30)
    time.sleep(6)


def solo_wifi(pc):
    """Accende un router finto e stacca il cavo: da qui in poi Internet c'è solo per chi sceglie CasaMia e sa la password."""
    pc.da_root("mkdir -p /run/a; mount LABEL=AGGIUNTA /run/a; sh /run/a/wifi.sh")
    for _ in range(40):
        time.sleep(3)
        if "\nrouter acceso" in (CARTELLA / "seriale.txt").read_text(errors="replace").replace("\r", ""):
            break
    pc.qmp("set_link", name="cavo", up=False)
    pc.schermo("router")
    pc.torna("Installa NeferOS")


def internet(pc):
    """Con il cavo si va avanti, con il Wi-Fi si sceglie la rete: prima però la pagina deve dire quanto c'è da scaricare."""
    if scelte.internet == "wifi":
        pc.aspetta("Vuoi collegarti a Internet", 90)
        pc.schermo("wifi")
        pc.premi("CasaMia", 60)
        time.sleep(3)
        pc.scrivi(PASSWORD)
        pc.schermo("wifi-password")
        pc.tasto("ret")
    pc.aspetta("Sei collegato a" if scelte.internet == "wifi" else "Sei collegato con il cavo", 90)
    pc.schermo("internet")
    pc.aspetta("Il sistema e i programmi, al|già l.ultima", 240)
    if scelte.internet == "no":
        # L'interruttore sta in fondo alla riga
        _, y = pc.aspetta("Scarica gli aggiornamenti", 20)
        pc.clicca(LARGO // 2 + 225, y + 8)
        time.sleep(2)
    pc.schermo("internet-contato")
    pc.premi("^Continua$", ultima=True)


def aggiornamenti(pc):
    """Arrivano quando il resto è finito. Se la ISO è di oggi può non essercene nessuno."""
    pc.aspetta("Scarico gli aggiornamenti|Aggiorno i programmi|Installazione riuscita", 4500)
    pc.cercati = time.time()
    # Qui la rete e' veloce: per farla cadere, o per saltare, c'e' meno di un minuto
    time.sleep(12 if scelte.internet in ("si", "wifi") else 0)
    pc.schermo("aggiornamenti")
    if scelte.internet in ("cade", "torna"):
        pc.qmp("set_link", name="cavo", up=False)
        pc.aspetta("La rete non risponde", 120)
        pc.schermo("rete-caduta")
        if scelte.internet == "torna":
            pc.qmp("set_link", name="cavo", up=True)
            pc.aspetta("Preparo la versione nuova|Aggiorno i programmi", 1800)
            pc.schermo("rete-tornata")
    elif scelte.internet == "salta":
        pc.premi("Salta gli aggiornamenti")
        pc.schermo("saltati")


def installa(pc):
    dice("Accendo dalla ISO, con Secure Boot")
    pc.accendi(ISO)
    benvenuto(pc, "it" if scelte.aggiorna else scelte.lingua)
    pc.schermo("benvenuto")
    if scelte.aggiorna:
        pc.da_root("mkdir /run/a; mount LABEL=AGGIUNTA /run/a; sh /run/a/metti.sh")
        for _ in range(150):
            time.sleep(2)
            if "\naggiornata" in (CARTELLA / "seriale.txt").read_text(errors="replace").replace("\r", ""):
                break
        benvenuto(pc)
        pc.schermo("aggiornata")
    if scelte.accanto:
        # Nella scheda madre c'è già la voce di Windows, come in ogni PC dove è installato
        pc.da_root("efibootmgr -c -d /dev/sda -p 1 -L 'Windows Boot Manager' -l /EFI/Microsoft/Boot/bootmgfw.efi; efibootmgr -v")
        time.sleep(3)
        pc.schermo("voce-windows")
        pc.torna("Installa NeferOS")
    if scelte.internet == "wifi":
        solo_wifi(pc)
    pc.premi("Installa NeferOS", ultima=True)
    if scelte.accanto == "bitlocker":
        pc.aspetta("chiave di BitLocker", 60)
        pc.schermo("bitlocker")
        pc.premi("continua", ultima=True)
    internet(pc)
    pc.aspetta(r"\bAvanti\b", 240)
    pc.schermo("lingua")
    for _ in range(4):
        pc.premi(r"\bAvanti\b")
        time.sleep(6)
        pc.schermo("pagina")
        if pc.cerca("Destinazione"):
            break
    pc.aspetta("Destinazione", 60)
    # Con più dischi l'installatore non ne sceglie nessuno: bisogna indicare quello vuoto
    if pc.vero:
        pc.premi("Cambia destinazione")
        pc.schermo("dischi")
        pc.premi("85,9 GB")
        pc.schermo("disco-scelto")
        pc.premi(r"^Seleziona(?! la)\b", ultima=True)
    pc.schermo("metodo")
    pc.premi("Condividi il disco" if scelte.accanto else "intero disco")
    pc.schermo("metodo-scelto")
    pc.premi(r"\bAvanti\b")
    pc.aspetta("Cifra i miei dati", 90)
    if pc.cifrato:
        pc.premi("Cifra i miei dati")
        # Qui l'etichetta non porta nel campo, che è il prossimo passo di Tab
        pc.premi(r"^Password\b")
        pc.tasto("tab")
        pc.scrivi_due_volte(FRASE)
    pc.schermo("cifratura")
    pc.premi(r"\bAvanti\b")
    if GUASTO == "spazio":
        pc.aspetta("inferiore a quella necessaria", 120)
        pc.schermo("rifiutato")
        pc.qmp("quit")
        pc.qemu.wait(30)
        return
    # Un clic sull'etichetta porta il cursore nel suo campo
    pc.premi("Nome utente", 90)
    pc.schermo("utente")
    pc.scrivi(UTENTE)
    pc.tasto("tab")
    pc.scrivi_due_volte(PASSWORD)
    pc.schermo("utente-scritto")
    pc.premi(r"\bAvanti\b")
    pc.aspetta("Tipo di installazione", 90)
    pc.schermo("riepilogo")
    # Se sul disco c'è già qualcosa, chiede di confermare
    if pc.cerca("Capisco"):
        pc.premi("Capisco")
    pc.premi("Cancella i dati e installa|Installa$", ultima=True)
    time.sleep(15)
    pc.schermo("installa")
    # In fondo alla finestra deve comparire il riquadro con lo stato e la console
    pc.aspetta("Preparo il disco|Copio NeferOS", 120)
    if GUASTO:
        pc.aspetta(FERMA[GUASTO], 3600)
        time.sleep(5)
        pc.schermo("rotta")
        pc.diari()
        pc.qmp("quit")
        pc.qemu.wait(30)
        return
    inizio = time.time()
    if scelte.internet != "no":
        aggiornamenti(pc)
    pc.aspetta("Installazione riuscita", 4500)
    dice(f"Installata in {(time.time() - inizio) / 60:.0f} minuti")
    pc.aspetta("Enroll MOK", 60)
    pc.schermo("installata")
    # Chi si era allontanato la deve ritrovare così: se riparte da sola, la schermata blu non torna più
    for _ in range(9):
        time.sleep(20)
        if pc.qemu.poll() is not None:
            raise SystemExit("finita l'installazione, il PC virtuale è ripartito da solo")
        pc.schermo("attesa")
    if scelte.aggiorna:
        pc.diari()
    pc.qmp("set_link", name="cavo", up=True)
    pc.riavvia()


# Quando la scrivania è pronta, il sistema installato racconta sulla porta seriale com'è andata
RAPPORTO = r"""
for _ in $(seq 120); do pgrep -u prova -x "gnome-shell|plasmashell" >/dev/null && break; sleep 2; done; sleep 30
da_rimettere() { restorecon -iRnv /boot /etc /var 2>/dev/null | grep '^Would relabel'; }
{
    echo; echo INIZIO
    mokutil --sb-state; bootc status --format yaml | grep "image: "; bootc upgrade --check
    echo "Versioni: $(bootc status --format json | python3 -c 'import json, sys; s = json.load(sys.stdin)["status"]; print(*(f"{q}={s[q]["image"]["version"]}" for q in ("booted", "rollback") if s.get(q)))')"
    echo "Programmi da aggiornare: $(flatpak remote-ls --system --updates --columns=ref 2>/dev/null | wc -l)"; cat /proc/cmdline
    echo Aggiornamenti:; cat /var/log/anaconda/ks-script-neferos-aggiorna.log
    echo "Reti: $(nmcli -t -f NAME,TYPE con show | tr '\n' ' ')"; stat -c '%a %U %C %n' /etc/NetworkManager/system-connections/*
    echo "Password del Wi-Fi in: $(grep -rlsF "psk=$(sed -n 's/^psk=//p' /etc/NetworkManager/system-connections/CasaMia* 2>/dev/null | head -1)" /etc /root /boot /var/log /var/lib/neferos /var/lib/NetworkManager | tr '\n' ' ')"
    echo "Nei diari al suo posto: $(grep -rhoE 'psk=.{0,5}' /var/log/anaconda | sort | uniq -c | tr -s ' \n' ' ')"
    pgrep -u prova -l -x "gnome-shell|plasmashell|kwin_wayland"
    echo "SELinux: $(getenforce)"; echo "Nome: $(hostname)"; localectl status
    echo "Accensione: $(cat /var/lib/neferos/accensione.json 2>/dev/null)"
    echo "Ultimo controllo: $(stat -c '%a %U %C' /var/lib/neferos/controllato 2>/dev/null)"
    echo "Servizi nostri spenti: $(systemctl list-unit-files 'neferos*.service' --state=disabled --no-legend --plain | tr -s ' ' | cut -d' ' -f1 | tr '\n' ' ')"
    echo Servizi fermi:; systemctl --failed --no-legend --plain
    runuser -u prova -- env XDG_RUNTIME_DIR=/run/user/1000 systemctl --user --failed --no-legend --plain
    echo "App Flatpak: $(flatpak list --system --app --columns=application | wc -l)"
    echo Errori:; journalctl -b -p err --no-pager -o cat | grep -v "Failed to resolve group" | tail -n 25
    echo Fermati da SELinux:; journalctl -b _TRANSPORT=audit --no-pager -o cat | grep denied |
        sed -E 's/.*denied +//; s/ (pid|ino|dev|ses|permissive)=[^ ]*//g' | sort | uniq -c | sort -rn | head -n 25
    if [ ! -e /var/prova-rapporto ]; then
        # Il rimedio per chi ha installato da una ISO vecchia: deve bastare questo comando, e il PC deve ripartire
        echo "Etichette da rimettere: $(da_rimettere | wc -l)"; da_rimettere | grep -v " /var/lib/flatpak/" | head -n 60
        restorecon -iR /boot /etc /var
        echo "Dopo averle rimesse: $(da_rimettere | wc -l)"; da_rimettere | head -n 10; localectl status
        if [ "$ACCANTO" ]; then
            # Che cosa sa di Windows il sistema appena installato
            echo Accanto:; efibootmgr; timedatectl; df -h /boot/efi
            echo "Nel menu: $(grep -c -i windows /boot/grub2/grub.cfg)"; HOME=/root ujust regenerate-grub
            echo "Adesso: $(grep -c -i windows /boot/grub2/grub.cfg)"; grep -i ^menuentry /boot/grub2/grub.cfg
        fi
    fi
    echo FINE
} >/dev/ttyS0 2>&1
[ ! -e /var/prova-rapporto ] || exit 0
touch /var/prova-rapporto
if [ "$ACCANTO" ]; then
    # Si aggiorna, così il resto vale per l'immagine di adesso e non per quella della ISO, e riavvia in Windows con il comando di Bazzite
    sleep 20; bootc upgrade >/dev/ttyS0 2>&1; /usr/bin/boot-windows
fi
"""


def controlla_disco(pc):
    """Dentro il disco: il sistema segue l'immagine giusta, e ogni file ha la sua etichetta. Ci lascia anche il rapporto."""
    dice("Guardo dentro il disco")
    rapporto, etichette = CARTELLA / "rapporto.sh", CARTELLA / "etichette.txt"
    rapporto.write_text(f"ACCANTO={scelte.accanto}\n{RAPPORTO}")
    script = r"""
set -eu
modprobe nbd max_part=8; qemu-nbd -c /dev/nbd0 "$1"
trap 'cd /; umount -R /tmp/dentro 2>/dev/null || true; cryptsetup close aperto 2>/dev/null || true; qemu-nbd -d /dev/nbd0 >/dev/null; while pgrep -x qemu-nbd >/dev/null; do sleep 0.3; done' EXIT
udevadm settle; sleep 2; mkdir -p /tmp/dentro
cifrato=$(lsblk -rno PATH,FSTYPE /dev/nbd0 | awk '$2 == "crypto_LUKS" {print $1}')
if [ -n "$2" ]; then printf %s "$2" | cryptsetup open --key-file - "$cifrato" aperto; udevadm settle; else [ -z "$cifrato" ]; fi
lsblk -o NAME,FSTYPE,LABEL,SIZE /dev/nbd0
radice=$(lsblk -rno PATH,FSTYPE /dev/nbd0 | awk '$2 == "btrfs" {print $1}' | tail -1)
mount -o subvol=root "$radice" /tmp/dentro
mkdir -p /tmp/avvio; mount -o ro "$(lsblk -rno PATH,LABEL /dev/nbd0 | awk '$2 == "bazzite_xboot" {print $1}')" /tmp/avvio
# Con gli aggiornamenti le versioni sono due: si guarda quella che si avvia, la voce con il numero piu' alto
voce=$(ls /tmp/avvio/loader/entries/*.conf | sort -V | tail -n 1); grep -H ^options /tmp/avvio/loader/entries/*.conf
versione=$(readlink -f "/tmp/dentro$(grep -oP 'ostree=\K\S+' "$voce")"); umount /tmp/avvio
cat "$versione.origin"
cd "$versione"
grep -hE '^(PRETTY_NAME|ID|VARIANT_ID)=' usr/lib/os-release
grep -h ':1000:' etc/passwd; cat etc/locale.conf etc/vconsole.conf
# Prima del primo avvio, che qualcosa la sistema da solo. Qui SELinux non c'è, e restorecon non farebbe niente: setfiles sì
mount -o subvol=var "$radice" var; mount -o subvol=home "$radice" var/home
mount -o ro "$(lsblk -rno PATH,LABEL /dev/nbd0 | awk '$2 == "bazzite_xboot" {print $1}')" boot
chroot . setfiles -n -v /etc/selinux/targeted/contexts/files/file_contexts /boot /etc /var /var/home >"$4" 2>&1 || { tail -n 20 "$4"; exit 1; }
umount boot var/home var
cp "$3" etc/prova-rapporto.sh
cat >etc/systemd/system/prova-rapporto.service <<'FINE'
[Service]
ExecStart=/usr/bin/bash /etc/prova-rapporto.sh
[Install]
WantedBy=multi-user.target
FINE
mkdir -p etc/systemd/system/multi-user.target.wants
ln -sf ../prova-rapporto.service etc/systemd/system/multi-user.target.wants/
setfattr -h -n security.selinux -v system_u:object_r:etc_t:s0 etc/prova-rapporto.sh
setfattr -h -n security.selinux -v system_u:object_r:systemd_unit_file_t:s0 etc/systemd/system/{,multi-user.target.wants/}prova-rapporto.service
"""
    if scelte.accanto:
        script += "cd /; umount -R /tmp/dentro\nsgdisk -p /dev/nbd0; mkdir -p /tmp/windows; mount -o ro /dev/nbd0p1 /tmp/windows; df -h /tmp/windows; find /tmp/windows/EFI -type f; umount /tmp/windows\necho IMPRONTE" + IMPRONTE
    esito = subprocess.run(["sudo", "bash", "-c", script, "_", pc.disco, FRASE if pc.cifrato else "", rapporto, etichette],
                           capture_output=True, text=True)
    print(esito.stdout, esito.stderr, flush=True)
    if esito.returncode or SEGUE not in esito.stdout:
        raise SystemExit(f"il sistema installato non segue {SEGUE}")
    pc.versioni = len(re.findall(r"^/tmp/avvio/loader/entries/\S+:options ", esito.stdout, re.M))
    luogo, tastiera = LINGUE[scelte.lingua]
    if not re.search(rf'^LANG="?{luogo}\.', esito.stdout, re.M) or not re.search(rf'^KEYMAP="?{tastiera}"?$', esito.stdout, re.M):
        raise SystemExit(f"il sistema installato non parla {luogo}, o ha un'altra tastiera")
    sbagliate = re.findall(r"^Would relabel (.+) from (<no context>|\S+) to (\S+)$", etichette.read_text(errors="replace"), re.M)
    if sbagliate:
        for (dove, prima, dopo), quante in Counter(("/".join(file.split("/")[:5]), prima, dopo) for file, prima, dopo in sbagliate).most_common(60):
            print(f"{quante:7} {dove}  {prima} -> {dopo}", flush=True)
        pc.difetti.append(f"{len(sbagliate)} file con l'etichetta di SELinux sbagliata, il primo è {sbagliate[0][0]}")
    if scelte.accanto:
        if esito.stdout.partition("IMPRONTE\n")[2] != pc.intatto:
            raise SystemExit("l'installazione ha toccato Windows")
        dice("Windows è identico a prima: le sue partizioni e il suo avvio")
    if pc.vero:
        if impronta(pc.windows) != pc.intatto:
            raise SystemExit("l'installazione ha toccato il disco di Windows")
        dice("Il disco di Windows è identico a prima")


def entra(pc):
    pc.aspetta(rf"\b{UTENTE}\b", 420)
    time.sleep(8)
    pc.schermo("accesso")
    if "gnome" in IMMAGINE:
        # Con un utente solo GNOME mostra il suo nome, e Invio apre la casella della password
        pc.tasto("ret")
        time.sleep(3)
    pc.scrivi(PASSWORD)
    pc.schermo("password")
    pc.tasto("ret")


def uscita_dopo(quando):
    """Se la versione che c'è adesso è nata dopo quel momento. Capita quando si pubblica mentre una prova gira."""
    detto = subprocess.run(["skopeo", "inspect", "--no-tags", f"docker://{SEGUE}"], capture_output=True, text=True)
    print(detto.stderr, flush=True)
    return not detto.returncode and datetime.fromisoformat(json.loads(detto.stdout)["Created"]).timestamp() > quando


def primo_avvio(pc):
    dice("Riaccendo dal disco")
    pc.accendi()
    # La schermata blu: di partenza è scelta la prima voce, Continue boot, e quella giusta è la seconda
    pc.aspetta("Enroll MOK", 120)
    pc.schermo("schermata-blu")
    for poi in ("View key", "Enroll the key", "Password"):
        pc.tasto("down")
        time.sleep(0.5)
        pc.tasto("ret")
        pc.aspetta(poi, 30)
        pc.schermo("chiave")
    pc.scrivi("universalblue")
    pc.tasto("ret")
    pc.aspetta("Reboot", 30)
    pc.tasto("ret")
    dice("Chiave accettata, aspetto la schermata di accesso")
    alla_scrivania(pc)
    testo = rapporto(pc, 1)
    prima = testo.partition("\nEtichette da rimettere:")[0]
    esito = re.search(r"esito: (\w+)$", prima, re.M)
    versioni = re.search(r"^Versioni: booted=(\S+)(?: rollback=(\S+))?$", prima, re.M)
    aggiornata = scelte.internet in ("si", "torna", "wifi")
    atteso = {"no": None, "cade": "rete", "salta": "salta"}.get(scelte.internet, "fatto")
    if (esito and esito[1]) != atteso:
        pc.difetti.append(f"gli aggiornamenti durante l'installazione: {esito and esito[1]}, invece di {atteso}")
    if aggiornata and "No changes in" not in prima:
        if uscita_dopo(pc.cercati):
            dice("Mentre si installava è uscita una versione più nuova: quella del PC era l'ultima quando l'ha cercata")
        else:
            pc.difetti.append("al primo avvio il sistema non è l'ultimo")
    if aggiornata and not re.search(r"^Ultimo controllo: 644 root \S+:var_lib_t:\S+$", prima, re.M):
        pc.difetti.append("il sistema installato non sa di essere stato controllato: il Portale al primo accesso non può dire che è aggiornato")
    # Al primo avvio Bazzite prepara il PC e si fa un'altra copia della versione che gira: quella di prima non c'è più
    due = aggiornata and "è già l'ultima" not in prima
    if pc.versioni != 1 + due:
        pc.difetti.append(f"finita l'installazione le versioni sul disco erano {pc.versioni}, invece di {1 + due}")
    if not versioni or not aggiornata and versioni[2] not in (None, versioni[1]):
        pc.difetti.append(f"al primo avvio le versioni non sono quelle giuste: {versioni and versioni[0]}")
    if scelte.internet == "wifi" and not (re.search("^Reti: .*CasaMia:802-11-wireless", prima, re.M) and re.search(r"^600 root \S+:NetworkManager_etc_rw_t:\S+ .*CasaMia", prima, re.M)):
        pc.difetti.append("il Wi-Fi scelto nell'installatore non c'è nel sistema installato")
    if scelte.internet == "wifi" and not re.search(r"^Password del Wi-Fi in: /etc/NetworkManager/system-connections/CasaMia[^ /]*\.nmconnection *$", prima, re.M):
        pc.difetti.append("la password del Wi-Fi è finita anche dove non deve")
    for serve in ("^SELinux: Enforcing$", "^Nome: neferos$", rf"^ *X11 Layout: {LINGUE[scelte.lingua][1]}$", "^Servizi nostri spenti: *$"):
        if not re.search(serve, prima, re.M):
            pc.difetti.append(f"nel sistema appena installato non trovo «{serve}»")
    # Le immagini di prima il menu di accensione non ce l'hanno
    menu = re.search(r"^Accensione: (\{.*)$", testo, re.M)
    if menu and (scelte.accanto or pc.vero) and json.loads(menu[1])["chiede"] is (scelte.accanto == "bitlocker"):
        pc.difetti.append(f"il menu di accensione non è come dovrebbe: {menu[1]}")
    if scelte.accanto:
        accanto(pc)
    pc.spegni()
    if scelte.accanto == "windows":
        # Adesso gira l'immagine aggiornata, che alla prima accensione ha preparato il suo menu
        accensione(pc)
    if not scelte.accanto:
        dice("Riaccendo un'altra volta")
        pc.accendi()
        alla_scrivania(pc)
        rapporto(pc, 2)
        pc.spegni()
        if menu and pc.vero:
            accensione(pc)


def menu_di_accensione(pc):
    """Aspetta il nostro menu tenendo premuta la freccia: resta su dieci secondi, e leggere lo schermo a volte ne prende di più.
    Del titolo in inglese basta l'inizio: la I maiuscola di «What should I start?» sembra una riga dritta, e viene letta così."""
    for giro in range(180):
        pc.tasto("down")
        time.sleep(0.4)
        if giro % 6 == 5 and pc.cerca("Che cosa avvio|What should"):
            pc.tasto("home")
            time.sleep(1)
            return
    pc.schermo("SENZA-MENU")
    raise SystemExit("all'accensione non compare il menu di NeferOS")


def accensione(pc):
    """Con Windows sul PC, quando si accende si sceglie. Che NeferOS parta da sola si è già visto all'accensione prima."""
    dice("Riaccendo, e dal menu scelgo Windows")
    pc.accendi()
    menu_di_accensione(pc)
    pc.tasto("down")
    time.sleep(1)
    pc.schermo("menu-di-accensione")
    pc.tasto("ret")
    pc.aspetta("QUESTO E WINDOWS", 90)
    pc.schermo("windows-dal-menu")
    dice("Riaccendo, guardo le versioni di prima e torno a NeferOS")
    pc.qmp("system_reset")
    menu_di_accensione(pc)
    for tasto in ("end", "ret"):
        pc.tasto(tasto)
        time.sleep(1)
    pc.aspetta("Impostazioni del BIOS|BIOS settings", 30)
    pc.schermo("versioni-di-prima")
    pc.tasto("esc")
    pc.aspetta("Che cosa avvio|What should", 30)
    pc.tasto("home")
    pc.tasto("ret")
    pc.aspetta(rf"\b{UTENTE}\b", 300)
    pc.schermo("neferos-dal-menu")
    pc.spegni()


def alla_scrivania(pc):
    # La prima volta Bazzite prepara il PC e lo riavvia, quindi la password del disco si scrive più di una volta
    disco = "password del disco"
    while pc.cifrato:
        pc.aspetta(rf"\b{UTENTE}\b|{disco}|Riprova", 420)
        if pc.cerca("Riprova"):
            pc.schermo("RIFIUTATA")
            raise SystemExit("la password del disco non è stata accettata")
        if not pc.cerca(disco):
            break
        pc.schermo("disco")
        pc.scrivi(FRASE)
        pc.schermo("disco-scritta")
        pc.tasto("ret")
        time.sleep(12)
    entra(pc)


def rapporto(pc, avvio):
    """Che cosa racconta il sistema installato, a questo avvio. Quello che serve sempre ci deve essere."""
    for _ in range(200):
        time.sleep(3)
        rapporti = (CARTELLA / "seriale.txt").read_text(errors="replace").replace("\r", "").split("\nINIZIO\n")
        if len(rapporti) > avvio and "\nFINE\n" in rapporti[avvio]:
            break
    else:
        pc.schermo("SENZA-RAPPORTO")
        raise SystemExit("il sistema installato non racconta com'è andata")
    pc.schermo("scrivania")
    print(rapporti[avvio], flush=True)
    for serve in ("SecureBoot enabled", re.escape(SEGUE), "gnome-shell" if "gnome" in IMMAGINE else "plasmashell",
                  "No changes in|Update available"):
        if not re.search(serve, rapporti[avvio]):
            raise SystemExit(f"nel sistema installato non trovo «{serve}»")
    return rapporti[avvio]


def accanto(pc):
    """Windows deve partire da NeferOS, con il comando di Bazzite e con la voce del menu dei programmi, e dal menu di avvio."""
    dice("Aspetto che NeferOS si aggiorni e riavvii in Windows")
    pc.aspetta("QUESTO E WINDOWS", 2400)
    pc.schermo("windows-da-neferos")
    dice("Riaccendo e guardo il menu di avvio")
    pc.qmp("system_reset")
    for giro in range(60):
        pc.tasto("down")
        time.sleep(0.4)
        if giro % 6 == 5 and pc.cerca("GRUB version|Che cosa avvio|What should"):
            break
    # L'ultima voce apre le impostazioni UEFI, o nel nostro menu le versioni di prima. Windows sta subito sopra, e va cercato prima di
    # sceglierlo: scritto nero su bianco non si legge
    pc.tasto("end")
    time.sleep(1)
    pc.schermo("menu-di-avvio")
    # Con i caratteri di GRUB la prima lettera non sempre si legge
    if not pc.cerca("ndows Boot Man|Windows"):
        raise SystemExit("nel menu di avvio Windows non c'è")
    pc.tasto("up")
    pc.schermo("menu-windows")
    pc.tasto("ret")
    pc.aspetta("QUESTO E WINDOWS", 60)
    pc.schermo("windows-dal-menu")
    dice("Riaccendo, entro e cerco «Riavvia in Windows» fra i programmi")
    pc.qmp("system_reset")
    entra(pc)
    time.sleep(60)
    pc.tasto("meta_l")
    time.sleep(5)
    pc.scrivi("riavvia in windows")
    time.sleep(8)
    pc.schermo("cerca-windows")
    pc.tasto("ret")
    pc.aspetta("Riavviare in Windows|riavviato automaticamente", 60)
    pc.schermo("domanda-windows")
    pc.premi(r"\bRiavvia\b", ultima=True)
    pc.aspetta("QUESTO E WINDOWS", 300)
    pc.schermo("windows-dai-programmi")
    dice("Vale una volta sola: riaccendo, e deve ripartire NeferOS")
    pc.qmp("system_reset")
    pc.aspetta(rf"\b{UTENTE}\b", 420)


pc = PC()
try:
    installa(pc)
    if not GUASTO:
        controlla_disco(pc)
        primo_avvio(pc)
finally:
    if pc.qemu.poll() is None:
        pc.schermo("fine")
        pc.qmp("quit")
    for avanzo in ("disco.qcow2", "windows.raw", "schermo.png", "lettura.png", "variabili.fd"):
        (CARTELLA / avanzo).unlink(missing_ok=True)
if pc.difetti:
    raise SystemExit("Installata e riavviata, ma:\n- " + "\n- ".join(pc.difetti))
dice("Si è fermata, e ha detto perché" if GUASTO else "Tutto a posto: installata, riavviata, dentro")
