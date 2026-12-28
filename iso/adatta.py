#!/usr/bin/env python3
"""Prende l'installatore di Bazzite e lo fa diventare quello di NeferOS.

    adatta.py CARTELLA-INSTALLER

Di Bazzite resta tutto quello che conta: partizioni, avvio, chiave per Secure Boot, app Flatpak. Cambiano i nomi, i testi
in italiano e l'aspetto. Ogni cambiamento cerca il testo preciso di Bazzite: se un giorno Bazzite lo riscrive, la
costruzione si ferma qui, invece di fare una ISO a metà.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
DOVE = Path(sys.argv[1]).resolve()
SISTEMA = DOVE / "system_files"


def cambia(nome, *coppie):
    file = DOVE / nome
    testo = file.read_text()
    for vecchio, nuovo in coppie:
        if isinstance(vecchio, re.Pattern):
            testo, quanti = vecchio.subn(nuovo.replace("\\", r"\\") if not vecchio.groups else nuovo, testo)
        else:
            quanti, testo = testo.count(vecchio), testo.replace(vecchio, nuovo)
        if quanti != 1:
            sys.exit(f"{nome}: Bazzite ha cambiato l'installatore, questo pezzo c'è {quanti} volte:\n{vecchio}")
    file.write_text(testo)
    if testo.startswith("#!") and "bash" in testo.splitlines()[0]:
        subprocess.run(["bash", "-n", file], check=True)


# Le finestre degli script dell'installatore: titolo, icona e posto nel dock sono quelli di NeferOS
FINESTRA = ("runuser -u liveuser -- env XDG_RUNTIME_DIR=/run/user/$(id -u liveuser) systemd-run --user --quiet --wait --collect --pipe "
            """bash -c 'exec -a liveinst yad --title=NeferOS --window-icon=neferos-installa --center "$@"' _""")


def pezzo(inizio, fine):
    """Dalla riga che comincia con inizio a quella che è uguale a fine, comprese."""
    return re.compile(rf"^{re.escape(inizio)}.*?^{re.escape(fine)}\n", re.M | re.S)


cambia(
    "titanoboa_hook_preinitramfs.sh",
    ("'bazzite*'", "'neferos*'"),
)
cambia(
    "titanoboa_hook_postrootfs.sh",
    ("'bazzite*'", "'neferos*'"),
    # Il nome che l'installatore scrive nella finestra e nelle sue pagine. ID resta bazzite: con quello trova le sue regole
    (
        'echo "Bazzite release $VERSION_ID ($VERSION_CODENAME)" >/etc/system-release\n',
        """echo "NeferOS release $VERSION_ID" >/etc/system-release
sed -i -E 's/^(NAME|PRETTY_NAME)=.*/\\1="NeferOS"/' /usr/lib/os-release
grep -q '^NAME="NeferOS"$' /usr/lib/os-release
""",
    ),
    ("run0 --user=liveuser yad \\\n    --timeout=0 \\\n    --text-info", FINESTRA.replace("$", "\\$") + " \\\n    --timeout=0 \\\n    --text-info"),
    (
        '--text="An error occurred during installation. Please report this issue to the developers."',
        '--text="L\'installazione si è fermata per un errore. Questo è il suo diario: salvalo o fotografa le ultime righe."',
    ),
    # La schermata blu del riavvio la spiega il riquadro in fondo all'installatore (neferos-stato.html). La finestra di
    # Bazzite fermava l'installazione finché non la si chiudeva, e su KDE non si apriva
    ("%include /usr/share/anaconda/post-scripts/secureboot-docs.ks\n", ""),
    # %ksappend lo capisce solo chi installa dalla rete: dalla chiavetta la riga si salta, e di BitLocker non avvisava nessuno
    ("%ksappend /usr/share/anaconda/pre-scripts/detect-bitlocker.ks\n", "%include /usr/share/anaconda/pre-scripts/detect-bitlocker.ks\n"),
    # Il riquadro con i dati del PC sulla scrivania e lo sfondo di Bazzite
    (pezzo("# Install conky to display", "fi"), ""),
    (pezzo("(\n    wallpaper_url=", ")"), ""),
    # Nel dock della KDE: chi prova la chiavetta deve trovare subito l'installatore
    (
        pezzo("# Change default pins for KDE", "fi"),
        """# Nel dock: l'installatore per primo, e niente programmi che dalla chiavetta non servono
