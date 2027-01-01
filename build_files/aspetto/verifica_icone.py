#!/usr/bin/env python3
"""Guarda le icone come le vede il desktop: stesso nome che usa il programma, stesso modo di cercarle. Esce con 1 se una non va.

Stile NeferOS: i nostri disegni devono arrivare a tutti i nomi per cui sono fatti, e i programmi degli altri devono mostrare l'icona che portano
con se'. Stile WhiteSur: tutto deve venire dal suo tema, e nessun disegno con il marchio di Apple. In tutti e due nessun programma del menu resta senza.
"""

import configparser
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import programmi  # noqa: E402
import whitesur  # noqa: E402

ICONE = Path("/usr/share/icons")
# Nel sistema ci sono gia', e hanno un'icona ufficiale
UFFICIALI = ("steam", "net.lutris.Lutris", "io.github.kolunmi.Bazaar", "input-remapper", "io.github.ublue_os.yafti_gtk")
# Questi si installano dopo: il tema non deve avere un disegno suo da mettere al posto del loro
NON_NOSTRE = (
    "firefox", "org.mozilla.firefox", "com.discordapp.Discord", "discord", "com.obsproject.Studio", "com.usebottles.bottles", "com.heroicgameslauncher.hgl",
    "org.prismlauncher.PrismLauncher", "org.libretro.RetroArch", "com.github.tchx84.Flatseal", "com.vysp3r.ProtonPlus", "google-chrome", "com.google.Chrome",
    "org.videolan.VLC", "vlc", "com.spotify.Client", "org.gimp.GIMP", "gimp", "org.libreoffice.LibreOffice", "org.telegram.desktop", "com.valvesoftware.Steam",
)


def leggi(tema):
    indice = configparser.ConfigParser(interpolation=None, strict=False)
    indice.optionxform = str
    indice.read(ICONE / tema / "index.theme", encoding="utf-8")
    return indice


def cartelle(tema, elenco="Directories"):
    indice = leggi(tema)
    capo = indice["Icon Theme"]
    for nome in filter(None, capo.get(elenco, "").split(",")):
        if nome in indice:
            misura = indice[nome].getint("Size")
            scorre = indice[nome].get("Type", "Threshold") == "Scalable"
            yield ICONE / tema / nome, (indice[nome].getint("MinSize", misura) if scorre else misura), (indice[nome].getint("MaxSize", misura) if scorre else misura)


def catena(primo):
    temi = [primo]
    for tema in temi:
        if (ICONE / tema / "index.theme").exists():
            temi += [t for t in leggi(tema)["Icon Theme"].get("Inherits", "").split(",") if t and t not in temi]
    return [t for t in temi if t != "hicolor"] + ["hicolor"]


TEMI = {primo: {tema: list(cartelle(tema)) for tema in catena(primo) if (ICONE / tema / "index.theme").exists()} for primo in ("WhiteSur-dark", "NeferOSWhiteSur-dark")}


DOPPIE = list(cartelle("WhiteSur-dark", "ScaledDirectories"))


def trova_doppia(nome, misura):
    """quello che sceglie KDE con lo schermo ingrandito: la prima cartella @2x di quella misura che ce l'ha"""
    return next((file for posto, minima, massima in DOPPIE if minima <= misura <= massima and (file := posto / f"{nome}.svg").exists()), None)


def trova(nome, misura=48, primo="WhiteSur-dark"):
    """il file che il desktop sceglie per questo nome"""
    if nome.startswith("/"):
        return Path(nome) if Path(nome).exists() else None
    for tema, posti in TEMI[primo].items():
        tipi = (".svg",) if programmi.KDE and "WhiteSur" in tema else (".png", ".svg")
        for tipo in tipi:
            trovati = [((minima - misura if misura < minima else (misura - massima) * 100 if misura > massima else 0), file)
                       for posto, minima, massima in posti if (file := posto / f"{nome}{tipo}").exists()]
            if trovati:
                return min(trovati, key=lambda t: t[0])[1]
    for tipo in (".svg", ".png", ".xpm"):
        if (file := Path(f"/usr/share/pixmaps/{nome}{tipo}")).exists():
            return file
    return None


def senza_icona(primo):
    for voce in sorted(Path("/usr/share/applications").glob("*.desktop")):
        testo = voce.read_text(errors="replace").split("\n[Desktop Action", 1)[0]
        if re.search(r"(?mi)^(NoDisplay|Hidden)=true", testo):
            continue
        icona = re.search(r"(?m)^Icon=(\S+)", testo)
        if icona and trova(icona[1], primo=primo) is None:
            yield f"{primo}: {voce.stem} resta senza icona, {icona[1]}"


