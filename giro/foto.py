"""Le foto della guida, fatte da un NeferOS acceso: stesse finestre e stesso posto, così in italiano e in inglese si somigliano.

Lo usa giro.py con --foto. Le foto restano a schermo intero: per ritagliarle e metterle in docs/ c'è strumenti/foto-guida.py.
"""
import time

# File e terminale affiancati, il resto al centro
KDE = """
const dove = { "dolphin": [CARTELLE], "konsole": [850, 250, 1020, 740] };
for (const f of workspace.windowList()) {
    const nome = String(f.resourceClass);
    for (const n in dove) if (nome.includes(n)) { const [x, y, w, h] = dove[n]; f.frameGeometry = { x: x, y: y, width: w, height: h }; }
    if (nome.includes("neferos")) { const g = f.frameGeometry; f.frameGeometry = { x: Math.round((1920 - g.width) / 2), y: Math.round((1080 - g.height) / 2) - 25, width: g.width, height: g.height }; }
}
"""
# GNOME le finestre le fa spostare solo da dentro: un'estensione che c'è soltanto qui
GNOME = """
import GLib from 'gi://GLib';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
export default class Posa extends Extension {
    enable() {
        this.giro = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 500, () => {
            for (const attore of global.get_window_actors()) {
                const f = attore.meta_window, nome = `${f.get_wm_class()}`;
                if (/ptyxis/i.test(nome)) f.move_frame(true, 850, 250);
                else if (/nautilus/i.test(nome)) f.move_resize_frame(true, 80, 80, 900, 600);
            }
            return GLib.SOURCE_CONTINUE;
        });
    }
    disable() { GLib.source_remove(this.giro); }
}
"""
# Una libreria di Steam con i giochi della guida: due da preparare, uno bloccato, e gli altri che girano
STEAM = """
import json, time
from pathlib import Path
import steam
GIOCHI = {"1172470": ("Apex Legends", 0, 82), "244210": ("Assetto Corsa", 0, 21), "1091500": ("Cyberpunk 2077", 7540, 94), "1245620": ("ELDEN RING", 9120, 68),
          "39210": ("FINAL FANTASY XIV Online", 31800, 101), "553850": ("HELLDIVERS 2", 1260, 128), "1286830": ("STAR WARS: The Old Republic", 4980, 63),
          "413150": ("Stardew Valley", 5400, 1), "306130": ("The Elder Scrolls Online", 1560, 118)}
def dentro(percorso, contenuto):
    for nome in reversed(percorso): contenuto = {nome: contenuto}
    return contenuto
def scrivi(file, contenuto):
    file = steam.STEAM / file; file.parent.mkdir(parents=True, exist_ok=True); file.write_text(steam.come_steam(contenuto))
scrivi("config/config.vdf", dentro(steam.PROTON, {"0": {"name": "proton_experimental", "config": "", "priority": "75"}}))
scrivi("config/loginusers.vdf", {"users": {"76561197960287930": {"AccountName": "neferion", "MostRecent": "1"}}})
scrivi("userdata/22202/config/localconfig.vdf", dentro(steam.GIOCHI, {n: {"Playtime": str(m)} for n, (_, m, _s) in GIOCHI.items() if m}))
for n, (nome, minuti, giga) in GIOCHI.items():
    scrivi(f"steamapps/appmanifest_{n}.acf", {"AppState": {"appid": n, "name": nome, "StateFlags": "4", "SizeOnDisk": str(giga * 10**9), "LastPlayed": str(int(time.time()) - 86400 * 2) if minuti else "0"}})
import guida
print(len(guida.di_steam()), "giochi, guida", bool(guida.leggi()))
"""
AVVISI = """
import avvisi, guida
from gi.repository import GLib
chi = avvisi.Avvisi()
for numero, nome in (("1172470", "Apex Legends"), ("306130", "The Elder Scrolls Online")):
    chi._avvisa(numero, guida.Installato(nome, True, False, 0, 0, 0))
GLib.timeout_add_seconds(45, chi.giro.quit)
chi.giro.run()
"""


def in_fila(pc, gnome, cartelle="80, 70, 900, 600"):
    if gnome:
        pc.persona("gnome-extensions enable posa@giro; sleep 3; gnome-extensions disable posa@giro")
    else:
        pc.persona(f"""cat >/tmp/posa.js <<'FINE'{KDE.replace("CARTELLE", cartelle)}FINE
n=$(qdbus-qt6 org.kde.KWin /Scripting org.kde.kwin.Scripting.loadScript /tmp/posa.js "posa$RANDOM")
qdbus-qt6 org.kde.KWin "/Scripting/Script$n" org.kde.kwin.Script.run; sleep 1; qdbus-qt6 org.kde.KWin "/Scripting/Script$n" org.kde.kwin.Script.stop""")


def sgombra(pc, utente):
    pc.root(f"pkill -u {utente} -f 'bin/neferos-|dolphin|konsole|nautilus|ptyxis'; true")
    time.sleep(3)


