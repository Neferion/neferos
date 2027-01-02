"""Chi ha già NeferOS non reinstalla: gli arriva l'aggiornamento. Qui si parte dalla versione stabile, la si usa un po' come una persona,
si passa a quella nuova e si guarda che le sue scelte siano rimaste e che il resto sia arrivato. Lo chiama giro.py --aggiornamento.

La versione nuova la dà un piccolo deposito acceso sul computer che ospita il PC virtuale (.github/actions/giro).
"""
import time

import temi

# Quello che una persona potrebbe aver scelto prima dell'aggiornamento
SCELTE_KDE = r"""
plasma-apply-lookandfeel --apply org.neferos.giorno.desktop >/dev/null 2>&1; sleep 6
plasma-apply-wallpaperimage /usr/share/wallpapers/NeferOS-Eclisse >/dev/null 2>&1
kwriteconfig6 --file kdeglobals --group KDE --key AnimationDurationFactor 0.5
kwriteconfig6 --file konsolerc --group KonsoleWindow --key RememberWindowSize false
echo "alias ciao='echo ciao'" >>~/.bashrc
mkdir -p ~/Documenti; echo "un file mio" >~/Documenti/mio.txt
"""
SCELTE_GNOME = r"""
gsettings set org.gnome.desktop.interface color-scheme default; sleep 3
gsettings set org.gnome.desktop.interface clock-show-seconds true
gsettings set org.gnome.shell favorite-apps "['steam.desktop', 'org.gnome.Nautilus.desktop', 'org.neferos.GamingCenter.desktop']"
echo "alias ciao='echo ciao'" >>~/.bashrc
mkdir -p ~/Documenti; echo "un file mio" >~/Documenti/mio.txt
"""
CONTROLLA_KDE = r"""
set -e
grep -q "alias ciao" ~/.bashrc; [ "$(cat ~/Documenti/mio.txt)" = "un file mio" ]
[ "$(kreadconfig6 --file kdeglobals --group KDE --key AnimationDurationFactor)" = 0.5 ]; [ "$(kreadconfig6 --file konsolerc --group KonsoleWindow --key RememberWindowSize)" = false ]
grep -q "NeferOS-Eclisse" ~/.config/plasma-org.kde.plasma.desktop-appletsrc
echo "le scelte ci sono tutte"
"""
CONTROLLA_GNOME = r"""
set -e
grep -q "alias ciao" ~/.bashrc; [ "$(cat ~/Documenti/mio.txt)" = "un file mio" ]
[ "$(gsettings get org.gnome.desktop.interface clock-show-seconds)" = true ]; gsettings get org.gnome.shell favorite-apps | grep -q "^\['steam.desktop', 'org.gnome.Nautilus.desktop', 'org.neferos.GamingCenter.desktop'\]$"
echo "le scelte ci sono tutte"
"""
# Le impronte della versione accesa, di quella che aspetta il riavvio e di quella a cui si può tornare
IMPRONTE = """bootc status --format json | python3 -c '
import json, sys
stato = json.load(sys.stdin)["status"]
print(*(((stato.get(quale) or {}).get("image") or {}).get("imageDigest", "-") for quale in ("booted", "staged", "rollback")))'"""


def aggiornamento(pc, gnome, racconta, difetti, entra, aspetta, immagine):
    def impronte(quando):
        lette = racconta(f"impronte, {quando}", pc.root(IMPRONTE)).split()[-3:]
        return lette if len(lette) == 3 else ["?"] * 3

    pc.persona("pkill -f bin/neferos-portale; true")
    racconta("prima", pc.root("cat /usr/share/neferos/versione; bootc status | head -20"))
    vecchia = impronte("prima")[0]
    racconta("le scelte di una persona", pc.persona(SCELTE_GNOME if gnome else SCELTE_KDE, 200), False)
    pc.foto("aggiornamento-prima", 6)
    # Il deposito qui accanto non ha un certificato
    pc.root("mkdir -p /etc/containers/registries.conf.d; printf '[[registry]]\\nlocation = \"10.0.2.2:5000\"\\ninsecure = true\\n' >/etc/containers/registries.conf.d/giro.conf")
    inizio = time.time()
    racconta("bootc switch", (lambda esito: (esito[0], esito[1][-900:]))(pc.root(f"set -o pipefail; systemctl stop uupd.timer; bootc switch {immagine} 2>&1 | tail -8", tempo=3000)))
    print(f"    in {time.time() - inizio:.0f} s")
    nuova = impronte("scaricata")[1]
    if not nuova.startswith("sha256:") or nuova == vecchia:
        difetti.append(f"aggiornamento: dopo bootc switch aspetta il riavvio {nuova}, e la versione accesa è {vecchia}")
    pc.root("systemctl reboot")
    time.sleep(30)
    aspetta(pc, "true", 600, "la porta, dopo l'aggiornamento")
    entra(pc)
    racconta("dopo", pc.root("cat /usr/share/neferos/versione; bootc status | head -20"))
    if (trovate := impronte("dopo il riavvio"))[0] != nuova or trovate[2] != vecchia:
        difetti.append(f"aggiornamento: dopo il riavvio è accesa {trovate[0]} e si può tornare a {trovate[2]}, invece di {nuova} e {vecchia}")
    pc.foto("aggiornamento-dopo", 8)
    racconta("le scelte di prima", pc.persona(CONTROLLA_GNOME if gnome else CONTROLLA_KDE))
    # Lo sfondo o il colore scelto non c'entrano: ogni pezzo del tema deve essere quello di Giorno
    temi.guarda(pc, gnome, "neferos", "giorno", difetti, "dopo l'aggiornamento", () if gnome else ("da solo",))
    for stile, modo in (("whitesur", "giorno"), ("neferos", "giorno")):
        racconta(f"dopo l'aggiornamento, {stile} {modo}", pc.python(f"import pc\npc.metti_tema({stile!r}, {modo!r})\nassert pc.tema() == ({stile!r}, {modo!r}), pc.tema()", 200))
        pc.foto(f"aggiornamento-{stile}-{modo}", 8)
        temi.guarda(pc, gnome, stile, modo, difetti, f"dopo l'aggiornamento, {stile} {modo}")
    # E chi si pente torna indietro
    racconta("si torna alla versione di prima", pc.root("set -o pipefail; bootc rollback 2>&1 | tail -3"))
    pc.root("systemctl reboot")
    time.sleep(30)
    aspetta(pc, "true", 600, "la porta, dopo il ritorno")
    entra(pc)
    racconta("tornati", pc.root("cat /usr/share/neferos/versione; bootc status | head -12"))
    if (trovata := impronte("dopo il ritorno")[0]) != vecchia:
        difetti.append(f"ritorno: è accesa {trovata}, invece di {vecchia}")
    pc.foto("aggiornamento-tornati", 8)
    racconta("le scelte dopo il ritorno", pc.persona(CONTROLLA_GNOME if gnome else CONTROLLA_KDE))
