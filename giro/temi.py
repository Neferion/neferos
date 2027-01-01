"""Cambia stile e ora in tutti gli ordini, con le finestre aperte, e controlla che ogni pezzo del desktop sia quello giusto e che
tornando indietro non resti niente. Lo chiama giro.py --temi.
"""
import json
import time

ANDATA_E_RITORNO = [("whitesur", "notte"), ("neferos", "notte"), ("whitesur", "giorno"), ("neferos", "giorno"), ("whitesur", "notte"),
                    ("whitesur", "giorno"), ("neferos", "notte")]
# Che cosa deve esserci scritto, letto come lo leggono le app: scelte della persona, poi quelle del tema, poi quelle del sistema
LEGGI_KDE = r"""
import json, os, re, subprocess, pathlib
casa = pathlib.Path.home(); dati = {}
def k(file, gruppo, chiave):
    return subprocess.run(["kreadconfig6", "--file", file, "--group", gruppo, "--key", chiave], capture_output=True, text=True).stdout.strip()
for nome, dove in {"tema": ("kdeglobals", "KDE", "LookAndFeelPackage"), "colori": ("kdeglobals", "General", "ColorScheme"), "stile": ("kdeglobals", "KDE", "widgetStyle"),
                   "icone": ("kdeglobals", "Icons", "Theme"), "bordi": ("kwinrc", "org.kde.kdecoration2", "theme"), "plasma": ("plasmarc", "Theme", "name"),
                   "kvantum": ("Kvantum/kvantum.kvconfig", "General", "theme"), "terminale": ("konsolerc", "LightDarkTheme", "DarkThemeProfile"),
                   "notte": ("kdeglobals", "KDE", "DefaultDarkLookAndFeel"), "giorno": ("kdeglobals", "KDE", "DefaultLightLookAndFeel"),
                   "da solo": ("kdeglobals", "KDE", "AutomaticLookAndFeel")}.items():
    dati[nome] = k(*dove)
gtk = casa / ".config/gtk-4.0"
dati["gtk"] = next((s for s in ("neferos", "whitesur") if (gtk / "neferos-colori.css").read_bytes() == pathlib.Path(f"/usr/share/neferos/gtk/{s}-colori.css").read_bytes()), "?")
dati["gtk.css"] = "neferos-colori" in (gtk / "gtk.css").read_text()
# Una finestra del terminale gia' aperta deve cambiare anche lei. Se non ce n'e' nessuna non c'e' niente da guardare
def chiede(*cosa):
    return subprocess.run(["gdbus", "call", "--session", "--dest", *cosa], capture_output=True, text=True).stdout
aperto = re.search(r"org\.kde\.konsole-\d+", chiede("org.freedesktop.DBus", "--object-path", "/org/freedesktop/DBus", "--method", "org.freedesktop.DBus.ListNames"))
dati["terminale aperto"] = chiede(aperto[0], "--object-path", "/Sessions/1", "--method", "org.kde.konsole.Session.profile").strip("(',)\n") if aperto else None
print(json.dumps(dati))
"""
LEGGI_GNOME = r"""
import json, pathlib, subprocess
casa = pathlib.Path.home(); dati = {}
for nome, chiave in {"tema": "gtk-theme", "scuro": "color-scheme", "icone": "icon-theme", "risalto": "accent-color"}.items():
    dati[nome] = subprocess.run(["gsettings", "get", "org.gnome.desktop.interface", chiave], capture_output=True, text=True).stdout.strip().strip("'")
dati["terminale"] = subprocess.run(["dconf", "read", "/org/gnome/Ptyxis/Profiles/6e656665726f73000000000000000001/palette"], capture_output=True, text=True).stdout.strip().strip("'")
gtk = casa / ".config/gtk-4.0"
for foglio in ("colori", "oro"):
    dati["gtk " + foglio] = next((s for s in ("neferos", "whitesur") if (gtk / f"neferos-{foglio}.css").read_bytes() == pathlib.Path(f"/usr/share/neferos/gtk/{s}-{foglio}.css").read_bytes()), "?")
dati["gtk.css"] = "neferos-oro" in (gtk / "gtk.css").read_text()
print(json.dumps(dati))
"""


