#!/usr/bin/env python3
"""Un giro dentro NeferOS: accende un'immagine in un PC virtuale, entra come una persona, apre tutto quello che è nostro, lo fotografa e
racconta che cosa si è lamentato. È più rapido della prova delle ISO, perché salta l'installazione: serve a cercare i bug del sistema.

    giro.py DISCO CARTELLA CHIAVE [--programmi nuovi|tutti|ID,ID...] [--foto] [--esame] [--temi] [--prova NOME]

DISCO l'ha preparato disco.sh, e CHIAVE è quella privata per entrarci. In CARTELLA restano le foto e i diari. Con --programmi installa dal
Gaming Center quelli chiesti, li apre e li fotografa: è il modo per sapere se su NeferOS funzionano davvero. Con --foto fa soltanto le foto
della guida, con --esame misura soltanto quanto pesa il sistema, con --temi cambia soltanto
tema, in tutti gli ordini, con --prova fa soltanto quella con quel nome in giro/prove.
"""
import argparse
import importlib
import json
import os
import re
import shutil
import socket
import subprocess
import time
import types
from pathlib import Path

import aggiornamento
import esame
import foto
import temi

scelte = argparse.ArgumentParser()
for nome in ("disco", "cartella", "chiave"):
    scelte.add_argument(nome, type=lambda p: Path(p).resolve())
scelte.add_argument("--programmi", default="")
scelte.add_argument("--foto", action="store_true")
scelte.add_argument("--esame", action="store_true")
scelte.add_argument("--temi", action="store_true")
scelte.add_argument("--pressione", type=Path)
scelte.add_argument("--prove", action="store_true")
scelte.add_argument("--aggiornamento", metavar="IMMAGINE")
scelte.add_argument("--prova", metavar="NOME")
scelte = scelte.parse_args()
CARTELLA = scelte.cartella
CARTELLA.mkdir(parents=True, exist_ok=True)
UTENTE, PASSWORD = re.findall(r"^\w+=(\S+)$", (Path(__file__).parent / "persona.sh").read_text(), re.M)
OVMF = Path("/usr/share/OVMF")
# I nostri programmi si trovano così
NOSTRI = 'import sys\nsys.path[:0] = ["/usr/share/neferos/portale", "/usr/share/neferos/gaming-center"]\n'
difetti = []


def dice(testo):
    print(time.strftime("%H:%M:%S"), testo, flush=True)


