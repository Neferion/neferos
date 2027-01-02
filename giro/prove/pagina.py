"""La pagina Aggiornamenti del Portale, con un aggiornamento vero: il PC ha una versione di qualche giorno fa con sopra i file di adesso,
e quella nuova la scarica da GitHub. A meta' la finestra si chiude e si riapre, e alla fine chiede se riavviare. Poi senza rete, e quello che
chiede la password. Poi la notifica, per chi e' altrove: il PC si riavvia da li'. Con una batteria finta, anche la percentuale nella barra in alto."""
import json
import re
import time
from pathlib import Path

ATTIVA = "gdbus call --session --dest org.neferos.Portale --object-path /org/neferos/Portale/window/1 --method org.gtk.Actions.Activate cerca-aggiornamenti '[]' '{}'"
IN_CORSO = "case $(systemctl show -P ActiveState uupd-manual.service) in inactive|failed) exit 1 ;; esac"
CHIUDI = "pkill -f bin/neferos-portale; pkill -f /tmp/titoli.py; true"
# Il Portale vero, che scrive in un file ogni titolo che compare nella pagina: cosi' si controlla anche quello che c'e' scritto
TITOLI = """
import sys
sys.path[:0] = ["/usr/share/neferos/portale", "/usr/share/neferos/gaming-center"]
@GNOME@
import portale
from gi.repository import GLib
app, visti = portale.App(), []
def guarda():
    pagina = app.finestra and app.finestra.aggiornamenti
    if pagina and (titolo := pagina.titolo.get_label()) not in visti[-1:]:
        visti.append(titolo)
        print(titolo, flush=True)
    return True
GLib.timeout_add(200, guarda)
app.run(["neferos-portale", "--sezione", "aggiornamenti"])
"""
SEGNO = "stat -c %Y /var/lib/neferos/controllato 2>/dev/null"


def batteria(pc, a):
    codice = (Path(__file__).parent / "batteria.c").read_text()
    pc.root("mkdir -p /run/batteria; cat >/run/batteria/batteria.c", codice)
    a.racconta("una batteria finta", pc.root("cd /run/batteria; echo 'obj-m := batteria.o' >Makefile; make -s -C /lib/modules/$(uname -r)/build M=/run/batteria modules 2>&1 | grep -iE 'error|\\*\\*\\*'; "
                                             "insmod batteria.ko && sleep 3 && upower -i /org/freedesktop/UPower/devices/battery_BAT0 | grep -E 'state|percentage|model'", tempo=300))
    parametri = "/sys/module/batteria/parameters"
    pc.foto("batteria-87", 6)
    if a.GNOME:
        a.racconta("batteria: la percentuale", pc.persona("test \"$(gsettings get org.gnome.desktop.interface show-battery-percentage)\" = true"))
    else:
        a.racconta("batteria: dove sta la sua icona", pc.persona("grep -n -B3 -A12 'plasma.battery\\|neferos.orologio\\|plasma.systemtray' ~/.config/plasma-org.kde.plasma.desktop-appletsrc | cut -c1-120"), False)
    for carica, corrente in ((9, 0), (42, 0), (63, 1), (100, 1)):
        pc.root(f"echo {corrente} >{parametri}/corrente; echo {carica} >{parametri}/carica")
        pc.foto(f"batteria-{carica}-{'con' if corrente else 'senza'}-corrente", 5)
    pc.root(f"echo 0 >{parametri}/corrente; echo 87 >{parametri}/carica")
    for accesa in (False, True):
        a.racconta(f"batteria: la leva del Portale, {accesa}", pc.python(f"import pc, time\nprint(pc.ha_una_batteria(), pc.percentuale())\nassert pc.ha_una_batteria() and pc.percentuale() is not {accesa}\npc.percentuale({accesa}); time.sleep(2)\nprint(pc.percentuale()); assert pc.percentuale() is {accesa}"))
        pc.foto(f"batteria-leva-{accesa}", 4)
    if not a.GNOME:
        a.racconta("batteria: che cosa resta scritto", pc.persona("grep -n -A2 'Configuration..General' ~/.config/plasma-org.kde.plasma.desktop-appletsrc | grep -i 'percent'"))
        # Come su un portatile con lo schermo fitto
        pc.persona("kscreen-doctor output.1.scale.1.5; sleep 5")
        pc.foto("batteria-ingrandita", 5)
        pc.persona("kscreen-doctor output.1.scale.1; sleep 4")
    pc.apri("neferos-portale --sezione sistema")
    pc.foto("batteria-nel-portale", 10)
    pc.persona(CHIUDI)


