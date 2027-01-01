"""La barra come su Windows, a scelta: la domanda al primo accesso con il mouse vero, che cosa cambia nelle finestre, nel menu e sul desktop,
e che tornando indietro ci sia tutto quello che c'era, anche quello che la persona ha aggiunto. Poi il riavvio e "ujust neferos-aspetto"."""
import time

CHIUDI = "pkill -f 'bin/neferos-(portale|gaming-center)'; pkill -x 'dolphin|kate|konsole|systemsettings'; sleep 1; true"
SVEGLIO = "kde-inhibit --power --screenSaver sleep infinity"
PULSANTI = ("grep -A3 'org.kde.kdecoration2' ~/.config/kwinrc; grep -H decoration-layout ~/.config/gtk-{3,4}.0/settings.ini; "
            "gsettings get org.gnome.desktop.wm.preferences button-layout; true")
# Quello che c'e' nei pannelli, letto da Plasma, e che cosa ne pensa il Portale
COM_E = """
import json, barra, scrivania
script = '''print(JSON.stringify(panels().map(p => ({dove: p.location, alta: p.height, larga: p.lengthMode, staccata: p.floating, pezzi: p.widgets().map(w => w.type),
    fissate: p.widgets("org.kde.plasma.icontasks").map(w => { w.currentConfigGroup = ["General"]; return w.readConfig("launchers", []); })}))));'''
ora = json.loads(barra._plasma("evaluateScript", script))
print(json.dumps(ora, indent=1)); print(barra.quale(), scrivania.scelte())
"""
A_DESTRA = 'assert barra.quale() == "windows" and len(ora) == 1 and {"computer", "cestino"} <= scrivania.scelte() and barra._pulsanti_scelti() == barra.PULSANTI\n'
COME_PRIMA = 'assert barra.quale() == "neferos" and len(ora) == 2 and not {"computer", "cestino"} & scrivania.scelte() and set(barra._pulsanti_scelti().values()) == {None}\n'
FISSA_E_AGGIUNGI = """
print(barra._plasma("evaluateScript", '''for (const p of panels()) {
    for (const w of p.widgets("org.kde.plasma.icontasks")) {
        w.currentConfigGroup = ["General"];
        w.writeConfig("launchers", [...w.readConfig("launchers", []), "applications:org.kde.kate.desktop"]);
        w.reloadConfig();
    }
    if (p.location == "top") {
        const nota = p.addWidget("org.kde.plasma.colorpicker");
        nota.currentConfigGroup = ["General"];
        nota.writeConfig("history", ["#f2b755", "#1c2240"]);
    }
}'''))
"""