def atteso(gnome, stile, modo):
    ws, scuro = stile == "whitesur", modo == "notte"
    if gnome:
        return {"tema": (("WhiteSur-Chiaro", "WhiteSur-Scuro") if ws else ("NeferOS-Giorno", "NeferOS-Notte"))[scuro], "scuro": "prefer-dark" if scuro else "default",
                "icone": ("NeferOS" if ws else "") + ("WhiteSur-dark" if scuro else "WhiteSur-light"), "risalto": "blue" if ws else "yellow", "terminale": "WhiteSur" if ws else "NeferOS",
                "gtk colori": stile, "gtk oro": stile, "gtk.css": True}
    coppia = {"notte": "org.neferos.whitesur.scuro.desktop" if ws else "org.neferos.desktop", "giorno": "org.neferos.whitesur.chiaro.desktop" if ws else "org.neferos.giorno.desktop"}
    colori = ("NeferOSWhiteSurChiaro", "NeferOSWhiteSurScuro") if ws else ("NeferOSGiorno", "NeferOSNotte")
    bordi = ("whitesur-chiaro", "whitesur-scuro") if ws else ("giorno", "notte")
    return {"tema": coppia[modo], "colori": colori[scuro], "plasma": colori[scuro], "stile": "kvantum-dark" if scuro else "kvantum", "icone": ("NeferOS" if ws else "") + ("WhiteSur-dark" if scuro else "WhiteSur"),
            "bordi": f"__aurorae__svg__NeferOS-{bordi[scuro]}", "kvantum": "NeferOSWhiteSur" if ws else "NeferOS", "terminale": "WhiteSur scuro" if ws else "NeferOS",
            "gtk": stile, "gtk.css": True, "da solo": "false", "terminale aperto": {"whitesurnotte": "WhiteSur scuro", "whitesurgiorno": "WhiteSur chiaro", "neferosnotte": "NeferOS"}.get(stile + modo, "NeferOS Giorno"), **coppia}


def guarda(pc, gnome, stile, modo, difetti, dove, salta=()):
    codice, testo = pc.python(LEGGI_GNOME if gnome else LEGGI_KDE)
    try:
        ora = json.loads(testo.splitlines()[-1])
    except (ValueError, IndexError):
        difetti.append(f"temi, {dove}: non si legge com'è messo, {testo[-300:]}")
        return
    storti = {nome: (ora.get(nome), vero) for nome, vero in atteso(gnome, stile, modo).items() if ora.get(nome) != vero and nome not in salta and (ora.get(nome) is not None or nome != "terminale aperto")}
    print(f"    {dove}: {'tutto a posto' if not storti else storti}", flush=True)
    difetti.extend(f"temi, {dove}: {nome} è {e!r} invece di {v!r}" for nome, (e, v) in storti.items())


# Senza i file che cambiano per conto loro mentre si guarda, e senza le tre righe uguali alle impostazioni del sistema
FOTOGRAFIA = r"""cd ~ && find .config .local/share/konsole .local/share/aurorae .local/share/org.gnome.Ptyxis -type f \
    ! -path '*/pulse/*' ! -path '*/session/*' ! -path '*/dconf/*' ! -name '*staterc' ! -name 'plasma-org.kde.plasma.desktop-appletsrc' ! -name 'kactivitymanagerd*' ! -name 'baloo*' \
    ! -name 'kded*' ! -name 'powermanagement*' ! -name 'user-dirs*' ! -name 'dolphinrc' ! -name 'katerc' ! -name 'konsolesshconfig' ! -name 'recently-used*' ! -name 'colors.css' 2>/dev/null | sort | while read -r f; do echo "=== $f"; cat "$f"; echo; done |
    grep -vxE '(DefaultDarkLookAndFeel|LookAndFeelPackage)=org.neferos.desktop|DefaultLightLookAndFeel=org.neferos.giorno.desktop'"""