def aggiorna(pc, a):
    a.racconta("prima", pc.root("bootc status | head -14"))
    pc.apri("neferos-portale --sezione aggiornamenti")
    pc.foto("pagina", 12)
    a.racconta("si parte", pc.persona(ATTIVA))
    inizio, chiusa = time.time(), False
    for n in range(400):
        if n in (0, 1, 2, 4, 7, 11, 16, 24, 40, 60):
            pc.foto(f"pagina-dopo-{time.time() - inizio:.0f}-secondi", 1)
        if n > 2 and pc.root(IN_CORSO)[0]:
            break
        if not chiusa and pc.root("journalctl -b -u uupd-manual.service -o cat --no-pager | grep -c Downloading")[1] not in ("0", ""):
            chiusa = True
            pc.persona(CHIUDI)
            time.sleep(2)
            pc.apri("neferos-portale --sezione aggiornamenti")
            pc.foto("pagina-riaperta", 6)
        time.sleep(2)
    print(f"    in {time.time() - inizio:.0f} s", flush=True)
    pc.foto("pagina-finito", 6)
    _codice, diario = pc.root("journalctl -b -u uupd-manual.service -u uupd.service -o cat --no-pager", tempo=200)
    (a.CARTELLA / "uupd.txt").write_text(diario)
    visti = set()
    for riga in diario.splitlines():
        try:
            cosa = json.loads(riga)
        except ValueError:
            cosa = {"msg": re.sub(r"\d+", "N", riga)}
        chi = (cosa.get("msg"), cosa.get("module"), cosa.get("status"), cosa.get("description"))
        if chi not in visti and len(visti) < 60:
            visti.add(chi)
            print("   ", riga[:600], flush=True)
    pronta = a.racconta("dopo", pc.root("bootc status --json | python3 -c 'import json, sys; s = json.load(sys.stdin)[\"status\"]; print(\"pronta:\", bool(s[\"staged\"]))'"))
    if "True" not in pronta:
        a.difetti.append("la pagina ha finito, ma non c'è nessuna versione pronta")


def con_i_titoli(pc, a):
    pc.persona(CHIUDI)
    pc.apri(f"cat >/tmp/titoli.py <<'FINE'\n{TITOLI.replace('@GNOME@', 'import gnome' if a.GNOME else '')}\nFINE\npython3 /tmp/titoli.py >/tmp/titoli.txt 2>/tmp/titoli-errori.txt")
    time.sleep(12)


def deve_dire(pc, a, quando, atteso):
    visti = a.racconta(f"{quando}: che cosa c'e' scritto", pc.persona("cat /tmp/titoli.txt"))
    if visti.splitlines()[-1:] != [atteso]:
        a.difetti.append(f"{quando} la pagina dice «{visti.splitlines()[-1:]}» invece di «{atteso}»")


def interrotta(pc, a):
    """uupd muore a meta', senza salutare: la pagina non deve dire che e' andata bene."""
    con_i_titoli(pc, a)
    prima = pc.root(SEGNO)[1]
    pc.persona(ATTIVA)
    for _ in range(40):
        time.sleep(1)
        if pc.root("journalctl -b -u uupd-manual.service -o cat --no-pager | grep -c Downloading")[1] not in ("0", ""):
            break
    a.racconta("uupd muore", pc.root("systemctl kill -s KILL uupd-manual.service; sleep 4; systemctl show -p ActiveState,Result,ExecMainCode,ExecMainStatus uupd-manual.service"))
    pc.foto("pagina-interrotta", 3)
    deve_dire(pc, a, "interrotto", "L'aggiornamento si è interrotto")
    if pc.root(SEGNO)[1] != prima:
        a.difetti.append("un aggiornamento interrotto passa per un controllo riuscito")
    pc.root("systemctl reset-failed uupd-manual.service")
    pc.persona(CHIUDI)