def prova(pc, a):
    pc.apri(SVEGLIO)
    pc.foto("domanda", 2)
    print(pc.persona(PULSANTI)[1], flush=True)
    prima = pc.persona('ls -A "$(xdg-user-dir DESKTOP)"; grep -v "^$" ~/.config/kwinrc')[1]
    a.racconta("al primo accesso", pc.python(COM_E + COME_PRIMA))

    # Il mouse sulla seconda tessera, e poi il pulsante: la finestra del Portale e' al centro
    pc.clic(1140, 563)
    pc.foto("domanda-windows", 8)
    a.racconta("come su Windows", pc.python(COM_E + A_DESTRA))
    pc.clic(959, 719)
    pc.fuori_dai_piedi()
    pc.foto("portale-con-windows", 4)
    print(pc.persona(PULSANTI)[1], flush=True)
    pc.persona(CHIUDI)
    pc.fuori_dai_piedi()
    pc.foto("desktop-windows", 4)

    # Le finestre: KDE con il suo menu dentro, GTK 4 con i pulsanti a destra
    for nome, comando, secondi in (("kate", "kate", 9), ("dolphin", "dolphin", 7), ("gaming-center", "neferos-gaming-center", 12)):
        pc.apri(comando)
        pc.foto(f"windows-{nome}", secondi)
    pc.persona(CHIUDI)
    pc.tasti("meta_l")
    pc.foto("windows-menu-con-il-tasto", 5)
    pc.tasti("esc")
    pc.clic(1860, 1055)
    pc.foto("windows-calendario", 4)
    pc.tasti("esc")
    pc.clic(28, 1055)
    pc.foto("windows-menu-con-il-mouse", 4)
    pc.tasti("esc")
    pc.fuori_dai_piedi()

    # Cambiando stile la barra resta quella, e i pulsanti restano a destra
    for stile, modo in (("neferos", "giorno"), ("whitesur", "giorno"), ("whitesur", "notte"), ("neferos", "notte")):
        a.racconta(f"{stile} {modo}", pc.python(f"import pc\npc.metti_tema({stile!r}, {modo!r})\nimport time; time.sleep(4)\n{COM_E}{A_DESTRA}", 200))
        pc.apri("dolphin")
        pc.foto(f"windows-{stile}-{modo}", 8)
        pc.persona(CHIUDI)

    # Su un portatile con lo schermo fitto, e con la scritta piu' grande
    pc.persona("kscreen-doctor output.1.scale.1.5; sleep 5")
    pc.foto("windows-ingrandita", 5)
    pc.persona("kscreen-doctor output.1.scale.1; sleep 4")

    # Indietro: torna com'era. Poi la persona fissa un'app e aggiunge un pezzo in alto, e va avanti e indietro
    a.racconta("di nuovo NeferOS", pc.python(f"import barra\nbarra.metti('neferos')\n{COM_E}{COME_PRIMA}"))
    pc.foto("di-nuovo-neferos", 6)
    dopo = pc.persona('ls -A "$(xdg-user-dir DESKTOP)"; grep -v "^$" ~/.config/kwinrc')[1]
    print("kwinrc e desktop prima:\n", prima, "\ndopo:\n", dopo, flush=True)
    a.racconta("un'app fissata e un pezzo in più", pc.python(f"import barra, time\n{FISSA_E_AGGIUNGI}\ntime.sleep(3)\n{COM_E}"))
    pc.foto("neferos-con-le-sue-cose", 3)
    a.racconta("come su Windows, con l'app fissata", pc.python(f"import barra\nbarra.metti('windows')\n{COM_E}{A_DESTRA}assert 'kate' in ora[0]['fissate'][0][-1], ora[0]['fissate']"))
    pc.foto("windows-con-le-sue-cose", 6)
    a.dice("Riavvio: deve restare")
    pc.root("systemctl reboot")
    time.sleep(30)
    a.aspetta(pc, "true", 600, "la porta, dopo il riavvio")
    a.entra(pc)
    pc.persona(CHIUDI)
    pc.apri(SVEGLIO)
    pc.fuori_dai_piedi()
    pc.foto("windows-dopo-il-riavvio", 4)
    a.racconta("dopo il riavvio", pc.python(COM_E + A_DESTRA))
    a.racconta("di nuovo NeferOS, con le sue cose", pc.python(f"""import barra
barra.metti('neferos')
{COM_E}{COME_PRIMA}
assert any('kate' in f[-1] for p in ora for f in p['fissate']), "manca l'app fissata"
assert any('org.kde.plasma.colorpicker' in p['pezzi'] for p in ora), "manca il pezzo aggiunto"
print(barra._plasma('evaluateScript', '''for (const p of panels()) for (const w of p.widgets("org.kde.plasma.colorpicker")) {{ w.currentConfigGroup = ["General"]; print(w.readConfig("history", [])); }}'''))"""))
    pc.foto("neferos-dopo-il-riavvio", 6)

    # Il Portale con la scelta, e la ricetta che rimette tutto com'era il primo giorno
    pc.python("import barra\nbarra.metti('windows')")
    pc.apri("neferos-portale --sezione aspetto")
    pc.foto("portale-aspetto", 12)
    pc.persona(CHIUDI)
    a.racconta("ujust neferos-aspetto", pc.persona("echo s | ujust neferos-aspetto notte; sleep 8; test ! -e ~/.local/state/neferos/barra.json", 240))
    a.racconta("com'era il primo giorno", pc.python(COM_E + COME_PRIMA + "assert not any('kate' in f[-1] for p in ora for f in p['fissate'])"))
    print(pc.persona(PULSANTI)[1], flush=True)
    pc.foto("com-era-il-primo-giorno", 6)
