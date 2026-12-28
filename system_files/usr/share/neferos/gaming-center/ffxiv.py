"""Final Fantasy XIV: fa andare d'accordo XIVLauncher, TexTools e ReShade.

Su Windows si trovano perché stanno tutti al loro posto. Qui ogni programma vive in un Windows finto tutto suo, e per anni
la via è stata infilarli nello stesso. Ma quello che hanno davvero in comune è la cartella del gioco: basta che la vedano.

  XIVLauncher  tiene il gioco e le sue impostazioni nella cartella della persona, fuori dal suo Windows finto
  ReShade      è un file dentro la cartella del gioco, e XIVLauncher lo carica già da solo
  TexTools     cerca il gioco, Dalamud e le mod di Penumbra dove stanno su Windows: gli si fanno trovare quelli veri
"""

import contextlib
import json
import re
import shutil
import sqlite3
import tempfile
import zipfile
from pathlib import Path

import guida
from lingua import dico
from sistema import CASA, DATI, Problema, _scarica, _scarica_file

XIVLAUNCHER = CASA / ".xlcore"
SU_WINDOWS = "FINAL FANTASY XIV - A Realm Reborn"

# GPosingway: filtri e preset scelti per questo gioco, compresi quelli nati per GShade. Vuole una versione precisa di ReShade
GPOSINGWAY = "https://github.com/gposingway/gposingway/releases/latest/download/gposingway.zip"
FOGLIO = "https://raw.githubusercontent.com/gposingway/gposingway/main/README.md"
RESHADE = "https://reshade.me/downloads/ReShade_Setup_{}_Addon.exe"
PROVATO = "6.5.1"
# Il compilatore di Microsoft, preso dove lo prende winetricks. Quello di Wine non sa preparare questi filtri, e il gioco si chiude
COMPILATORE = ("https://raw.githubusercontent.com/mozilla/fxc2/master/dll/d3dcompiler_47.dll",
               "4432bbd1a390874f3f0a503d45cc48d346abc3a8c0213c289f4b615bf0ee84f3")
SEGNO = ".neferos-reshade.json"  # c'è solo se i file li abbiamo messi noi


def cartella_gioco():
    """La cartella che contiene boot e game, prima di tutto quella che usa XIVLauncher. None se il gioco non c'è."""
    posti = []
    with contextlib.suppress(OSError, TypeError):
        posti.append(re.search(r"^\s*GamePath\s*=\s*(.+?)\s*$", (XIVLAUNCHER / "launcher.ini").read_text(), re.M)[1])
    posti.append(XIVLAUNCHER / "ffxiv")
    posti += [libreria / "common" / nome for libreria in guida.librerie() for nome in ("FINAL FANTASY XIV Online", SU_WINDOWS)]
    return next((Path(p) for p in posti if (Path(p) / "game/ffxiv_dx11.exe").is_file()), None)


# --- ReShade -----------------------------------------------------------------------------------


def _dove():
    gioco = cartella_gioco()
    return gioco / "game" if gioco else None


def installato():
    dove = _dove()
    return dove is not None and (dove / SEGNO).exists()


def acceso():
    dove = _dove()
    return dove is not None and (dove / "dxgi.dll").exists()


def accendi(si):
    """ReShade è tutto in un file: con un altro nome il gioco non lo vede, e parte come se non ci fosse."""
    dove = _dove()
    prima, poi = ("dxgi.dll.spento", "dxgi.dll") if si else ("dxgi.dll", "dxgi.dll.spento")
    if dove and (dove / prima).exists():
        (dove / prima).replace(dove / poi)


def installa(compito):
    """Installa o aggiorna. I file si preparano a parte e si mettono al loro posto solo quando ci sono tutti."""
    dove = _dove()
    if not dove:
        raise Problema(dico("Non trovo Final Fantasy XIV. Installa XIVLauncher, fagli scaricare il gioco e poi riprova."))
    if shutil.disk_usage(dove).free < 2e9:
        raise Problema(dico("Per i filtri servono 2 GB liberi. Libera un po' di spazio e riprova."))
    with tempfile.TemporaryDirectory(prefix=".neferos-", dir=dove, ignore_cleanup_errors=True) as prov:
        prov = Path(prov)
        compito.avanti(None, dico("Cerco la versione giusta"))
        versione = _versione_di_reshade()
        _scarica_file(compito, RESHADE.format(versione), prov / "reshade.exe", dico("Scarico ReShade"))
        (prov / "dxgi.dll").write_bytes(_dll_di_reshade(prov / "reshade.exe"))
        indirizzo, impronta = COMPILATORE
        if _scarica_file(compito, indirizzo, prov / "d3dcompiler_47.dll", dico("Scarico il compilatore"), "sha256") != impronta:
            raise Problema(dico("Il file scaricato è rovinato. Riprova."))
        _scarica_file(compito, GPOSINGWAY, prov / "filtri.zip", dico("Scarico i filtri"))
        compito.avanti(None, dico("Estraggo"))
        dentro = prov / "dentro"
        with zipfile.ZipFile(prov / "filtri.zip") as pacco:
            for voce in pacco.infolist():
                compito.controlla()
                pacco.extract(voce, dentro)
        if not (dentro / "reshade-shaders/Shaders").is_dir() or not (dentro / "ReShade.ini").is_file():
            raise Problema(dico("Il pacchetto dei filtri non è fatto come mi aspettavo. Non ho installato niente."))
        _metti_al_posto(dove, prov, dentro)
        (dove / SEGNO).write_text(json.dumps({"reshade": versione}))


def _versione_di_reshade():
    """Quella con cui GPosingway è stato provato: la scrive nella sua pagina."""
    with contextlib.suppress(OSError, ValueError):
        if trovata := re.search(r"supported ReShade version\W+(\d+\.\d+\.\d+)", _scarica(FOGLIO).decode()):
            return trovata[1]
    return PROVATO


