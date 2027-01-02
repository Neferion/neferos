#!/usr/bin/env python3
"""Prende l'installatore di Bazzite e lo fa diventare quello di NeferOS.

    adatta.py CARTELLA-INSTALLER

Di Bazzite resta tutto quello che conta: partizioni, avvio, chiave per Secure Boot, app Flatpak. Cambiano i nomi, i testi
in italiano e in inglese, e l'aspetto. Ogni cambiamento cerca il testo preciso di Bazzite: se un giorno Bazzite lo riscrive, la
costruzione si ferma qui, invece di fare una ISO a metà.
"""
import ast
import json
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
FINESTRA = """run0 --user=liveuser bash -c 'exec -a liveinst yad --title=NeferOS --window-icon=neferos-installa --center "$@"' _"""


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
/usr/libexec/neferos-riserbo
""",
    ),
    # La chiave che il PC dovrà accettare per Secure Boot è quella con cui è firmato il kernel dell'immagine: si prende da lì, non da Internet
    ('curl -Lo /usr/share/ublue-os/sb_pubkey.der "$sbkey"\n', "cp /etc/pki/akmods/certs/akmods-ublue.der /usr/share/ublue-os/sb_pubkey.der\n"),
    ("run0 --user=liveuser yad \\\n    --timeout=0 \\\n    --text-info", FINESTRA.replace("$", "\\$") + " \\\n    --timeout=0 \\\n    --text-info"),
    (
        '--text="An error occurred during installation. Please report this issue to the developers."',
        '--text="L\'installazione si è fermata per un errore. Questo è il suo diario: salvalo o fotografa le ultime righe.\\n'
        'The installation stopped because of an error. This is its log: save it, or take a photo of the last lines."',
    ),
    # La schermata blu del riavvio la spiega il riquadro in fondo all'installatore (neferos-stato.html). La finestra di
    # Bazzite fermava l'installazione finché non la si chiudeva, e su KDE non si apriva
    ("%include /usr/share/anaconda/post-scripts/secureboot-docs.ks\n", ""),
    # Con la ISO di un'altra scheda video, il PC installato passa da solo all'edizione giusta
    ("# Must run last because set-kargs writes a new bootversion.\n",
     "%include /usr/share/anaconda/post-scripts/neferos-edizione.ks\n# Must run last because set-kargs writes a new bootversion.\n"),
    # E se c'è Internet si aggiorna prima ancora di accendersi. Dopo quello che "deve" essere l'ultimo: la versione nuova ne prende i risultati
    ("%include /usr/share/anaconda/post-scripts/set-vconsole-keymap.ks\n",
     "%include /usr/share/anaconda/post-scripts/set-vconsole-keymap.ks\n%include /usr/share/anaconda/post-scripts/neferos-aggiorna.ks\n"),
    # Di BitLocker avvisa neferos-installa, prima di aprire l'installatore
    (pezzo("# Check if there is a BitLocker partition", "%ksappend /usr/share/anaconda/pre-scripts/detect-bitlocker.ks"), ""),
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
sed -i -E -e '/^(Name|Comment)\\[/d; s/^Name=.*/Name=Install NeferOS\\nName[it]=Installa NeferOS/; s/^Comment=.*/Comment=Install NeferOS on this PC\\nComment[it]=Installa NeferOS su questo PC/' \\
    -e 's/^Icon=.*/Icon=neferos-installa/; s|^Exec=liveinst$|Exec=/usr/libexec/neferos-installa|' /usr/share/applications/liveinst.desktop
grep -qx 'Name\\[it\\]=Installa NeferOS' /usr/share/applications/liveinst.desktop
grep -qx 'Exec=/usr/libexec/neferos-installa' /usr/share/applications/liveinst.desktop

# Italiano da subito, con la sua tastiera. All'inglese si passa dalla prima finestra: ci pensa neferos-lingua. La lingua del
# sistema installato si sceglie nella prima pagina dell'installatore, che si apre su quella della chiavetta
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
    "system_files/shared/usr/share/anaconda/post-scripts/restore-selinux-labels.ks",
    # Qui dentro /sys/fs/selinux non c'è, e restorecon allora esce senza fare niente e senza dirlo. Restavano sbagliate 149 mila
    # etichette, anche quelle delle password e della tastiera: da NeferOS la tastiera poi non si poteva più cambiare. setfiles
    # lavora lo stesso. Non passa da un disco all'altro, quindi glieli si dice tutti
    (re.compile(r"\A.*\Z", re.S), r"""%post --erroronfail --interpreter=/usr/bin/bash --log=/tmp/anacoda_custom_logs/restore-selinux-labels.log