def finestre(pc, gnome):
    for comando in (("nautilus --new-window", "ptyxis --new-window", "gnome-text-editor", "virt-manager") if gnome else
                    ("dolphin --new-window \"$HOME\"", "konsole --workdir \"$HOME\"", "kate", "systemsettings kcm_kscreen")):
        pc.apri(comando)
        time.sleep(7)
    if not gnome:
        pc.persona("""cat >/tmp/posa.js <<'FINE'
const dove = { "dolphin": [40, 50, 900, 480], "konsole": [980, 50, 900, 480], "kate": [40, 550, 900, 430], "systemsettings": [980, 550, 900, 430] };
for (const f of workspace.windowList()) { const nome = String(f.resourceClass); for (const n in dove) if (nome.includes(n)) { const [x, y, w, h] = dove[n]; f.frameGeometry = { x: x, y: y, width: w, height: h }; } }
FINE
n=$(qdbus-qt6 org.kde.KWin /Scripting org.kde.kwin.Scripting.loadScript /tmp/posa.js posa); qdbus-qt6 org.kde.KWin "/Scripting/Script$n" org.kde.kwin.Script.run; sleep 1""")


def risponde(pc, gnome):
    """Il desktop risponde a chi lo chiama? Se e' fermo restano fermi anche i programmi che si aprono."""
    chi, dove = ("org.gnome.Shell", "/org/gnome/Shell") if gnome else ("org.kde.KWin", "/KWin")
    return pc.persona(f"gdbus call --session --timeout 25 --dest {chi} --object-path {dove} --method org.freedesktop.DBus.Peer.Ping", 60)[0] == 0


def e_fermo(pc, gnome, racconta, difetti, dove):
    """Che cosa stava facendo il desktop quando si e' fermato: lo si fa cadere, e systemd scrive le funzioni in corso."""
    difetti.append(f"temi, {dove}: il desktop e' fermo")
    nome = "gnome-shell" if gnome else "kwin_wayland"
    racconta(f"IL DESKTOP E' FERMO, {dove}", pc.root(f"""p=$(pgrep -u 1000 -x {nome} | head -1); top -b -H -n 2 -d 3 -p $p | tail -n 16; grep -E 'State|voluntary' /proc/$p/status; free -m | head -2
for t in /proc/$p/task/*; do echo "$(<$t/comm): $(cat $t/wchan) $(grep -E '^State' $t/status)"; done | sort | uniq -c | head -40
journalctl -b --no-pager -o short-monotonic -n 60 | cut -c1-260
kill -ABRT $p; sleep 25; coredumpctl info --no-pager $p | grep -vE '^ +(Module|libdw|Stack trace of thread [0-9]+:$)' | cut -c1-200 | head -130"""), False)


