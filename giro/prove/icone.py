"""Le icone sul desktop a scelta, come su Windows: si mettono dal Portale, si aprono con il mouse, restano dopo il riavvio e si tolgono, e
quello che c'era resta com'era. Poi "Desktop pulito" con le icone di Steam, e la pagina Questo PC con altri tre dischi."""
import json
import subprocess
import time

from prove.pagina import con_la_password

CHIUDI = "pkill -f 'bin/neferos-(portale|gaming-center)'; pkill -x 'dolphin|nautilus|systemsettings|kate'; sleep 1; true"
DISCHI, PEZZI = {"giochi": "20G", "windows": "30G", "chiavetta": "4G"}, []
for nome, grande in DISCHI.items():
    subprocess.run(["truncate", "-s", grande, f"/mnt/giro/{nome}.raw"], check=True)
    PEZZI += ["-drive", f"if=none,id={nome},format=raw,file=/mnt/giro/{nome}.raw,discard=unmap",
              "-device", f"usb-storage,drive={nome},removable=on" if nome == "chiavetta" else f"virtio-blk-pci,drive={nome},serial={nome}"]
QUALI = ("computer", "utente", "documenti", "scaricati", "immagini", "musica", "video", "rete", "cestino", "gaming-center", "portale")
FINESTRE = "pgrep -u $UID -af 'neferos-portale|neferos-gaming-center|dolphin|nautilus|kate' | grep -vE 'pgrep|kioworker' | cut -c1-150; true"


def metti(pc, a, quali, accese, titolo):
    a.racconta(titolo, pc.python(f"import scrivania\nfor q in {quali!r}: scrivania.metti(q, {accese})\nprint(sorted(scrivania.scelte()))"))


def cartella(pc):
    return pc.persona('ls -la "$(xdg-user-dir DESKTOP)" | tail -n +4; cat ~/.config/neferos/sul-desktop 2>/dev/null; true')[1]


def prova(pc, a):
    pc.persona(CHIUDI)
    pc.apri("gnome-session-inhibit --inhibit idle sleep infinity" if a.GNOME else "kde-inhibit --power --screenSaver sleep infinity")
    pc.fuori_dai_piedi()
    # Una cosa della persona, che non si deve muovere
    pc.persona('echo "da non toccare" >"$(xdg-user-dir DESKTOP)/Appunti.txt"')
    prima = cartella(pc)
    pc.foto("desktop-prima", 3)
    pc.apri("neferos-portale --sezione aspetto")
    pc.foto("portale-aspetto", 12)
    metti(pc, a, ("computer", "documenti", "cestino", "gaming-center"), True, "quattro icone")
    pc.foto("portale-con-quattro", 4)
    pc.persona(CHIUDI)
    pc.foto("desktop-con-quattro", 4)
    metti(pc, a, QUALI, True, "tutte")
    pc.foto("desktop-con-tutte", 6)
    print(cartella(pc), flush=True)
    if not a.GNOME:
        a.racconta("in colonna", pc.persona("grep -nE 'arrangement|sortMode|positions' ~/.config/plasma-org.kde.plasma.desktop-appletsrc | cut -c1-400"), False)

    # Il primo posto in alto a sinistra, e quello sotto. Un clic la sceglie soltanto, due la aprono
    for n, (x, y) in enumerate(((62, 92), (62, 204)) if a.GNOME else ((60, 85), (60, 190))):
        pc.clic(x, y)
        time.sleep(4)
        una = pc.persona(FINESTRE)[1]
        pc.foto(f"icona-{n + 1}-scelta", 0)
        pc.clic(x, y, 2)
        pc.foto(f"icona-{n + 1}-aperta", 9)
        due = a.racconta(f"icona {n + 1}: con un clic «{una}», con due", pc.persona(FINESTRE))
        if una or not due.strip():
            a.difetti.append(f"icona {n + 1}: con un clic si apre «{una}», con due «{due}»")
        pc.persona(CHIUDI)
    pc.clic(62, 92, 1, "right")
    pc.foto("tasto-destro", 3)
    pc.tasti("esc")
    # KDE le lascia spostare: resta dove la si mette, anche dopo il riavvio
    if not a.GNOME:
        pc.trascina((168, 68), (1400, 500))
        pc.fuori_dai_piedi()
        pc.foto("trascinata", 4)
        a.racconta("dove sono", pc.persona("grep -nE 'arrangement|sortMode|positions' ~/.config/plasma-org.kde.plasma.desktop-appletsrc | cut -c1-900; grep -q 'sortMode=-1' ~/.config/plasma-org.kde.plasma.desktop-appletsrc"))

    # Con il cestino pieno il disegno cambia. Poi nell'altro stile e di giorno, che e' dove un nome bianco si potrebbe non leggere
    pc.persona('echo via >/tmp/via.txt; cp /tmp/via.txt ~/via.txt; gio trash ~/via.txt')
    a.racconta("WhiteSur di giorno", pc.python("import pc\npc.metti_tema('whitesur', 'giorno')", 200))
    pc.foto("desktop-whitesur-giorno", 9)
    a.racconta("NeferOS di notte", pc.python("import pc\npc.metti_tema('neferos', 'notte')", 200))
    pc.persona("gio trash --empty")
    pc.foto("desktop-notte", 9)

    # Buttata via dal desktop, il Portale lo sa
    if not a.GNOME:
        a.racconta("tolta a mano", pc.python("import scrivania\nscrivania._nostre()['rete'].unlink()\nprint(sorted(scrivania.scelte())); assert 'rete' not in scrivania.scelte()"))
        pc.foto("desktop-senza-rete", 4)

    # Le icone che mette Steam si tolgono, le nostre e quelle della persona no
    a.racconta("Desktop pulito", pc.python("""
import bazzite, scrivania, sistema
cartella = scrivania._sul_desktop()
(cartella / "Un gioco.desktop").write_text("[Desktop Entry]\\nName=Un gioco\\nComment=Play this game on Steam\\nExec=steam steam://rungameid/620\\nType=Application\\n")
(cartella / "Mio.desktop").write_text("[Desktop Entry]\\nName=Mio\\nComment=Mio\\nExec=true\\nType=Application\\n")
azione, compito = bazzite.leggi()["steam-icons"], sistema.in_silenzio()
bazzite.fai(compito, azione, "remove")
print(sorted(f.name for f in cartella.iterdir()))
assert not (cartella / "Un gioco.desktop").exists() and (cartella / "Mio.desktop").exists() and (cartella / "Appunti.txt").exists()
(cartella / "Mio.desktop").unlink()
bazzite.fai(compito, azione, "enable"); print(bazzite.stato(azione)); bazzite.fai(compito, azione, "disable"); print(bazzite.stato(azione))
"""))

    a.dice("Riavvio: devono restare")
    pc.root("systemctl reboot")
    time.sleep(30)
    a.aspetta(pc, "true", 600, "la porta, dopo il riavvio")
    a.entra(pc)
    pc.persona(CHIUDI)
    pc.apri("gnome-session-inhibit --inhibit idle sleep infinity" if a.GNOME else "kde-inhibit --power --screenSaver sleep infinity")
    pc.fuori_dai_piedi()
    pc.foto("desktop-dopo-il-riavvio", 4)
    metti(pc, a, QUALI, False, "via tutte")
    pc.foto("desktop-alla-fine", 6)
    dopo = cartella(pc)
    if dopo != prima:
        a.difetti.append(f"icone: il desktop non è tornato com'era. Prima {prima!r}, dopo {dopo!r}")
    questo_pc(pc, a)


