"""La barra del desktop KDE: quella di NeferOS, in alto e con il dock, o una sola in basso come su Windows.

La costruisce Plasma, con i suoi script. Passando da una all'altra quella che c'era si mette da parte così com'è: chi aveva spostato o aggiunto
qualcosa lo ritrova tornando indietro. Le app fissate invece sono sempre le stesse. Con la barra come su Windows i pulsanti delle finestre vanno a
destra e prendono la stessa forma, e sul desktop compaiono Questo PC e il Cestino, che nella barra non c'è più.
"""

import json
import re
import subprocess
import threading
import time
from pathlib import Path

from gi.repository import Gio, GLib

import scrivania
import sistema
from lingua import dico

NOMI = {"neferos": "NeferOS", "windows": dico("Come su Windows")}
RICORDO = Path(GLib.get_user_state_dir()) / "neferos/barra.json"
# La disposizione di partenza: sfondo, barra e dock. Lo sfondo qui non serve
DI_PARTENZA = Path("/usr/share/plasma/look-and-feel/org.neferos.desktop/contents/layouts/org.kde.plasma.desktop-layout.js")
COME_SU_WINDOWS = Path(__file__).parent / "barra-windows.js"
SUL_DESKTOP = ("computer", "cestino")
PULSANTI = {"ButtonsOnLeft": "", "ButtonsOnRight": "IAX"}
MENU = {"org.kde.plasma.kickoff", "org.kde.plasma.kicker", "org.kde.plasma.kickerdash"}
# Quando mette da parte un pannello, Plasma scrive gli elenchi in una riga sola e poi non li riconosce più
ELENCHI = {
    "launchers", "launcherUrls", "popupUrls", "extraItems", "hiddenItems", "knownItems", "shownItems", "disabledStatusNotifiers", "actionsOrder",
    "enabledCalendarPlugins", "selectedTimeZones", "systemFavorites", "favorites", "favoriteApps", "favoriteSystemActions", "hiddenApplications",
    "extraRunners", "sensorIds", "sensorColors", "textOnlySensorIds",
}  # fmt: skip
GUARDA = "print(JSON.stringify(panels().map(p => [p.location, p.widgets().map(w => w.type)])));"
TOGLI = """let fissate = %s;
for (const pannello of panels()) {
    for (const app of pannello.widgets("org.kde.plasma.icontasks")) {
        app.currentConfigGroup = ["General"];
        const sue = app.readConfig("launchers", []);
        if (sue.length)
            fissate = sue;
    }
}
for (const pannello of panels())
    pannello.remove();
"""
FISSA = """
for (const pannello of panels()) {
    for (const app of pannello.widgets("org.kde.plasma.icontasks")) {
        app.currentConfigGroup = ["General"];
        app.writeConfig("launchers", fissate);
        app.reloadConfig();
    }
}
"""
_una_alla_volta = threading.Lock()


def _chiama(chi, dove, interfaccia, metodo, *argomenti):
    cosa = GLib.Variant("(s)", argomenti) if argomenti else None
    return Gio.bus_get_sync(Gio.BusType.SESSION).call_sync(chi, dove, interfaccia, metodo, cosa, None, Gio.DBusCallFlags.NONE, 60000, None).unpack()


def _plasma(metodo, *argomenti):
    (risposta,) = _chiama("org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell", metodo, *argomenti)
    return risposta


def disegno(barra, stile, scuro):
    """L'immagine della tessera nel Portale, con le finestre e le icone dello stile di adesso."""
    return Path(__file__).parent / f"barra-{'' if stile == 'neferos' else f'{stile}-'}{barra}-{'notte' if scuro else 'giorno'}.jpg"


def quale():
    """"neferos", "windows", o niente se i pannelli la persona li ha messi in un altro modo."""
    con_il_menu = {dove for dove, pezzi in json.loads(_plasma("evaluateScript", GUARDA)) if MENU & set(pezzi)}
    return {("top",): "neferos", ("bottom",): "windows"}.get(tuple(con_il_menu), "")


def _elenco(scritto):
    """Un elenco come lo scrive KDE: le voci divise da virgole, e quelle dentro una voce con la barra davanti."""
    return [re.sub(r"\\(.)", r"\1", voce) for voce in re.split(r"(?<!\\),", scritto)] if scritto else []