class PC:
    def __init__(self):
        spina, self.passo = CARTELLA / "qmp", 0
        spina.unlink(missing_ok=True)
        shutil.copyfile(OVMF / "OVMF_VARS_4M.fd", CARTELLA / "variabili.fd")
        self.qemu = subprocess.Popen([
            "qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "4", "-m", "11264", "-display", "none", "-machine", "q35",
            "-drive", f"if=pflash,format=raw,unit=0,readonly=on,file={OVMF}/OVMF_CODE_4M.fd", "-drive", f"if=pflash,format=raw,unit=1,file={CARTELLA}/variabili.fd",
            "-device", "virtio-vga,xres=1920,yres=1080", "-device", "qemu-xhci", "-device", "usb-tablet", "-device", "usb-kbd",
            "-drive", f"if=virtio,format=raw,file={scelte.disco},cache=unsafe,discard=unmap", "-device", "virtio-rng-pci", "-rtc", "base=utc",
            "-nic", "user,model=virtio-net-pci,hostfwd=tcp:127.0.0.1:2222-:22", "-audiodev", "none,id=a", "-device", "intel-hda", "-device", "hda-duplex,audiodev=a",
            "-qmp", f"unix:{spina},server=on,wait=off", "-chardev", f"file,id=s,path={CARTELLA}/seriale.txt,append=on", "-serial", "chardev:s",
            # Una prova puo' volere un pezzo in piu', per esempio un secondo disco
            *(getattr(importlib.import_module(f"prove.{scelte.prova}"), "PEZZI", ()) if scelte.prova else ())])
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

    def foto(self, nome, aspetta=0):
        time.sleep(aspetta)
        self.passo += 1
        self.qmp("screendump", filename=str(CARTELLA / f"{self.passo:03}-{nome}.png"), format="png")

    def tasti(self, *nomi):
        self.qmp("send-key", keys=[{"type": "qcode", "data": n} for n in nomi])
        time.sleep(0.15)

    def punta(self, x, y):
        self.qmp("input-send-event", events=[{"type": "abs", "data": {"axis": a, "value": round(v * 32767 / m)}} for a, v, m in (("x", x, 1919), ("y", y, 1079))])

    def trascina(self, da, a):
        """Prende quello che c'è in un punto e lo lascia in un altro."""
        bottone = lambda giu: self.qmp("input-send-event", events=[{"type": "btn", "data": {"button": "left", "down": giu}}])  # noqa: E731
        self.punta(*da)
        time.sleep(0.8)
        bottone(True)
        time.sleep(0.6)
        # Piano all'inizio: un trascinamento comincia quando il puntatore si e' spostato di qualche punto con il tasto premuto
        for passo in (2, 5, 9, 14, 20, *range(26, 101, 3), 100):
            self.punta(*(d + (v - d) * passo / 100 for d, v in zip(da, a)))
            time.sleep(0.08)
        self.foto("trascino", 0.6)
        bottone(False)

    def fuori_dai_piedi(self):
        """Il puntatore sul bordo a destra, dove nelle foto non si vede."""
        self.punta(1919, 626)

    def clic(self, x, y, volte=1, tasto="left"):
        """Il mouse va lì e preme. Con due volte è un doppio clic."""
        self.punta(x, y)
        time.sleep(0.4)
        for _ in range(volte):
            for giu in (True, False):
                self.qmp("input-send-event", events=[{"type": "btn", "data": {"button": tasto, "down": giu}}])
                time.sleep(0.05)
            time.sleep(0.08)

    def scrivi(self, testo):
        for lettera in testo:
            self.tasti({" ": "spc"}.get(lettera, lettera))

    def root(self, comando, dentro=None, tempo=120):
        """Un comando da root dentro il PC. Restituisce (codice, quello che ha scritto)."""
        try:
            esito = subprocess.run(["ssh", "-i", scelte.chiave, "-p", "2222", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR",
                                    "-o", "ConnectTimeout=5", "root@127.0.0.1", comando], input=dentro, capture_output=True, text=True, errors="replace", timeout=tempo)
        except subprocess.TimeoutExpired as scaduto:
            return 124, f"{(scaduto.stdout or b'').decode(errors='replace')}\n(fermato dopo {tempo} secondi)"
        return esito.returncode, (esito.stdout + esito.stderr).strip()

    def persona(self, comando, tempo=120, lingua=""):
        """Un comando dentro la sessione della persona, come se l'avesse lanciato dal menu. Aspetta che finisca."""
        ambiente = f"--setenv=LANGUAGE={lingua} " if lingua else ""
        return self.root("cat >/run/giro.sh; chmod 0644 /run/giro.sh; runuser -u " + UTENTE + " -- env XDG_RUNTIME_DIR=/run/user/1000 "
                         f"DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus systemd-run --user --wait --pipe --quiet --collect {ambiente}bash /run/giro.sh", comando, tempo)

    def apri(self, comando):
        """Come persona(), ma non aspetta: serve per le finestre."""
        self.root("cat >/run/giro-apri.sh; chmod 0644 /run/giro-apri.sh; runuser -u " + UTENTE + " -- env XDG_RUNTIME_DIR=/run/user/1000 "
                  "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus systemd-run --user --quiet --collect --property=ExitType=cgroup bash /run/giro-apri.sh", comando)
        time.sleep(0.5)

    def python(self, codice, tempo=120, lingua=""):
        """Un pezzo di Python nella sessione, che può usare i nostri programmi."""
        return self.persona(f"python3 - <<'FINE_DEL_PEZZO'\n{NOSTRI}{'import gnome' if GNOME else ''}\n{codice}\nFINE_DEL_PEZZO", tempo, lingua)