def questo_pc(pc, a):
    a.racconta("tre dischi", pc.root("""set -e; cd /dev/disk/by-id
        mkfs.ext4 -q -F -L Giochi virtio-giochi; mkfs.ntfs -Q -F -L Windows virtio-windows >/dev/null
        mkfs.vfat -n CHIAVETTA $(ls -d usb-QEMU* | head -1) >/dev/null; udevadm trigger --settle --subsystem-match=block; lsblk -o NAME,LABEL,FSTYPE,SIZE,MOUNTPOINTS,RM,HOTPLUG,TRAN"""))
    a.racconta("come li vede il Portale", pc.python("import computer\nfor d in computer.dischi(): print(d)"))
    pc.apri("neferos-portale --sezione computer")
    pc.foto("questo-pc", 12)
    print(pc.persona(CHIUDI))
    # Un disco dentro il PC chiede la password, una chiavetta no
    a.racconta("la chiavetta", pc.python("import computer\nd = next(d for d in computer.dischi() if d.nome == 'CHIAVETTA')\nprint(d.disegno, computer.monta(d)); assert d.disegno == 'drive-removable-media'"))
    for nome in ("Giochi", "Windows"):
        con_la_password(pc, a, f"si apre {nome}", f"import computer\nd = next(d for d in computer.dischi() if d.nome == {nome!r})\nprint(d, computer.monta(d))", f"lsblk -no MOUNTPOINTS,LABEL | grep {nome} | grep /", 90)
    pc.apri("neferos-portale --sezione computer")
    pc.foto("questo-pc-aperti", 12)
    # Un clic sul primo disco apre il gestore dei file
    pc.clic(800, 330)
    pc.foto("questo-pc-un-disco", 10)
    print(json.dumps(pc.persona(FINESTRE)))
    pc.persona(CHIUDI)
    pc.apri("LANGUAGE=en neferos-portale --sezione computer")
    pc.foto("questo-pc-in-inglese", 12)
    pc.persona(CHIUDI)