def pannelli(testo):
    """I pannelli di adesso, dallo script con cui Plasma saprebbe rifare tutto il desktop: "var layout = {…}" e due comandi."""
    trovati = json.JSONDecoder().raw_decode(testo, testo.index("{"))[0]["panels"]
    for pannello in trovati:
        for pezzo in pannello["applets"]:
            for gruppo in pezzo["config"].values():
                gruppo.update({voce: _elenco(valore) for voce, valore in gruppo.items() if voce in ELENCHI and isinstance(valore, str)})
    return trovati


def costruisci(barra, da_parte=None):
    """Lo script che toglie i pannelli di adesso e mette questa barra: quella messa da parte, o quella di partenza."""
    disposizione = DI_PARTENZA.read_text(encoding="utf-8")
    fissate = re.search(r'writeConfig\("launchers", (\[.*?\])\)', disposizione, re.S)[1]
    if da_parte:
        nuova = f"getApiVersion(1).loadSerializedLayout({json.dumps({'serializationFormatVersion': '1', 'desktops': [], 'panels': da_parte})});"
    elif barra == "windows":
        nuova = COME_SU_WINDOWS.read_text(encoding="utf-8")
    else:
        nuova = disposizione[disposizione.index("// --- Barra in alto ---") :]
    return TOGLI % fissate + nuova + FISSA


def _leggi():
    try:
        return json.loads(RICORDO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _scrivi(ricordo):
    RICORDO.write_text(json.dumps(ricordo, ensure_ascii=False, indent=1), encoding="utf-8")


def _pulsanti_scelti():
    """I pulsanti delle finestre che la persona ha deciso da sé. Dove c'è None valgono quelli del tema."""
    try:
        gruppo = re.search(r"^\[org\.kde\.kdecoration2\]\n(.*?)(?=^\[|\Z)", (sistema.CONFIG / "kwinrc").read_text(encoding="utf-8"), re.M | re.S)
    except OSError:
        gruppo = None
    righe = dict(riga.split("=", 1) for riga in (gruppo[1] if gruppo else "").splitlines() if "=" in riga)
    return {chiave: righe.get(chiave) for chiave in PULSANTI}


def _metti_pulsanti(quali):
    """A che lato stanno. Che forma hanno lo sa neferos-tema, che guarda se in RICORDO ci sono quelli di prima."""
    for chiave, valore in quali.items():
        subprocess.run(["kwriteconfig6", "--notify", "--file", "kwinrc", "--group", "org.kde.kdecoration2", "--key", chiave, *(["--delete"] if valore is None else [valore])],
                       check=True, capture_output=True, timeout=20)
    _chiama("org.kde.KWin", "/KWin", "org.kde.KWin", "reconfigure")
    subprocess.run(["/usr/libexec/neferos-tema", "pulsanti"], check=True, capture_output=True, timeout=90)


def metti(nuova):
    with _una_alla_volta:
        ora = quale()
        if ora == nuova:
            return
        ricordo = _leggi()
        da_parte = ricordo.setdefault("pannelli", {})
        prima = pannelli(bytes(_plasma("dumpCurrentLayoutJS")).decode())
        if ora or nuova == "windows":
            da_parte[ora or "neferos"] = prima
        RICORDO.parent.mkdir(parents=True, exist_ok=True)
        _scrivi(ricordo)
        try:
            _plasma("evaluateScript", costruisci(nuova, da_parte.get(nuova)))
        except GLib.Error:
            # Senza barra non si resta: si rimette quella di prima
            _plasma("evaluateScript", costruisci(ora, prima))
            raise
        if nuova == "windows":
            ricordo["pulsanti"] = _pulsanti_scelti()
            _scrivi(ricordo)
            _metti_pulsanti(PULSANTI)
            ricordo["icone"] = [icona for icona in SUL_DESKTOP if icona not in scrivania.scelte()]
            for icona in ricordo["icone"]:
                scrivania.metti(icona, True)
                time.sleep(1.2)  # il desktop le mette in fila come arrivano: se arrivano insieme, a caso
        else:
            di_prima = ricordo.pop("pulsanti", dict.fromkeys(PULSANTI))
            _scrivi(ricordo)
            _metti_pulsanti(di_prima)
            for icona in ricordo.pop("icone", ()):
                scrivania.metti(icona, False)
        _scrivi(ricordo)


def rimetti():
    """Prima di "ujust neferos-aspetto", che rifà barra e dock da capo: pulsanti e icone tornano com'erano, e quello che era da parte non serve più."""
    metti("neferos")
    RICORDO.unlink(missing_ok=True)