def temi(pc, gnome, utente, racconta, difetti, entra, aspetta):
    pc.persona("pkill -f bin/neferos-portale; true")
    pc.apri("gnome-session-inhibit --inhibit idle sleep infinity" if gnome else "kde-inhibit --power --screenSaver sleep infinity")
    pc.fuori_dai_piedi()
    guarda(pc, gnome, "neferos", "notte", difetti, "appena entrati", ("da solo", "terminale") if not gnome else ())
    finestre(pc, gnome)
    pc.foto("temi-prima", 5)
    # La prima volta il Portale scrive "non da solo": si fa prima della fotografia, cosi' resta solo quello che lascia il giro
    racconta("NeferOS notte", pc.python("import pc\npc.metti_tema('neferos', 'notte')", 200))
    time.sleep(8)
    prima = pc.persona(FOTOGRAFIA)[1]
    for n, (stile, modo) in enumerate(ANDATA_E_RITORNO):
        inizio = time.time()
        racconta(f"{stile} {modo}", pc.python(f"import pc\npc.metti_tema({stile!r}, {modo!r})\nassert pc.tema() == ({stile!r}, {modo!r}), pc.tema()", 200))
        print(f"    in {time.time() - inizio:.1f} s")
        pc.foto(f"temi-{n + 1}-{stile}-{modo}", 7)
        if not risponde(pc, gnome):
            return e_fermo(pc, gnome, racconta, difetti, f"{n + 1}, {stile} {modo}")
        guarda(pc, gnome, stile, modo, difetti, f"{n + 1}, {stile} {modo}")
    # Ancora e ancora, piu' in fretta: qualcosa potrebbe rompersi solo ogni tanto
    pesava = pc.persona(f"ps -o rss= -p $(pgrep -u $UID -x {'gnome-shell' if gnome else 'kwin_wayland'})")[1].strip()
    for n in range(35):
        stile, modo = ANDATA_E_RITORNO[n % 7]
        esito = pc.python(f"import pc\npc.metti_tema({stile!r}, {modo!r})", 200)
        time.sleep(1)
        if esito[0] or not risponde(pc, gnome):
            print(esito)
            return e_fermo(pc, gnome, racconta, difetti, f"di seguito, {n + 1}, {stile} {modo}")
    print(f"    35 cambi di seguito: il desktop risponde; pesava {pesava} kB, adesso", pc.persona(f"ps -o rss= -p $(pgrep -u $UID -x {'gnome-shell' if gnome else 'kwin_wayland'})")[1].strip())
    time.sleep(6)
    dopo = pc.persona(FOTOGRAFIA)[1]
    if prima != dopo:
        import difflib
        diverse = [r for r in difflib.unified_diff(prima.splitlines(), dopo.splitlines(), "prima", "dopo", lineterm="", n=2)]
        print("Dopo il giro è cambiato questo:\n" + "\n".join(diverse[:120]))
        difetti.append(f"temi: dopo il ritorno restano {sum(r[:1] in '+-' for r in diverse)} righe diverse")
    else:
        print("Dopo il giro la cartella personale è identica a prima")
    if gnome:
        dalle_impostazioni_gnome(pc, difetti)
    else:
        dalle_impostazioni_kde(pc, racconta, difetti)
    # Dopo un riavvio deve esserci ancora lo stile scelto, nelle finestre aperte da nuove
    racconta("WhiteSur chiaro, e riavvio", pc.python("import pc\npc.metti_tema('whitesur', 'giorno')", 200))
    time.sleep(5)
    # Come chi aveva scelto WhiteSur prima del 2 gennaio 2027, quando le icone erano le stesse di NeferOS, e poi ha aggiornato
    pc.persona("gsettings set org.gnome.desktop.interface icon-theme WhiteSur-light" if gnome else
               'kwriteconfig6 --file "$HOME/.config/kdedefaults/kdeglobals" --group Icons --key Theme WhiteSur; echo prima >"$HOME/.local/state/neferos/impronta"')
    pc.root("systemctl reboot")
    time.sleep(30)
    aspetta(pc, "true", 420, "la porta, dopo il riavvio")
    entra(pc)
    guarda(pc, gnome, "whitesur", "giorno", difetti, "dopo il riavvio")
    finestre(pc, gnome)
    pc.foto("temi-dopo-il-riavvio", 5)
    pc.apri("neferos-portale --sezione aspetto")
    pc.foto("temi-portale-whitesur", 14)
    racconta("NeferOS notte, con il Portale aperto", pc.python("import pc\npc.metti_tema('neferos', 'notte')", 200))
    pc.foto("temi-portale-neferos", 9)
    guarda(pc, gnome, "neferos", "notte", difetti, "ritorno dopo il riavvio")
    pc.apri("neferos-portale --sezione inizio")
    pc.foto("temi-portale-inizio", 9)


