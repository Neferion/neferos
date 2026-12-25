"""Regola del progetto: le app native di Bazzite non si toccano. Si può solo aggiungere accanto.

  prima   segna com'è ogni programma, comando, servizio e voce di menu della base
  dopo    controlla che ci siano ancora tutti, identici; se no la build si ferma

Un aggiornamento automatico costruisce una NeferOS nuova senza che nessuno guardi: la regola deve
valere anche allora. Le poche cose di Bazzite che cambiamo apposta stanno in APPOSTA, col motivo."""

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SEGNATO = Path("/tmp/native.json")
CARTELLE = (
    "/usr/bin", "/usr/libexec", "/usr/lib/systemd/system", "/usr/lib/systemd/user",
    "/usr/share/applications", "/usr/share/kglobalaccel", "/usr/share/plasma/plasmoids",
    "/usr/share/plasma-systemmonitor", "/usr/share/kio", "/usr/share/ublue-os",
    "/usr/share/gnome-shell/extensions", "/etc/dconf/db/distro.d",
)
APPOSTA = {
    "/usr/libexec/ublue-motd": "il saluto del terminale è quello di NeferOS",
    "/usr/libexec/bazzite-hardware-setup": "il nome del PC è neferos",
    "/usr/share/ublue-os/justfile": "in fondo una riga aggiunge i comandi di NeferOS",
    "/usr/share/ublue-os/announcements/fcitx5-flatpak.msg.json": "avviso per chi scrive in cinese, compariva a tutti",
    "/usr/share/applications/mimeinfo.cache": "indice che si rifà quando si aggiunge un programma",
}
# Bazzite DX lo toglie allo stesso modo prima di installare QEMU
PACCHETTI_APPOSTA = {"mesa-libOpenCL"}
ITALIANO = re.compile(rb"(?m)^(Name|GenericName|Comment|Keywords)\[it\]=.*\n")


def impronta(file):
    if file.is_symlink():
        return "collegamento a " + os.readlink(file)
    dati = file.read_bytes()
    # In una voce di menu si può aggiungere il testo in italiano: tutto il resto deve restare uguale
    if file.suffix == ".desktop":
        dati = ITALIANO.sub(b"", dati)
    return hashlib.sha256(dati).hexdigest()


def guarda():
    file = {}
    for cartella in CARTELLE:
        for dove, _cartelle, nomi in os.walk(cartella):
            for percorso in (Path(dove, nome) for nome in nomi):
                if percorso.is_symlink() or percorso.is_file():
                    file[str(percorso)] = impronta(percorso)
    elenco = subprocess.run(["rpm", "-qa", "--qf", "%{NAME}\t%{ARCH} %{EPOCHNUM}:%{VERSION}-%{RELEASE}\n"],
                            capture_output=True, text=True, check=True).stdout
    pacchetti = {}
    for riga in elenco.splitlines():
        nome, versione = riga.split("\t")
        pacchetti.setdefault(nome, []).append(versione)
    return {"file": file, "pacchetti": {nome: sorted(versioni) for nome, versioni in pacchetti.items()}}


def main():
    ora = guarda()
    if sys.argv[1] == "prima":
        SEGNATO.write_text(json.dumps(ora))
        print(f"Segnati {len(ora['file'])} file e {len(ora['pacchetti'])} pacchetti di Bazzite.")
        return 0
    prima = json.loads(SEGNATO.read_text())
    errori = []
    for nome, versioni in prima["pacchetti"].items():
        nuove = ora["pacchetti"].get(nome)
        if nuove is None and nome not in PACCHETTI_APPOSTA:
            errori.append(f"tolto il pacchetto {nome}")
        elif nuove and nuove != versioni:
            # Succede se un nostro pacchetto ne vuole uno più nuovo: va saputo, ma non è un guasto
            print(f"::warning::{nome} ha cambiato versione: {', '.join(versioni)} -> {', '.join(nuove)}")
    for percorso, com_era in prima["file"].items():
        com_e = ora["file"].get(percorso)
        if com_e == com_era:
            continue
        cosa = "tolto" if com_e is None else "cambiato"
        if percorso in APPOSTA:
            print(f"{cosa} apposta: {percorso} ({APPOSTA[percorso]})")
        else:
            errori.append(f"{cosa} {percorso}")
    for errore in errori:
        print(f"ERRORE: app di Bazzite, {errore}", file=sys.stderr)
    if not errori:
        print(f"App di Bazzite: {len(prima['file'])} file e {len(prima['pacchetti'])} pacchetti al loro posto.")
    return bool(errori)


sys.exit(main())