def stile_whitesur():
    """Con lo stile WhiteSur i nomi dei nostri disegni, i programmi gia' installati e quelli dell'elenco vengono tutti dal suo tema."""
    primo, problemi = "NeferOSWhiteSur-dark", []
    nomi = [nome for gruppo in (programmi.PROGRAMMI, programmi.LUOGHI, programmi.DISPOSITIVI) for suoi in gruppo.values() for nome in suoi.split()]
    for nome in (*nomi, *UFFICIALI, "org.mozilla.firefox", "com.discordapp.Discord", "com.obsproject.Studio", "com.valvesoftware.Steam", "start-here", "start-here-symbolic"):
        for misura in (33, 48, 200):
            if "/NeferOSWhiteSur" not in str(trova(nome, misura, primo)):
                problemi.append(f"con WhiteSur {nome} a {misura} punti: {trova(nome, misura, primo)}")
    suo = ICONE / whitesur.NUOVO
    problemi += [f"{nome}: nel tema WhiteSur c'e' un disegno con il marchio di un altro" for nome in whitesur.MAI
                 if (file := suo / f"apps/scalable/{nome}.svg").exists() and not file.is_symlink() and nome not in nomi]  # fmt: skip
    # Tutte le altre mele le cerca strumenti/cerca-mela.py, quando si cambia ICONE_COMMIT
    problemi += [f"{file}: c'e' la mela" for file in suo.glob("*/scalable/*.svg") if not file.is_symlink() and "M14.225 15.594" in file.read_text()]
    return problemi


def main():
    problemi = stile_whitesur()
    for gruppo, dove in ((programmi.PROGRAMMI, "/neferos/programmi/48/"), (programmi.LUOGHI, "/neferos/luoghi/48/"), (programmi.DISPOSITIVI, "/neferos/dispositivi/48/")):
        for foto, nomi in gruppo.items():
            primo = nomi.split()[0]
            for nome in nomi.split():
                file = trova(nome)
                if file is None or dove not in str(file) or file.resolve().stem != primo:
                    problemi.append(f"{nome} non mostra «{foto}»: {file}")
            # Il dock e le finestre chiedono anche misure di mezzo
            for misura in (33, 40, 72, 200):
                if "/neferos/" not in str(trova(primo, misura)):
                    problemi.append(f"{primo} a {misura} punti: {trova(primo, misura)}")
            # Con lo schermo ingrandito il tema ha altre cartelle, e anche li' i nostri devono venire prima
            for misura in (22, 32, 48) if gruppo is programmi.PROGRAMMI else (32, 48):
                problemi += [f"{nome} a {misura} punti, con lo schermo ingrandito: {trova_doppia(nome, misura)}" for nome in nomi.split()
                             if programmi.KDE and "/neferos@2x/" not in str(trova_doppia(nome, misura))]
            # Con due disegni della misura giusta KDE prende il nostro, che sta prima. GTK no: del tema non ne deve restare un altro
            problemi += [f"{nome} ha ancora anche il disegno del tema: {altro}" for nome in nomi.split() for altro in ICONE.glob(f"WhiteSur/*/scalable/{nome}.svg")]
    for nome in programmi.NEFEROS.values():
        for misura in (16, 48, 256):
            if "hicolor" not in str(trova(nome, misura)):
                problemi.append(f"{nome} a {misura} punti: {trova(nome, misura)}")
    for nome in UFFICIALI:
        file = trova(nome)
        if file is None or "hicolor" not in str(file):
            problemi.append(f"{nome} non mostra la sua icona ufficiale: {file}")
    # Le app di GNOME cercano anche "steam-symbolic", tema per tema: se il nostro ce l'ha, vince lui
    nel_tema = {f.stem.removesuffix("-symbolic") for dove in ("apps/scalable", "apps/symbolic", "neferos/*/48") for f in ICONE.glob(f"WhiteSur*/{dove}/*")}
    problemi += [f"{nome}: il tema ha ancora un disegno suo" for nome in (*UFFICIALI, *NON_NOSTRE) if nome in nel_tema]
    problemi += [problema for primo in TEMI for problema in senza_icona(primo)]
    if problemi:
        sys.exit("\n".join(problemi))
    print(f"{sum(len(n.split()) for g in (programmi.PROGRAMMI, programmi.LUOGHI, programmi.DISPOSITIVI) for n in g.values())} nomi a posto")


if __name__ == "__main__":
    main()