def senza_rete(pc, a):
    con_i_titoli(pc, a)
    prima = pc.root(SEGNO)[1]
    pc.root("echo '127.0.0.1 ghcr.io' >>/etc/hosts")
    pc.persona(ATTIVA)
    for _ in range(60):
        time.sleep(3)
        if pc.root(IN_CORSO)[0]:
            break
    pc.foto("pagina-senza-rete", 5)
    pc.root("sed -i '/127.0.0.1 ghcr.io/d' /etc/hosts")
    a.racconta("come finisce uupd senza rete", pc.root("systemctl show -p ActiveState,Result,ExecMainCode,ExecMainStatus uupd-manual.service"))
    deve_dire(pc, a, "senza rete", "L'aggiornamento non è finito")
    if pc.root(SEGNO)[1] != prima:
        a.difetti.append("un aggiornamento senza rete passa per un controllo riuscito")


def con_la_password(pc, a, titolo, codice, controllo, tempo=1500):
    """Un pezzo di Portale che apre la domanda della password: qui la si scrive, come farebbe la persona."""
    pc.apri(f"cat >/tmp/prova-password.py <<'FINE'\nimport sys\nsys.path[:0] = ['/usr/share/neferos/portale', '/usr/share/neferos/gaming-center']\n{'import gnome' if a.GNOME else ''}\nimport sistema, aggiorna\n"
            f"compito = sistema.Compito('', '', None, lambda c: None)\ncompito.avanti = lambda f=None, t=None: print(f, t, flush=True)\n{codice}\nprint('FATTO')\nFINE\npython3 /tmp/prova-password.py >/tmp/prova-password.txt 2>&1")
    pc.foto(f"password-{titolo}", 6)
    pc.scrivi(a.PASSWORD)
    pc.tasti("ret")
    for _ in range(tempo // 3):
        time.sleep(3)
        if pc.root("grep -qE '^FATTO|Error|Traceback' /tmp/prova-password.txt")[0] == 0:
            break
    a.racconta(titolo, pc.root(f"awk '!visto[$0]++' /tmp/prova-password.txt | (head -12; echo ...; tail -6); grep -q FATTO /tmp/prova-password.txt && {controllo}"))


# Dove stanno i due pulsanti della notifica, quando e' la sola: (Riavvia adesso, Piu' tardi)
NOTIFICA = {"KDE": ((1826, 168), (1738, 168)), "GNOME": ((1790, 166), (1530, 166))}


def notifica(pc, a):
    """Chi chiude la finestra mentre aggiorna, o ne apre un'altra, lo viene a sapere da una notifica. «Piu' tardi» chiude anche il programma nascosto."""
    def fine():
        for _ in range(200):
            time.sleep(3)
            if pc.root(IN_CORSO)[0]:
                return
        a.difetti.append("l'aggiornamento non finisce")

    c_e = "pgrep -u $UID -f bin/neferos-portale"
    pc.persona(CHIUDI)
    pc.apri("neferos-portale --sezione aggiornamenti")
    time.sleep(10)
    a.racconta("si parte, e la finestra si chiude", pc.persona(ATTIVA))
    time.sleep(2)
    pc.tasti("alt", "f4")
    pc.foto("notifica-chiusa", 4)
    a.racconta("la finestra non si vede, il programma aspetta", pc.persona(c_e))
    fine()
    pc.foto("notifica", 9)
    a.racconta("il programma aspetta la risposta", pc.persona(c_e))
    pc.punta(1660, 80)
    pc.foto("notifica-con-il-mouse", 3)
    pc.fuori_dai_piedi()
    pc.foto("notifica-dopo", 20)
    posti = NOTIFICA["GNOME" if a.GNOME else "KDE"]
    pc.clic(*posti[1])
    pc.foto("notifica-piu-tardi", 3)
    a.racconta("dopo «più tardi» il programma si è chiuso", pc.persona(f"! {c_e}"))


def riavvia(pc, a):
    """La persona sta facendo altro, e riavvia dalla notifica."""
    posti = NOTIFICA["GNOME" if a.GNOME else "KDE"]
    pc.apri("neferos-portale --sezione aggiornamenti")
    time.sleep(10)
    a.racconta("si parte, e si apre un'altra finestra", pc.persona(ATTIVA))
    pc.apri("nautilus" if a.GNOME else "dolphin")
    for _ in range(200):
        time.sleep(3)
        if pc.root(IN_CORSO)[0]:
            break
    pc.foto("notifica-con-altre-finestre", 9)
    acceso = pc.root("cat /proc/sys/kernel/random/boot_id")[1]
    pc.clic(*posti[0])
    pc.foto("notifica-riavvia", 3)
    for _ in range(60):
        time.sleep(3)
        codice, adesso = pc.root("cat /proc/sys/kernel/random/boot_id", tempo=10)
        if codice or adesso != acceso:
            return
    a.difetti.append("«Riavvia adesso» nella notifica non riavvia")
    pc.root("systemctl reboot")


def prova(pc, a):
    pc.persona(CHIUDI)
    pc.root("systemctl stop uupd.timer uupd.service")
    pc.apri("gnome-session-inhibit --inhibit idle sleep infinity" if a.GNOME else "kde-inhibit --power --screenSaver sleep infinity")
    nvidia = "nvidia" in pc.root("bootc status --json")[1]
    if nvidia:
        pc.apri("neferos-portale")
        pc.foto("edizione-inizio", 14)
        pc.persona(CHIUDI)
        con_la_password(pc, a, "l'altra edizione", "aggiorna.passa_a(compito, 'ghcr.io/neferion/neferos" + ("-gnome" if a.GNOME else "") + ":testing')", "bootc status | head -20 | grep -A3 -i staged")
        return
    batteria(pc, a)
    interrotta(pc, a)
    aggiorna(pc, a)
    a.racconta("resta scritto quando", pc.root(f"test $(($(date +%s) - $({SEGNO}))) -lt 900 && {SEGNO.replace('%Y', '%y')}"))
    con_la_password(pc, a, "automatici spenti", "aggiorna.metti_da_soli(compito, False); assert not aggiorna.da_soli()", "test \"$(systemctl is-enabled uupd.timer)\" = disabled", 60)
    con_la_password(pc, a, "automatici accesi", "aggiorna.metti_da_soli(compito, True); assert aggiorna.da_soli()", "test \"$(systemctl is-enabled uupd.timer)\" = enabled", 60)
    pc.root("systemctl stop uupd.timer")
    senza_rete(pc, a)
    pc.clic(*((1892, 56) if a.GNOME else (1868, 76)))  # via la notifica di uupd, che resterebbe davanti alla nostra
    time.sleep(2)
    notifica(pc, a)
    prima = pc.root("bootc status --json | python3 -c 'import json, sys; print(json.load(sys.stdin)[\"status\"][\"staged\"][\"image\"][\"imageDigest\"])'")[1]
    pc.persona(CHIUDI)
    riavvia(pc, a)
    time.sleep(30)
    a.aspetta(pc, "true", 600, "la porta, dopo l'aggiornamento")
    a.entra(pc)
    pc.foto("dopo-il-riavvio", 5)
    a.racconta("la versione nuova è quella accesa", pc.root(f"bootc status --json | python3 -c 'import json, sys; ora = json.load(sys.stdin)[\"status\"][\"booted\"][\"image\"][\"imageDigest\"]; print(ora); assert ora == \"{prima}\"'"))