def _dll_di_reshade(installatore):
    """L'installatore ufficiale è un programma per Windows con in coda un archivio: serve un file solo."""
    try:
        with zipfile.ZipFile(installatore) as pacco:
            dll = pacco.read("ReShade64.dll")
    except (zipfile.BadZipFile, KeyError) as errore:
        raise Problema(dico("L'installatore di ReShade non è fatto come mi aspettavo. Non ho installato niente.")) from errore
    if not dll.startswith(b"MZ") or "ReShade".encode("utf-16le") not in dll:
        raise Problema(dico("Il file di ReShade non è quello giusto. Non ho installato niente."))
    return dll


def _metti_al_posto(dove, prov, dentro):
    nostro = (dove / SEGNO).exists()
    for nome in ("dxgi.dll", "ReShade.ini", "reshade-shaders"):
        vecchio = dove / nome
        if nome == "ReShade.ini" and vecchio.exists() and _filtri_da_wine(dove) in vecchio.read_text(errors="replace"):
            continue  # sono le impostazioni rimaste da un'altra volta
        if vecchio.exists() and not nostro and not (dove / f"{nome}.prima").exists():
            vecchio.rename(dove / f"{nome}.prima")  # c'era già un altro ReShade, o GShade: torna al suo posto disinstallando
    if (dove / "reshade-shaders").exists():
        (dove / "reshade-shaders").rename(prov / "vecchi")
    (dentro / "reshade-shaders").rename(dove / "reshade-shaders")
    _aggiungi_preset(dentro / "reshade-presets", dove / "reshade-presets")
    for posto in (dove / "gshade-presets", DATI / "gshade/gshade-presets", DATI / "GShade/gshade-presets"):
        _aggiungi_preset(posto, dove / "reshade-presets/GShade")
    if not (dove / "ReShade.ini").exists():
        (dentro / "ReShade.ini").rename(dove / "ReShade.ini")
    _sistema_i_percorsi(dove)
    (prov / "d3dcompiler_47.dll").replace(dove / "d3dcompiler_47.dll")
    spento = (dove / "dxgi.dll.spento").exists()
    (prov / "dxgi.dll").replace(dove / ("dxgi.dll.spento" if spento else "dxgi.dll"))


def _aggiungi_preset(da, a):
    """Quelli che ci sono già non si toccano: ReShade ci scrive dentro le modifiche della persona."""
    for file in da.rglob("*.ini") if da.is_dir() else ():
        arrivo = a / file.relative_to(da)
        if not arrivo.exists():
            arrivo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, arrivo)


def _filtri_da_wine(dove):
    return "Z:" + str(dove / "reshade-shaders").replace("/", "\\")


def _sistema_i_percorsi(dove):
    """Percorsi interi, come li vede il gioco: con quelli relativi, in alcune versioni di Wine, ReShade non trova i filtri."""
    base = _filtri_da_wine(dove)
    testo = (dove / "ReShade.ini").read_text(errors="replace")
    for chiave, cartella in (("EffectSearchPaths", "Shaders"), ("TextureSearchPaths", "Textures")):
        testo = re.sub(rf"^{chiave}=.*$", lambda _, r=f"{chiave}={base}\\{cartella}\\**": r, testo, flags=re.M)
    (dove / "ReShade.ini").write_text(testo)


def togli():
    """Via ReShade e i filtri. Restano i preset e le impostazioni, che da soli non fanno niente."""
    dove = _dove()
    if not dove:
        return
    for nome in ("dxgi.dll", "dxgi.dll.spento", "d3dcompiler_47.dll", "ReShade.log", SEGNO):
        (dove / nome).unlink(missing_ok=True)
    shutil.rmtree(dove / "reshade-shaders", ignore_errors=True)
    for nome in ("dxgi.dll", "ReShade.ini", "reshade-shaders"):
        prima = dove / f"{nome}.prima"
        if prima.exists():
            if (dove / nome).is_file():
                (dove / nome).unlink()
            prima.rename(dove / nome)


def cartella_preset():
    dove = _dove()
    return dove / "reshade-presets" if dove else None


# --- TexTools ----------------------------------------------------------------------------------


def _windows_di_textools():
    """Il Windows finto in cui Lutris ha messo TexTools."""
    try:
        with sqlite3.connect(f"file:{DATI / 'lutris/pga.db'}?mode=ro", uri=True, timeout=1) as db:
            righe = db.execute("SELECT directory FROM games WHERE slug = 'textools' AND installed = 1").fetchall()
    except sqlite3.Error:
        return None
    posti = [Path(r[0]) / sotto for r in righe if r[0] for sotto in ("", "prefix", "pfx")]
    return next((p for p in posti if (p / "drive_c").is_dir()), None)


def collega_textools():
    """Fa trovare a TexTools il gioco e le impostazioni di Dalamud, dove li cercherebbe su Windows. Se è già fatto non cambia niente."""
    windows, gioco = _windows_di_textools(), cartella_gioco()
    if not windows or not gioco:
        return
    collegamenti = [(windows / "drive_c/Program Files (x86)/SquareEnix" / SU_WINDOWS, gioco)]
    if XIVLAUNCHER.is_dir():
        collegamenti += [(roaming / "XIVLauncher", XIVLAUNCHER) for roaming in (windows / "drive_c/users").glob("*/AppData/Roaming")]
    for posto, vero in collegamenti:
        with contextlib.suppress(OSError):
            if posto.is_symlink() and posto.resolve() != vero.resolve():
                posto.unlink()
            if not posto.exists() and not posto.is_symlink():
                posto.parent.mkdir(parents=True, exist_ok=True)
                posto.symlink_to(vero)