def dalle_impostazioni_kde(pc, racconta, difetti):
    """Chi sceglie dalle Impostazioni di KDE non passa da noi: il resto lo allinea neferos-tema.path."""
    for pacchetto, stile, modo in (("org.neferos.whitesur.scuro.desktop", "whitesur", "notte"), ("org.neferos.desktop", "neferos", "notte"),
                                   ("org.neferos.whitesur.chiaro.desktop", "whitesur", "giorno"), ("org.neferos.giorno.desktop", "neferos", "giorno")):
        racconta(f"dalle Impostazioni: {pacchetto}", pc.persona(f"plasma-apply-lookandfeel --apply {pacchetto}", 200))
        pc.foto(f"temi-impostazioni-{stile}-{modo}", 9)
        guarda(pc, False, stile, modo, difetti, f"dalle Impostazioni, {stile} {modo}")
    racconta("dalle Impostazioni: Brezza, che non è nostro", pc.persona("plasma-apply-lookandfeel --apply org.kde.breezedark.desktop", 200))
    pc.foto("temi-brezza", 9)
    codice, testo = pc.python(LEGGI_KDE + "\nassert dati['stile'].lower() == 'breeze' and not dati['gtk.css'], dati\nimport pc\nassert pc.tema() == ('', ''), pc.tema()")
    if codice:
        difetti.append(f"temi, con Brezza: {testo[-400:]}")
    for stile in ("neferos", "whitesur", "neferos"):
        racconta(f"{stile}, da solo", pc.python(f"import pc\npc.metti_tema({stile!r}, 'auto')\nassert pc.tema() == ({stile!r}, 'auto'), pc.tema()", 200))
        pc.foto(f"temi-{stile}-auto", 9)
        # Se adesso e' notte o giorno lo decide KDE
        codice, testo = pc.python(LEGGI_KDE)
        ora = json.loads(testo.splitlines()[-1])
        modo = "notte" if ora["tema"] == ora["notte"] else "giorno"
        guarda(pc, False, stile, modo, difetti, f"{stile} da solo, adesso {modo}", ("da solo",))
    racconta("NeferOS notte", pc.python("import pc\npc.metti_tema('neferos', 'notte')\nassert pc.tema() == ('neferos', 'notte'), pc.tema()", 200))
    guarda(pc, False, "neferos", "notte", difetti, "dopo il cambio da solo")
    racconta("che cosa dice neferos-tema", pc.root("journalctl -b --no-pager -o cat _SYSTEMD_USER_UNIT=neferos-tema.service | sort | uniq -c | sort -rn | head -20"))


def dalle_impostazioni_gnome(pc, difetti):
    """Chi cambia il tema delle app da Ritocchi, o accende lo stile scuro dalle impostazioni rapide."""
    for comando, stile, modo in (("gtk-theme WhiteSur-Scuro", "whitesur", "notte"), ("color-scheme default", "whitesur", "giorno"), ("color-scheme prefer-dark", "whitesur", "notte"),
                                 ("gtk-theme NeferOS-Notte", "neferos", "notte")):
        pc.persona(f"gsettings set org.gnome.desktop.interface {comando}")
        pc.foto(f"temi-impostazioni-{stile}-{modo}", 7)
        guarda(pc, True, stile, modo, difetti, f"dalle impostazioni, {comando}")
    # Chi ha scelto un suo colore in risalto se lo tiene
    pc.persona("gsettings set org.gnome.desktop.interface accent-color green; sleep 2; gsettings set org.gnome.desktop.interface gtk-theme WhiteSur-Scuro")
    pc.foto("temi-verde", 7)
    codice, testo = pc.python(LEGGI_GNOME + "\nassert dati['risalto'] == 'green' and not dati['gtk.css'], dati")
    if codice:
        difetti.append(f"temi, con il suo colore: {testo[-400:]}")
    pc.persona("gsettings set org.gnome.desktop.interface gtk-theme NeferOS-Notte; sleep 2; gsettings reset org.gnome.desktop.interface accent-color; sleep 3")
    guarda(pc, True, "neferos", "notte", difetti, "tolto il verde")