def prima_di_entrare(pc, gnome, utente, racconta):
    # Con la ISO Firefox c'è già. Qui no, e nel dock mancherebbe
    racconta("Firefox", pc.root("flatpak install --system -y --noninteractive flathub org.mozilla.firefox 2>&1 | tail -2; flatpak info org.mozilla.firefox >/dev/null", tempo=900))
    if gnome:  # conosce solo le estensioni che trova quando parte
        pc.root(f"""d=/home/{utente}/.local/share/gnome-shell/extensions/posa@giro; runuser -u {utente} -- mkdir -p "$d"
printf '{{"uuid": "posa@giro", "name": "Posa", "description": "Mette le finestre in fila per le foto", "shell-version": ["51"]}}' >"$d/metadata.json"
cat >"$d/extension.js"; chown -R {utente}: "$d" """, GNOME)


def tutte(pc, gnome, utente, racconta):
    pc.fuori_dai_piedi()
    pc.root(f"pkill -u {utente} -f bin/neferos-portale; true")
    pc.apri("gnome-session-inhibit --inhibit idle sleep infinity" if gnome else "kde-inhibit --power --screenSaver sleep infinity")
    # Quelle di WhiteSur servono solo al Portale e alle Impostazioni, per far vedere com'è
    for stile, tema in (("whitesur", "giorno"), ("whitesur", "notte"), ("neferos", "giorno"), ("neferos", "notte")):
        racconta(f"tema {stile} {tema}", pc.python(f"import pc\npc.metti_tema({stile!r}, {tema!r})"))
        time.sleep(8)
        pc.apri("nautilus --new-window" if gnome else "dolphin --new-window \"$HOME\"")
        time.sleep(8)
        pc.apri("ptyxis --new-window" if gnome else "konsole --workdir \"$HOME\"")
        time.sleep(9)
        in_fila(pc, gnome)
        pc.foto(f"desktop-{tema}" if stile == "neferos" else f"desktop-{stile}-{tema}", 4)
        sgombra(pc, utente)
    if gnome:
        return
    racconta("Steam finto", pc.python(STEAM, 180))
    for nome, comando in (("gaming-center-inizio", "neferos-gaming-center"), ("gaming-center-negozi", "neferos-gaming-center --sezione negozi"),
                          ("guida-giochi", "neferos-gaming-center --sezione guida"), ("guida-scheda", "neferos-gaming-center --gioco 306130"),
                          ("portale-inizio", "neferos-portale"), ("portale-sistema", "neferos-portale --sezione sistema"),
                          ("portale-aggiornamenti", "neferos-portale --sezione aggiornamenti")):
        pc.apri(comando)
        time.sleep(14)
        in_fila(pc, gnome)
        pc.foto(nome, 3)
        sgombra(pc, utente)
    # Le icone sul desktop, e davanti la pagina Questo PC
    metti = ("import scrivania, time\nfor q in ('computer', 'utente', 'documenti', 'scaricati', 'immagini', 'rete', 'cestino', 'gaming-center'):\n"
             "    scrivania.metti(q, {})\n    time.sleep(1.5)  # una alla volta: se no il desktop le mette in fila a caso")
    racconta("icone sul desktop", pc.python(metti.format(True)))
    pc.apri("neferos-portale --sezione computer")
    time.sleep(14)
    in_fila(pc, gnome)
    pc.foto("questo-pc", 3)
    sgombra(pc, utente)
    racconta("e via", pc.python(metti.format(False)))
    # La barra come su Windows, con una finestra davanti: si vedono anche i pulsanti a destra
    racconta("barra come su Windows", pc.python("import barra\nbarra.metti('windows')"))
    pc.apri("dolphin --new-window \"$HOME\"")
    time.sleep(8)
    in_fila(pc, gnome, "510, 190, 900, 600")
    pc.fuori_dai_piedi()
    pc.foto("barra-windows", 5)
    sgombra(pc, utente)
    racconta("e di nuovo la nostra", pc.python("import barra\nbarra.metti('neferos')"))
    pc.apri(f"python3 - <<'FINE_DEL_PEZZO'\nimport sys\nsys.path[:0] = ['/usr/share/neferos/portale', '/usr/share/neferos/gaming-center']\n{AVVISI}\nFINE_DEL_PEZZO")
    pc.foto("avvisi", 9)
    time.sleep(40)
    # Un Windows che c'è solo per la scheda madre basta a far comparire la voce nel menu
    racconta("Windows fra le voci della scheda madre", pc.root("efibootmgr -q -c -d /dev/vda -p 1 -L 'Windows Boot Manager' -l '\\EFI\\Microsoft\\Boot\\bootmgfw.efi'; efibootmgr | tail -4"))
    pc.persona("systemctl --user restart neferos-windows.service; sleep 4")
    pc.tasti("meta_l")
    time.sleep(4)
    pc.scrivi("windows")
    pc.foto("windows-cerca", 4)
    pc.tasti("ret")
    pc.foto("windows-domanda", 6)
    pc.tasti("esc")