if [[ $desktop_env == kde ]]; then
    for layout in /usr/share/plasma/look-and-feel/org.neferos*/contents/layouts/org.kde.plasma.desktop-layout.js; do
        sed -i -e '/applications:\\(steam\\|net.lutris.Lutris\\|org.neferos.GamingCenter\\|virt-manager\\|io.github.kolunmi.Bazaar\\).desktop"/d' \\
            -e 's|^\\( *\\)"preferred://filemanager",$|\\1"applications:liveinst.desktop",\\n&|' "$layout"
        grep -q liveinst "$layout"
    done
    # Dalla chiavetta lo schermo non si blocca e il PC non si addormenta mentre installa
    printf '\\n[Daemon]\\nAutolock=false\\nLockOnResume=false\\n' >>/etc/xdg/kscreenlockerrc
    printf '[AC][Display]\\nTurnOffDisplayWhenIdle=false\\n\\n[AC][SuspendAndShutdown]\\nAutoSuspendAction=0\\n' >/etc/xdg/powerdevilrc
fi
""",
    ),
    (
        "# Install Gparted\n",
        """# Il riquadro in fondo all'installatore: che cosa sta facendo, quanto manca e la console
/usr/libexec/neferos-installazione --prepara "$imageref:$imagetag"

# L'installatore si chiama con il nome giusto
sed -i -E '/^(Name|Comment)\\[/d; s/^Name=.*/Name=Installa NeferOS/; s/^Comment=.*/Comment=Installa NeferOS su questo PC/; s/^Icon=.*/Icon=neferos-installa/' \\
    /usr/share/applications/liveinst.desktop

# Italiano da subito. La lingua del sistema installato si sceglie nella prima pagina dell'installatore
echo 'LANG=it_IT.UTF-8' >/etc/locale.conf
printf 'KEYMAP=it\\nXKBLAYOUT=it\\n' >/etc/vconsole.conf
mkdir -p /etc/X11/xorg.conf.d
printf 'Section "InputClass"\\n    Identifier "system-keyboard"\\n    MatchIsKeyboard "on"\\n    Option "XkbLayout" "it"\\nEndSection\\n' \\
    >/etc/X11/xorg.conf.d/00-keyboard.conf

# Install Gparted
""",
    ),
)
cambia(
    "system_files/shared/etc/anaconda/profile.d/bazzite.conf",
    # Mentre si installa servono più di 25 GB. Su un disco piccolo l'installazione si fermava dopo venti minuti, a disco già
    # cancellato: così invece l'installatore lo dice prima di toccarlo
    # Accanto a Windows si usa la sua partizione di avvio, che di solito è da 100 MB. A NeferOS ne servono 11, ma
    # l'installatore ne consiglia 500 e faceva comparire un avviso a tutti. Le altre misure sono quelle di Fedora
    ("\n[User Interface]\n", """
[Storage Constraints]
req_partition_sizes =
    / 40 GiB
min_partition_sizes =
    /         250 MiB
    /usr      250 MiB
    /tmp      50  MiB
    /var      384 MiB
    /home     100 MiB
    /boot     1 GiB
    /boot/efi 90  MiB

[User Interface]
"""),
)
cambia(
    "system_files/shared/usr/share/anaconda/post-scripts/install-flatpaks.ks",
    # Scriveva nel diario due righe per ogni file, la seconda un errore che non lo è: le etichette di SELinux non si possono
    # togliere, e le rimette a posto lo script dopo. Le decine di migliaia di righe ne facevano perdere altre
    ("rsync -aAXUHKP ", "rsync -aAXUHK --filter='-x security.selinux' --filter='-x system.*' --partial --info=stats1 "),
)
cambia(
    "build.sh",
    ('"Memory Test (memtest86+) (Turn off Secure Boot in BIOS/UEFI Firmware Settings)"',
     '"Prova della memoria (memtest86+, con Secure Boot spento)"'),
    # L'ora giusta gia' dalla chiavetta. Quella del sistema installato si sceglie nell'installatore
    ("# Set the timezone to UTC\n", ""),
    ("systemd-firstboot --timezone UTC", "systemd-firstboot --timezone Europe/Rome"),
)
cambia(
    "system_files/shared/usr/share/anaconda/pre-scripts/detect-bitlocker.ks",
    ("run0 --user=liveuser yad ", FINESTRA + " "),
    (
        pezzo('<span size="x-large">Windows Bitlocker', "Do you wish to continue?"),
        """<span size="x-large">Qui c'è Windows, protetto con BitLocker</span>