# L'installatore non chiede il nome del PC, e quello che ci lascia può venire dal router. Si cambia poi dalle Impostazioni
echo "nome lasciato dall'installatore: $(cat /etc/hostname 2>/dev/null)"
echo neferos >/etc/hostname

# I diari dell'installazione arrivano dopo: la loro cartella prende l'etichetta adesso
mkdir -p /var/log/anaconda
contesti=/etc/selinux/targeted/contexts/files/file_contexts
for posto in /etc $(findmnt --raw --noheadings --output TARGET --types btrfs,ext4,xfs | grep -E '^/(boot|var)(/|$)' | sort -u); do
    echo "$posto"
    setfiles "$contesti" "$posto" || echo "neferos: su $posto qualche etichetta non si può mettere"
done
echo "sbagliate, dopo: $(setfiles -n -v "$contesti" /etc /var 2>/dev/null | grep -c 'Would relabel')"
%end
"""),
)
cambia(
    "build.sh",
    ('"Memory Test (memtest86+) (Turn off Secure Boot in BIOS/UEFI Firmware Settings)"',
     '"Prova della memoria / Memory test (Secure Boot off)"'),
    # L'ora giusta gia' dalla chiavetta. Quella del sistema installato si sceglie nell'installatore
    ("# Set the timezone to UTC\n", ""),
    ("systemd-firstboot --timezone UTC", "systemd-firstboot --timezone Europe/Rome"),
)
cambia(
    "system_files/shared/usr/bin/bootloader_restore",
    ('_APP_NAME="Bazzite Bootloader Restoring Tool"',
     'source /usr/share/neferos/lingua.sh\n_APP_NAME=$(dico "Ripara l\'avvio di NeferOS" "Repair NeferOS startup")'),
    (
        re.compile(r'--text="Double-click the disk where you installed Bazzite:"(.*?)"Device"(.*?)"Size"(.*?)"Model"', re.S),
        r'--text="$(dico "Doppio clic sul disco dove hai installato NeferOS:" "Double-click the disk where you installed NeferOS:")"'
        r'\1"$(dico Disco Disk)"\2"$(dico Spazio Size)"\3"$(dico Modello Model)"',
    ),
    (
        re.compile(r'--text="Double-click the XBOOT partition:"(.*?)"Device"(.*?)"Label"(.*?)"Size"', re.S),
        r'--text="$(dico "Doppio clic sulla partizione bazzite_xboot:" "Double-click the bazzite_xboot partition:")"'
        r'\1"$(dico Partizione Partition)"\2"$(dico Nome Name)"\3"$(dico Spazio Size)"',
    ),
    # Se la partizione di avvio non c'è più
    ("The EFI system partition on $DISK_PATH is not found, but it *might* be recoverable. Proceed?",
     '$(dico "Su $DISK_PATH la partizione di avvio non c\'è più, ma forse si può recuperare. Procedo?" '
     '"The boot partition on $DISK_PATH is gone, but it may be recoverable. Proceed?")'),
    ("EFI partition not found and recreation is not confirmed. No change has been performed on disk.",
     '$(dico "La partizione di avvio non c\'è, e senza non posso riparare niente. Il disco è rimasto com\'era." '
     '"The boot partition is missing, and nothing can be repaired without it. The disk was not changed.")'),
    ("Attempting a direct partition recovery. Type 'y' and press enter in terminal window, when the prompt shows up.",
     '$(dico "Provo a recuperarla. Quando nella finestra del terminale compare la domanda, scrivi y e premi Invio." '
     '"Trying to recover it. When the question appears in the terminal window, type y and press Enter.")'),
    ("Parted is unable to recreate the ESP.", '$(dico "La partizione di avvio non si recupera." "The boot partition can\'t be recovered.")'),
    ("You must select an XBOOT partition.", '$(dico "Va scelta la partizione bazzite_xboot." "You need to choose the bazzite_xboot partition.")'),
    ("This will restore the boot in the device $DISK_PATH, using $xboot_dev as the XBOOT partition. Proceed?",
     '$(dico "Rimetto a posto l\'avvio su $DISK_PATH, usando $xboot_dev. Procedo?" "This repairs startup on $DISK_PATH, using $xboot_dev. Proceed?")'),
    # Qui il testo sta in un altro programma, che dico non ce l'ha
    ("Press Enter to close this window...", "Premi Invio per chiudere / Press Enter to close "),
    ('--text "Bootloader restored successfully."',
     '--text "$(dico "Avvio riparato: ora puoi riavviare." "Startup repaired: you can restart now.")"'),
)
cambia(
    "system_files/shared/usr/share/applications/bazzite_bootloader_restoring_tool.desktop",
    ("\nName=Bazzite Bootloader Restoring Tool BETA\n", "\nName=Repair NeferOS startup\nName[it]=Ripara l'avvio di NeferOS\n"),
    ("\nComment=Restore the bootloader of an installation if has been overriden by Windows\n",
     "\nComment=Repairs startup if Windows has replaced it\nComment[it]=Rimette a posto l'avvio, se Windows lo ha sostituito\n"),
)

for avanzo in ("shared/usr/share/conky", "overrides/usr/libexec/ublue-motd", "overrides/usr/share/ublue-os",
               "overrides/usr/share/icons", "kde/usr/share/plasma"):
    if not (SISTEMA / avanzo).exists():
        sys.exit(f"Bazzite ha spostato {avanzo}")
    shutil.rmtree(SISTEMA / avanzo) if (SISTEMA / avanzo).is_dir() else (SISTEMA / avanzo).unlink()
shutil.copytree(QUI / "live", SISTEMA, dirs_exist_ok=True)

# Il riquadro dell'installatore e la pagina Internet: ogni frase deve avere la sua in inglese, e niente avanzi
frasi = {nodo.args[0].value for nome in ("installazione", "internet") for nodo in ast.walk(ast.parse((SISTEMA / f"shared/usr/libexec/neferos-{nome}").read_text()))
         if isinstance(nodo, ast.Call) and getattr(nodo.func, "id", "") == "dico"}
parole = json.loads((SISTEMA / "shared/usr/share/neferos/installatore/inglese.json").read_text())
if diverse := frasi ^ {frase for gruppo in parole.values() for frase in gruppo}:
    sys.exit("installatore: frasi che non ci sono in tutte e due le lingue:\n" + "\n".join(sorted(diverse)))
# lingua.py legge i file di tutti i nostri programmi insieme: la stessa frase non può avere due traduzioni
nostre = {frase: detta for gruppo in parole.values() for frase, detta in gruppo.items()}
for file in (QUI.parent / "system_files/usr/share/neferos").glob("*/inglese.json"):
    for frase, detta in (coppia for gruppo in json.loads(file.read_text()).values() for coppia in gruppo.items()):
        if nostre.get(frase, detta) != detta:
            sys.exit(f"installatore: «{frase}» qui è «{nostre[frase]}», e in {file.parent.name} «{detta}»")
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