def racconta(titolo, esito, deve_riuscire=True):
    codice, testo = esito
    print(f"\n=== {titolo}{f'  (codice {codice})' if codice else ''}\n{testo}", flush=True)
    if deve_riuscire and codice:
        difetti.append(f"{titolo}: codice {codice}, {testo[-300:]}")
    return testo


def aspetta(pc, comando, secondi, cosa):
    for _ in range(secondi // 2):
        if pc.root(comando, tempo=15)[0] == 0:
            return
        time.sleep(2)
    pc.foto("FERMO")
    raise SystemExit(f"non arriva: {cosa}")


def entra(pc):
    """Dalla schermata di accesso alla scrivania, con la password. Al primo avvio Bazzite prepara il PC e può riavviarlo da solo."""
    scrivania = f"pgrep -u {UTENTE} -x 'plasmashell|gnome-shell' >/dev/null"
    aspetta(pc, "systemctl is-active --quiet display-manager.service && [ $(systemctl show -P ActiveState bazzite-hardware-setup.service) != activating ]", 600, "la schermata di accesso")
    for _ in range(4):
        time.sleep(25)
        pc.foto("accesso")
        if GNOME:
            pc.tasti("ret")
            pc.foto("accesso-password", 3)
        pc.scrivi(PASSWORD)
        pc.tasti("ret")
        for _ in range(20):
            time.sleep(3)
            if pc.root(scrivania, tempo=15)[0] == 0:
                time.sleep(35)
                return
    pc.foto("NON-ENTRA")
    racconta("perché non entra", pc.root("systemctl status --no-pager display-manager.service | head -20; journalctl -b --no-pager -o short-monotonic | "
                                         "grep -vE ' (audit|sshd|sshd-session|systemd-logind)\\[| session-[0-9]+' | "
                                         "grep -iE 'gnome-|gdm|gjs|plasmalogin|kwin|mutter|session|schema|dconf|segfault|dumped|JS ERROR' | cut -c1-300 | head -120"), False)
    raise SystemExit("la password non porta alla scrivania")


def comandi(pc):
    """I nostri comandi, nelle due lingue: nessuno deve rompersi."""
    for lingua in ("it", "en"):
        for comando in ("neferos-x3d stato", "neferos-virt stato", "neferos-avvio stato", "neferos-rapporto"):
            racconta(f"ujust {comando} [{lingua}]", pc.persona(f"ujust {comando}", lingua=lingua))
        racconta(f"saluto del terminale [{lingua}]", pc.persona("""python3 -c 'import pty; pty.spawn(["/usr/libexec/neferos-saluto"])' | sed 's/\\x1b\\[[0-9;?]*[a-zA-Z]//g'""", lingua=lingua))
    racconta("neferos-windows, senza Windows", pc.persona("/usr/libexec/neferos-windows c-e; test $? = 1"))


def stati(pc):
    """Com'è adesso ogni voce di Bazzite, letta dal Portale: dove si sceglie, la scelta attuale si deve sapere."""
    testo = racconta("com'è adesso ogni voce del Portale", pc.python("""
import bazzite, time
for nome, a in sorted(bazzite.leggi().items()):
    if a.tipo == "comando": continue
    inizio = time.time(); s = bazzite.stato(a); durata = time.time() - inizio
    strano = a.si_legge and (not s or a.tipo == "scelta" and not a.dice(s) or a.tipo == "programma" and s not in a.modi and s not in bazzite.TOLTO)
    print(f"{'STRANO ' if strano else ''}{nome} [{a.tipo}]: {s or '?'} = {a.dice(s) or '-'}" + (f"  ({durata:.1f} s)" if durata > 2 else ""))
""", 300))
    difetti.extend(f"Portale, {riga}" for riga in re.findall(r"^STRANO (.*)$", testo, re.M))


def finestre(pc):
    """Tutte le sezioni del Portale e del Gaming Center, e i programmi di sistema che le persone aprono di più."""
    _codice, nomi = pc.python('import voci, catalogo\nprint(*[s[0] for s in voci.SEZIONI])\nprint("inizio", *[s[0] for s in catalogo.SEZIONI])')
    print("sezioni:", nomi, flush=True)
    portale, giochi = (riga.split() for riga in nomi.splitlines()[-2:])
    for programma, sezioni in (("portale", portale), ("gaming-center", giochi)):
        for n, sezione in enumerate(sezioni):
            pc.apri(f"neferos-{programma} --sezione {sezione}")
            pc.foto(f"{programma}-{sezione}", 12 if n == 0 else 5)
        pc.persona(f"pkill -f 'bin/neferos-{programma}'; true")
        time.sleep(2)
    pc.apri("LANGUAGE=en neferos-portale --sezione sistema")
    pc.foto("portale-sistema-en", 10)
    pc.persona("pkill -f bin/neferos-portale; true")
    altri = {"attivita": "/usr/libexec/neferos-attivita"}
    altri |= {"file": "nautilus", "terminale": "xdg-terminal-exec", "impostazioni": "gnome-control-center power", "informazioni": "gnome-control-center system about", "bazaar": "gtk-launch io.github.kolunmi.Bazaar", "testo": "gnome-text-editor"} if GNOME else \
        {"file": "dolphin", "terminale": "konsole", "impostazioni": "systemsettings kcm_powerdevilprofilesconfig", "aspetto": "systemsettings kcm_lookandfeel", "informazioni": "systemsettings kcm_about-distro", "bazaar": "gtk-launch io.github.kolunmi.Bazaar", "testo": "kate"}
    for nome, comando in altri.items():
        pc.apri(comando)
        pc.foto(nome, 14)
        pc.tasti("alt", "f4")
        time.sleep(2)
    pc.root(f"pkill -u {UTENTE} -f 'systemsettings|konsole|dolphin|kate|bazaar|nautilus|gnome-control-center|gnome-text-editor|ptyxis|plasma-systemmonitor|gnome-system-monitor'; true")
    pc.tasti("meta_l")
    pc.foto("menu", 5)
    pc.tasti("esc")
    pc.tasti("esc")


def prove(pc):
    """Quello che si può provare solo in un sistema acceso."""
    racconta("riposo: si cambia e si rilegge", pc.python("""
import pc, time
prima = pc.riposo()
print("di partenza:", prima); assert prima == 0
for secondi in (1800, 0):
    pc.metti_riposo(secondi); time.sleep(1); print("messo", secondi, "letto", pc.riposo()); assert pc.riposo() == secondi
"""))
    racconta("gli shader: il tetto arriva ai programmi", pc.root(
        f"tr '\\0' '\\n' </proc/$(pgrep -u {UTENTE} -x 'plasmashell|gnome-shell' | head -1)/environ | grep SHADER | tee /dev/stderr | grep -qx MESA_SHADER_CACHE_MAX_SIZE=10G"))
    # Il profilo Prestazioni di Bazzite rimetterebbe il suo valore: ci deve essere il nostro, prima, durante e dopo
    racconta("chi scrive tanto non ferma chi legge, con ogni profilo di energia", pc.root(
        "esito=0; for p in balanced performance power-saver balanced; do busctl set-property net.hadess.PowerProfiles /net/hadess/PowerProfiles net.hadess.PowerProfiles ActiveProfile s $p || esito=1; sleep 4; "
        "echo \"$p: $(tuned-adm active | sed 's/.*: //'), $(sysctl -n vm.dirty_bytes vm.dirty_background_bytes | paste -sd' ')\"; "
        "[ \"$(sysctl -n vm.dirty_bytes)\" = 268435456 ] || esito=1; attivi=\"${attivi:-} $(tuned-adm active | sed 's/.*: //')\"; done; "
        "[ \"$(echo $attivi | tr ' ' '\\n' | sort -u | wc -l)\" = 3 ] || { echo 'i profili non sono cambiati'; esito=1; }; exit $esito"))
    pc.apri("dolphin" if not GNOME else "nautilus")
    for stile, tema in (("whitesur", "giorno"), ("whitesur", "notte"), ("neferos", "giorno"), ("neferos", "notte")):
        racconta(f"tema {stile} {tema}", pc.python(f"import pc\npc.metti_tema({stile!r}, {tema!r})\nprint(pc.tema()); assert pc.tema() == ({stile!r}, {tema!r})"))
        pc.foto(f"tema-{stile}-{tema}", 10)
    pc.root(f"pkill -u {UTENTE} -f 'dolphin|nautilus'; true")
    racconta("etichette di SELinux: si rovinano e tornano", pc.root(
        "getenforce; chcon -t tmp_t /etc/passwd /var/lib/flatpak; systemctl start neferos-etichette.service; "
        "journalctl -b -u neferos-etichette -o cat --no-pager | tail -5; n=$(restorecon -iRnv /etc /var 2>/dev/null | grep -c 'Would relabel'); echo \"ancora sbagliate: $n\"; [ \"$n\" = 0 ]", tempo=300))
    racconta("password del Wi-Fi nei diari dell'installazione", pc.root(
        "rm -f /var/lib/neferos/diari-puliti; mkdir -p /var/log/anaconda; d=/var/log/anaconda/prova-diario.log; "
        "printf '%s\\n' 'Jan 02 01:00:00 pc x[1]: DEBUG:network:psk=segreta=1 2' 'key-mgmt=wpa-psk' 'psk-flags=0' '  802-1x.password=segreta' 'resta=questa' >$d; "
        "systemctl start neferos-etichette.service; cat $d; ls -Z $d; ! grep -q segreta $d && [ $(grep -cE 'key-mgmt=wpa-psk|psk-flags=0|resta=questa' $d) = 3 ] && test -e /var/lib/neferos/diari-puliti; e=$?; rm -f $d; exit $e"))
    racconta("menu di accensione: si accende e si spegne", pc.root(
        "set -e; neferos=/usr/libexec/neferos-accensione; cat /var/lib/neferos/accensione.json; $neferos chiedi 10 neferos; cat /var/lib/neferos/accensione.json; "
        "ls -la /boot/grub2/neferos /boot/grub2/neferos/versioni; grub2-script-check /boot/grub2/custom.cfg; $neferos ricontrolla; $neferos diretto; test ! -e /boot/grub2/neferos; $neferos chiedi 10 neferos"))


def disturbata(pc):
    """L'aggiornamento di ogni giorno toglie i pezzi di Flatpak che nessun programma usa, anche quelli appena arrivati di uno che si sta installando."""
    pulisci = "flatpak uninstall --system --unused --noninteractive -y"
    pc.persona(f"{pulisci} >/dev/null 2>&1; true", 300)
    racconta("installazione con un aggiornamento di mezzo", pc.python(f"""
import sistema, subprocess, threading, time
from catalogo import VOCI
prima, tolti = sistema._pezzi(), []
def disturba():
    while len(tolti) < 2:
        if sistema._pezzi() - prima:
            visti = sistema._pezzi()
            subprocess.run({pulisci!r}.split(), capture_output=True)
            tolti.append(sorted(p.split("/")[1] for p in visti - sistema._pezzi()))
            time.sleep(15)
        time.sleep(0.3)
threading.Thread(target=disturba, daemon=True).start()
sistema.installa(sistema.in_silenzio(), VOCI["prism"])
print("tolti mentre installava:", tolti); assert any(tolti), "non sono riuscito a disturbarla"
arrivati = sistema._pezzi()
print(subprocess.run(["flatpak", "update", "--system", "--noninteractive", "-y"], capture_output=True, text=True).stdout[-600:])
mancavano = sorted(sistema._pezzi() - arrivati); print("mancavano:", mancavano); assert not mancavano
""", 900))
    prima = pc.root("coredumpctl list --no-legend --no-pager 2>/dev/null | wc -l")[1]
    pc.apri("flatpak run org.prismlauncher.PrismLauncher")
    pc.foto("installazione-disturbata", 20)
    if pc.persona("flatpak ps --columns=application | grep -qx org.prismlauncher.PrismLauncher")[0] or pc.root("coredumpctl list --no-legend --no-pager 2>/dev/null | wc -l")[1] != prima:
        difetti.append("installazione con un aggiornamento di mezzo: il programma non si apre")
    pc.persona("flatpak kill org.prismlauncher.PrismLauncher; true")
    racconta("installazione con un aggiornamento di mezzo: tolta", pc.python('import sistema\nfrom catalogo import VOCI\nsistema.togli(sistema.in_silenzio(), VOCI["prism"])', 300))


def programmi(pc, quali):
    """Li installa il Gaming Center, li apre lui, e qui si fotografano. Poi si tolgono, così il disco non si riempie."""
    # Senza nessuno davanti la scrivania si blocca, e nelle foto si vedrebbe solo quello
    pc.apri("gnome-session-inhibit --inhibit idle sleep infinity" if GNOME else "kde-inhibit --power --screenSaver sleep infinity")
    pc.tasti("ctrl")
    codice, elenco = pc.python("import catalogo, json\nprint(json.dumps({v.id: [v.nome, v.tipo, v.rif] for v in catalogo.tutte() if v.tipo in ('flatpak', 'appimage', 'pacchetto', 'web')}))")
    tutte = json.loads(elenco.splitlines()[-1])
    nuovi = ("curseforge", "minecraft", "bedrock", "goverlay")
    for chi in tutte if quali == "tutti" else nuovi if quali == "nuovi" else quali.replace(",", " ").split():
        nome, tipo, rif = tutte[chi]
        dice(f"Programma: {nome}")
        codice, testo = pc.python(f"""
import sistema, time
from catalogo import VOCI
voce, inizio = VOCI[{chi!r}], time.time()
sistema.installa(sistema.in_silenzio(), voce)
assert {chi!r} in sistema.presenti(), "installato, ma il Gaming Center non lo vede"
print(f"installato in {{time.time() - inizio:.0f}} s")
""", 900)
        racconta(f"{nome}: installazione", (codice, testo))
        if codice:
            continue
        prima = pc.root("coredumpctl list --no-legend --no-pager 2>/dev/null | wc -l")[1]
        if tipo == "web":
            # Se il browser è già aperto ci pensa lui, e qui non si capirebbe
            pc.persona("flatpak kill com.google.Chrome; sleep 2; true")
        pc.apri(f"python3 - <<'FINE'\n{NOSTRI}{'import gnome' if GNOME else ''}\nimport sistema, time\nfrom catalogo import VOCI\nsistema.avvia(VOCI[{chi!r}])\ntime.sleep(10)\nFINE")
        pc.foto(f"programma-{chi}", 28)
        if tipo == "flatpak":
            acceso = pc.persona(f"flatpak ps --columns=application | grep -qx {rif}")[0] == 0
            if not acceso:
                difetti.append(f"{nome}: dopo l'avvio non è acceso")
                racconta(f"{nome}: che cosa dice da terminale", pc.persona(f"timeout 25 flatpak run {rif} {'--verbose' if chi == 'retroarch' else ''} 2>&1 | tail -n 60", 60), False)
            pc.persona(f"flatpak override --user --show {rif}; flatpak kill {rif}; true")
        elif tipo == "web":
            if pc.persona(f"pgrep -f -- '--app={rif}' >/dev/null")[0]:
                difetti.append(f"{nome}: dopo l'avvio non è acceso")
            pc.persona("flatpak kill com.google.Chrome; true")
        else:
            pc.tasti("alt", "f4")
        dopo = pc.root("coredumpctl list --no-legend --no-pager 2>/dev/null | wc -l")[1]
        if dopo != prima:
            racconta(f"{nome}: si è rotto qualcosa", pc.root("coredumpctl list --no-legend --no-pager | tail -3"), False)
            difetti.append(f"{nome}: ha lasciato un errore grave")
        racconta(f"{nome}: tolto", pc.python(f"import sistema\nfrom catalogo import VOCI\nsistema.togli(sistema.in_silenzio(), VOCI[{chi!r}])", 300))
        if quali == "tutti":
            pc.persona("flatpak uninstall --system --unused --noninteractive -y >/dev/null 2>&1; true", 300)


def lamentele(pc, quando):
    """Che cosa si è lamentato: servizi fermi, programmi rotti, errori nei diari."""
    fermi = racconta(f"servizi fermi, {quando}", pc.root(f"systemctl --failed --no-legend --plain; systemctl --user -M {UTENTE}@ --failed --no-legend --plain"))
    difetti.extend(f"servizio fermo: {riga}" for riga in fermi.splitlines() if "neferos" in riga)
    rotti = racconta(f"programmi rotti, {quando}", pc.root("coredumpctl list --no-legend --no-pager 2>/dev/null; true"))
    difetti.extend(f"si è rotto: {riga}" for riga in rotti.splitlines() if riga.strip())
    racconta(f"i nostri servizi, {quando}", pc.root(f"systemctl list-unit-files 'neferos*' --no-legend --no-pager; systemctl --user -M {UTENTE}@ list-unit-files 'neferos*' --no-legend --no-pager; "
                                                    "journalctl -b --no-pager -o short-monotonic -u 'neferos*' | tail -40"))
    racconta(f"quanto ci mette ad accendersi, {quando}", pc.root("systemd-analyze; systemd-analyze blame --no-pager | head -12"), False)
    # Due servizi che si aspettano a vicenda: systemd ne butta via uno, e quello non parte
    racconta(f"servizi che si aspettano a vicenda, {quando}", pc.root("! journalctl -b --no-pager -o cat | grep 'ordering cycle'"))
    # Steam che si apre da solo deve trovare i dischi dei giochi: non possono arrivare molto dopo la schermata di accesso. La prova
    # dell'aggiornamento finisce tornando alla versione di prima, e quella non e' da giudicare qui
    racconta(f"i dischi dei giochi, {quando}", pc.root("""da() { systemctl show -P ActiveEnterTimestampMonotonic "$1"; }
        dischi=$(da ublue-os-media-automount.service); accesso=$(da display-manager.service)
        echo "montati $(( (dischi - accesso) / 1000 )) ms dopo la schermata di accesso"; ((dischi - accesso < 2500000))"""), not GNOME and not scelte.aggiornamento)
    racconta(f"errori del sistema, {quando}", pc.root("journalctl -b -p err --no-pager -o short-monotonic | tail -60"))
    racconta(f"fermati da SELinux, {quando}", pc.root("journalctl -b _TRANSPORT=audit --no-pager -o cat | grep denied | sed -E 's/.*denied +//; s/ (pid|ino|dev|ses|permissive)=[^ ]*//g' | sort | uniq -c | sort -rn | head -40; true"))
    diario = racconta(f"lamentele della sessione, {quando}", pc.root(r"""journalctl -b _UID=1000 -p warning --no-pager -o short-monotonic | cut -c1-400 | awk '{ riga = $0; sub(/^\[[^]]*\] /, "", riga); gsub(/\[[0-9]+\]/, "", riga); if (!visto[riga]++) print }' | tail -250"""))
    for guasto in ("Traceback (most recent call last)", "JS ERROR", "plasmoids/org.neferos", "neferos@neferion"):
        if guasto in diario:
            difetti.append(f"nel diario della sessione c'è «{guasto}», {quando}")


dice("Accendo")
pc = PC()
try:
    aspetta(pc, "true", 420, "la porta per entrare")
    # Il primo avvio prepara il PC, e se cambia qualcosa lo riavvia
    time.sleep(40)
    aspetta(pc, "true", 420, "la porta, dopo il primo avvio")
    aspetta(pc, "ls /usr/bin/gnome-shell /usr/bin/plasmashell 2>/dev/null | grep -q shell", 60, "il desktop")
    GNOME = "gnome" in pc.root("ls /usr/bin/gnome-shell /usr/bin/plasmashell 2>/dev/null")[1]
    dice("GNOME" if GNOME else "KDE")
    if os.environ.get("AGGIORNA") and pc.root("test -e /usr/share/neferos/di-adesso")[0]:
        raise SystemExit("i file di adesso, copiati da disco.sh, non ci sono più: Bazzite ha rifatto la versione al primo avvio")
    if scelte.foto:
        foto.prima_di_entrare(pc, GNOME, UTENTE, racconta)
    entra(pc)
    pc.foto("primo-accesso")
    if scelte.foto:
        foto.tutte(pc, GNOME, UTENTE, racconta)
        raise SystemExit(1 if difetti else 0)
    if scelte.esame:
        esame.esame(pc, GNOME, UTENTE, racconta, entra, aspetta)
        raise SystemExit
    if scelte.prove:
        esame.prove(pc, GNOME, UTENTE, racconta, entra, aspetta)
        raise SystemExit
    if scelte.pressione:
        esame.pressione(pc, racconta, scelte.pressione)
        raise SystemExit
    if scelte.temi or scelte.aggiornamento or scelte.prova:
        if scelte.prova:
            importlib.import_module(f"prove.{scelte.prova}").prova(pc, types.SimpleNamespace(
                GNOME=GNOME, UTENTE=UTENTE, PASSWORD=PASSWORD, CARTELLA=CARTELLA, racconta=racconta, difetti=difetti, entra=entra, aspetta=aspetta, dice=dice))
        elif scelte.temi:
            temi.temi(pc, GNOME, UTENTE, racconta, difetti, entra, aspetta)
        else:
            aggiornamento.aggiornamento(pc, GNOME, racconta, difetti, entra, aspetta, scelte.aggiornamento)
        lamentele(pc, "alla fine")
        (CARTELLA / "diario.txt").write_text(pc.root("journalctl --no-pager -o short-iso-precise", tempo=300)[1])
        print("\n=== RIASSUNTO\n" + ("\n".join(f"- {d}" for d in dict.fromkeys(difetti)) or "Nessun difetto"))
        raise SystemExit(1 if difetti else 0)
    lamentele(pc, "al primo accesso")
    pc.persona("pkill -f bin/neferos-portale; true")
    comandi(pc)
    stati(pc)
    finestre(pc)
    prove(pc)
    dice("Riavvio, e fotografo il menu di accensione")
    pc.root("systemctl reboot")
    for n in range(12):
        pc.foto("riavvio", 4)
    aspetta(pc, "true", 420, "la porta, dopo il riavvio")
    entra(pc)
    pc.foto("secondo-accesso")
    lamentele(pc, "al secondo accesso")
    if scelte.programmi:
        programmi(pc, scelte.programmi)
        disturbata(pc)
        lamentele(pc, "dopo i programmi")
    pc.foto("fine")
    (CARTELLA / "diario.txt").write_text(pc.root("journalctl --no-pager -o short-iso-precise", tempo=300)[1])
finally:
    pc.qmp("system_powerdown")
    try:
        pc.qemu.wait(60)
    except subprocess.TimeoutExpired:
        pc.qmp("quit")
    (CARTELLA / "variabili.fd").unlink(missing_ok=True)
print("\n=== RIASSUNTO")
print("\n".join(f"- {d}" for d in dict.fromkeys(difetti)) or "Nessun difetto")
raise SystemExit(1 if difetti else 0)