Puoi installare NeferOS lo stesso. I file di Windows restano dove sono,
se non scegli di cancellare il suo disco.

Prima salva la <b>chiave di ripristino</b>: Windows può chiederla al
prossimo avvio. Di solito è nel tuo account Microsoft: inquadra il
codice con il telefono.
""",
    ),
    # Bazzite mandava a una pagina su come spegnere BitLocker, e la finestra spariva dopo dieci secondi
    ("https://www.wikihow.com/Turn-Off-BitLocker", "https://aka.ms/myrecoverykey"),
    ("--timeout=10 ", "--timeout=300 "),
    ('--button="Yes, I\'m aware, continue":0 --button="Cancel installation":10', '--button="Ce l\'ho, continua":0 --button="Annulla":10'),
)
cambia(
    "system_files/shared/usr/bin/bootloader_restore",
    ('_APP_NAME="Bazzite Bootloader Restoring Tool"', '_APP_NAME="Ripara l\'avvio di NeferOS"'),
    (
        re.compile(r'--text="Double-click the disk where you installed Bazzite:"(.*?)"Device"(.*?)"Size"(.*?)"Model"', re.S),
        r'--text="Doppio clic sul disco dove hai installato NeferOS:"\1"Disco"\2"Spazio"\3"Modello"',
    ),
    (
        re.compile(r'--text="Double-click the XBOOT partition:"(.*?)"Device"(.*?)"Label"(.*?)"Size"', re.S),
        r'--text="Doppio clic sulla partizione bazzite_xboot:"\1"Partizione"\2"Nome"\3"Spazio"',
    ),
    ("You must select an XBOOT partition.", "Va scelta la partizione bazzite_xboot."),
    ("This will restore the boot in the device $DISK_PATH, using $xboot_dev as the XBOOT partition. Proceed?",
     "Rimetto a posto l'avvio su $DISK_PATH, usando $xboot_dev. Procedo?"),
    ("Press Enter to close this window...", "Premi Invio per chiudere questa finestra..."),
    ('--text "Bootloader restored successfully."', '--text "Avvio riparato: ora puoi riavviare."'),
)
cambia(
    "system_files/shared/usr/share/applications/bazzite_bootloader_restoring_tool.desktop",
    ("\nName=Bazzite Bootloader Restoring Tool BETA\n", "\nName=Ripara l'avvio di NeferOS\n"),
    ("\nComment=Restore the bootloader of an installation if has been overriden by Windows\n",
     "\nComment=Rimette a posto l'avvio, se Windows lo ha sostituito\n"),
)

for avanzo in ("shared/usr/share/conky", "overrides/usr/libexec/ublue-motd", "overrides/usr/share/ublue-os",
               "overrides/usr/share/icons", "kde/usr/share/plasma"):
    if not (SISTEMA / avanzo).exists():
        sys.exit(f"Bazzite ha spostato {avanzo}")
    shutil.rmtree(SISTEMA / avanzo) if (SISTEMA / avanzo).is_dir() else (SISTEMA / avanzo).unlink()
shutil.copytree(QUI / "live", SISTEMA, dirs_exist_ok=True)
shutil.copyfile(QUI / "iso.yaml", DOVE / "iso.yaml")

# Il nome di Bazzite resta solo dove serve a far funzionare le cose
RESTA = ("bazzite.conf", "bazzite_xboot", "bazzite-detect-nvidia", "bootloader_restore", "bazzite_bootloader", "docs.bazzite.gg",
         "bazzite-hardware-setup", "bazzite-flatpak-manager", "bazzite-user-setup", "bazzite-steam", "ublue-os/bazzite", "=bazzite")
for file in DOVE.rglob("*"):
    if file.is_file() and not any(nome in file.name for nome in RESTA) and file.suffix in {".sh", ".ks", ".yaml", ".override", ".conf"}:
        for numero, riga in enumerate(file.read_text().splitlines(), 1):
            if "bazzite" in riga.lower() and not riga.lstrip().startswith("#") and not any(nome in riga for nome in RESTA):
                sys.exit(f"{file.relative_to(DOVE)}:{numero}: qui si legge ancora Bazzite: {riga.strip()}")
print("Installatore adattato a NeferOS")
