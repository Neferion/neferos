#!/usr/bin/env python3
"""Crea i temi "NeferOS Notte" (blu notte e oro) e "NeferOS Giorno" (sabbia e oro), e quelli "WhiteSur scuro" e "WhiteSur chiaro".

Uso: tema.py CARTELLA_SHARE        (nella build: /usr/share)

Forme di finestre, menu e pannelli vengono dal tema WhiteSur di Vince Liuice: qui cambiano
i colori, e il risultato resta GPL-3.0 come l'originale. Gli schemi di colore e i pulsanti
delle finestre sono nostri. Nei due WhiteSur i colori restano i suoi: delle nostre correzioni prendono
solo quelle che servono per leggere bene e per tenere gli angoli tondi.
SPDX-FileCopyrightText: 2026 Neferion & Claude AI
SPDX-License-Identifier: GPL-3.0-or-later
"""
import gzip
import hashlib
import json
import os
import re
import shutil
import sys
import xml.etree.ElementTree as ET

from colori import (ALTO, LARGO, MISURE_WINDOWS, PIENEZZA, SEGNI, STILI, VISITATO, esadecimale, leggibile, libadwaita, mescola, numeri, pulsante, ricolora)

SHARE = sys.argv[1].rstrip("/")

# ---------------------------------------------------------------------------
# Schema di colori di KDE
# ---------------------------------------------------------------------------
def schema(t, firma):
    """Ogni testo ha contrasto 4,5 sul proprio sfondo; quello in secondo piano almeno 3,5."""
    righe = [
        "[ColorEffects:Disabled]", "Color=56,56,56", "ColorAmount=0", "ColorEffect=0", "ContrastAmount=0.65",
        "ContrastEffect=1", "IntensityAmount=0.1", "IntensityEffect=2", "",
        "[ColorEffects:Inactive]", "ChangeSelectionColor=true", "Color=112,111,110", "ColorAmount=0.025",
        "ColorEffect=2", "ContrastAmount=0.1", "ContrastEffect=2", "Enable=false", "IntensityAmount=0",
        "IntensityEffect=0", "",
    ]
    fondo, testo = t["selezione"]
    insiemi = dict(t["insiemi"], Selection=(fondo, fondo, testo))
    for nome, (fondo, alterno, testo) in insiemi.items():
        fondi = (fondo, alterno)
        spento = mescola(testo, fondo, 0.38)
        ruoli = {
            "Normal": testo,
            "Inactive": testo if nome == "Selection" else leggibile(spento, fondi, 3.5),
            "Active": leggibile(t["accento"][2] if t["accento"] else t["contorno"], fondi, 4.5),
            "Link": leggibile(t["collegamento"], fondi, 4.5),
            "Visited": leggibile(VISITATO, fondi, 4.5),
            "Negative": leggibile((224, 82, 92), fondi, 4.5),
            "Neutral": leggibile((236, 150, 50), fondi, 4.5),
            "Positive": leggibile((60, 180, 110), fondi, 4.5),
        }
        righe += [f"[Colors:{nome}]", f"BackgroundAlternate={numeri(alterno)}", f"BackgroundNormal={numeri(fondo)}",
                  f"DecorationFocus={numeri(t['contorno'])}", f"DecorationHover={numeri(t['contorno'])}"]
        righe += [f"Foreground{ruolo}={numeri(c)}" for ruolo, c in sorted(ruoli.items())]
        righe.append("")
    attiva, testo_attiva, ferma, testo_ferma = t["finestra"]
    righe += [
        # La firma cambia quando cambia una parte qualsiasi del tema: KDE se ne accorge
        # e butta via le immagini del tema che tiene da parte.
        "[General]", f"ColorScheme={t['nome']}", f"Name={t['inglese']}", f"Name[it]={t['titolo']}", f"X-NeferOS-Firma={firma}", "",
        "[KDE]", "contrast=4", "",
        "[WM]", f"activeBackground={numeri(attiva)}", f"activeBlend={numeri(attiva)}",
        f"activeForeground={numeri(testo_attiva)}", f"inactiveBackground={numeri(ferma)}",
        f"inactiveBlend={numeri(ferma)}", f"inactiveForeground={numeri(testo_ferma)}", "",
    ]
    return "\n".join(righe)


# ---------------------------------------------------------------------------
# File del tema
# ---------------------------------------------------------------------------
def leggi(percorso):
    if percorso.endswith(".svgz"):
        with open(percorso, "rb") as f:
            dati = f.read()
        if dati[:2] == b"\x1f\x8b":
            dati = gzip.decompress(dati)
        return dati.decode("utf-8", "surrogateescape")
    with open(percorso, encoding="utf-8", errors="surrogateescape") as f:
        return f.read()


def scrivi(percorso, testo):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    dati = testo.encode("utf-8", "surrogateescape")
    if percorso.endswith(".svgz"):
        # Senza data dentro: due build uguali devono dare file uguali
        dati = gzip.compress(dati, 9, mtime=0)
    with open(percorso, "wb") as f:
        f.write(dati)


def sostituisci(schema_ricerca, nuovo, testo, dove):
    """Come re.sub, ma si ferma se il file originale e' cambiato e non trova niente."""
    testo, quante = re.subn(schema_ricerca, nuovo, testo)
    if not quante:
        raise SystemExit(f"{dove}: non trovo {schema_ricerca}")
    return testo


def metadati(testo, nome, t, versione, windows=False):
    d = json.loads(testo)
    for chiave in [k for k in d["KPlugin"] if k.startswith("Name[")]:
        del d["KPlugin"][chiave]
    inglese, italiano = (("Blue and gold theme by Neferion & Claude AI, based on WhiteSur by Vince Liuice",
                          "Tema blu e oro di Neferion & Claude AI, basato su WhiteSur di Vince Liuice") if t["accento"] else
                         ("WhiteSur by Vince Liuice, adapted to NeferOS by Neferion & Claude AI",
                          "WhiteSur di Vince Liuice, adattato a NeferOS da Neferion & Claude AI"))
    d["KPlugin"].update({"Id": nome, "Name": t["inglese"] + (", buttons like on Windows" if windows else ""), "Name[it]": t["titolo"] + (", pulsanti come su Windows" if windows else ""), "Version": versione, "License": "GPL-3.0-or-later",
                         "Description": inglese, "Description[it]": italiano})
    return json.dumps(d, indent=4, ensure_ascii=False, sort_keys=True) + "\n"


def apri(svg):
    """Legge un disegno tenendo i nomi degli spazi XML, cosi' riscrivendolo non cambiano."""
    # Lo spazio senza nome va per ultimo: e' lo stesso di "svg:", e vince l'ultimo registrato
    for prefisso, indirizzo in sorted(re.findall(r'xmlns:?(\w*)="([^"]+)"', svg), reverse=True):
        ET.register_namespace(prefisso, indirizzo)
    return ET.fromstring(svg)


def controlli(svg, t):
    """Voci di menu e controlli scelti hanno il colore della selezione, come negli elenchi.

    WhiteSur ci scrive sopra in bianco: sull'oro, che ha preso il posto del suo blu, non si leggerebbe.
    """
    radice = apri(svg)
    oro = {esadecimale(c) for c in t["accento"]}
    scelta = esadecimale(t["selezione"][0])
    scelti = re.compile(r"(menuitem-normal|menubaritem-(pressed|toggled)|combo-toggled|buttons-toggled)")
    quante = 0

    def scendi(nodo, gruppo):
        nonlocal quante
        nome = nodo.get("id", "")
        if scelti.match(nome):
            gruppo = "scelto"
        elif nome.startswith("button-default") and "indicator" not in nome:
            gruppo = "predefinito"
        stile = nodo.get("style", "")
        colore = (re.search(r"(?:^|;)fill:([^;]+)", stile) or [None, nodo.get("fill")])[1]
        nuovo = None
        if gruppo == "scelto" and colore in oro:
            nuovo = scelta
        elif gruppo == "predefinito" and colore and colore.startswith("url(") and t["predefinito"]:
            # Le parti opache sono il pulsante, quelle velate il suo contorno
            nuovo = t["predefinito"]["opacity:0.7" in stile]
        if nuovo:
            quante += 1
            if "fill:" in stile:
                nodo.set("style", re.sub(r"(^|;)fill:[^;]+", rf"\g<1>fill:{nuovo}", stile))
            else:
                nodo.set("fill", nuovo)
        for figlio in nodo:
            scendi(figlio, gruppo)

    scendi(radice, None)
    if quante < 9:
        raise SystemExit(f"Kvantum: trovate solo {quante} parti da ricolorare")
    return ET.tostring(radice, encoding="unicode")


def pulsanti_scelti(svg, t):
    """WhiteSur chiaro: il pulsante scelto fra piu' pulsanti uniti e' blu pieno, e le icone, che sono scure, quasi non si vedono."""
    radice, quante = apri(svg), 0
    nuovi = {"#0860f2": t["selezione"][0], "#0e4bb4": mescola(t["selezione"][0], (0, 0, 0), 0.2)}
    for gruppo in radice.iter():
        if not gruppo.get("id", "").startswith("buttons-toggled"):
            continue
        for nodo in gruppo.iter():
            for vecchio, nuovo in nuovi.items():
                for dove in ("style", "fill", "stroke"):
                    if vecchio in nodo.get(dove, ""):
                        nodo.set(dove, nodo.get(dove).replace(vecchio, esadecimale(nuovo)))
                        quante += 1
    if quante < 9:
        raise SystemExit(f"Kvantum: dei pulsanti scelti ho trovato solo {quante} parti")
    return ET.tostring(radice, encoding="unicode")


GRIGI = ("#1a1a1a", "#242424", "#333333", "#cccccc")
# Quanto sono pieni i riquadri di Plasma. Si leggono bene anche dove manca la sfocatura.
RIQUADRI = {
    "dialogs/background.svgz": 0.92,
    "widgets/tooltip.svgz": 0.95,
    "widgets/background.svgz": 0.92,
    "solid/dialogs/background.svgz": 1,
    "solid/widgets/tooltip.svgz": 1,
    "solid/widgets/panel-background.svgz": 1,
}


def riquadro(svg, t, pienezza, dove, barra=None):
    """Sfondo di menu, notifiche, suggerimenti, barra e dock.

    Le parti "mask" dicono a Plasma dove sfocare e le "hint" le misure: non si toccano.
    """
    radice, quante = apri(svg), 0

    def scendi(nodo, maschera):
        nonlocal quante
        maschera = maschera or "mask" in nodo.get("id", "") or "hint" in nodo.get("id", "")
        stile = dict(v.split(":", 1) for v in nodo.get("style", "").split(";") if ":" in v)
        colore, opaco = stile.get("fill"), float(stile.get("opacity", 1))
        if barra and not maschera and colore == "#000000" and 0.4 < opaco < 0.5:
            stile["fill"], stile["opacity"], quante = barra[0], str(barra[1]), quante + 1
        elif not maschera and colore in GRIGI:
            stile["fill"], quante = t["riquadri"]["fondo"], quante + 1
            if opaco < 0.95:
                stile["opacity"] = str(pienezza)
        elif not maschera and colore == "#000000" and opaco > 0 and t["riquadri"]["contorno"]:
            stile["fill"], stile["opacity"] = t["riquadri"]["contorno"][0], str(t["riquadri"]["contorno"][1])
        elif not maschera and colore == "#ffffff" and 0 < opaco < 0.2 and t["riquadri"]["lume"]:
            stile["opacity"] = str(t["riquadri"]["lume"])
        if stile:
            nodo.set("style", ";".join(f"{k}:{v}" for k, v in stile.items()))
        for figlio in nodo:
            scendi(figlio, maschera)

    scendi(radice, False)
    if quante < 5:
        raise SystemExit(f"{dove}: trovate solo {quante} parti dello sfondo")
    return ET.tostring(radice, encoding="unicode")


def striscia(svg, t):
    """Sotto ogni finestra c'e' una striscia che regge gli angoli tondi: prende il colore del terminale."""
    colore = esadecimale(t["insiemi"]["View"][0])
    grigi = "|".join(ricolora(c, t) for c in t["striscia"])
    svg, quante = re.subn(rf'fill="(?:{grigi})"(\s+)opacity="0?\.75"', rf'fill="{colore}"\g<1>opacity="{PIENEZZA}"', svg)
    if quante < 4:
        raise SystemExit(f"decoration.svg: trovate solo {quante} parti della striscia in basso")
    return svg


def crea(t):
    pezzi = {}
    esa = {k: esadecimale(v) for k, v in (("fondo", t["selezione"][0]), ("testo", t["selezione"][1]),
                                         ("collegamento", t["collegamento"]))}

    # Kvantum disegna l'interno delle finestre: pulsanti, menu, elenchi
    origine = f"{SHARE}/Kvantum/WhiteSur/WhiteSur{t['kvantum']}"
    stile = "NeferOS" if t["accento"] else "NeferOSWhiteSur"
    destinazione = f"Kvantum/{stile}/{stile}{t['kvantum']}"
    disegni = ricolora(leggi(f"{origine}.svg"), t)
    pezzi[f"{destinazione}.svg"] = controlli(disegni, t) if t["accento"] else disegni if t["scuro"] else pulsanti_scelti(disegni, t)
    k = ricolora(leggi(f"{origine}.kvconfig"), t)
    for chiave, valore in (("highlight.color", esa["fondo"]), ("highlight.text.color", esa["testo"])):
        k = sostituisci(rf"(?m)^((?:inactive\.)?{re.escape(chiave)})=.*", rf"\1={valore}", k, origine)
    k = sostituisci(r"(?m)^link\.color=.*", f"link.color={esa['collegamento']}", k, origine)
    visitato = leggibile(VISITATO, t["insiemi"]["Window"][:2], 4.5)
    k = sostituisci(r"(?m)^link\.visited\.color=.*", f"link.visited.color={esadecimale(visitato)}", k, origine)
    for chiave, quanto in (("reduce_window_opacity", round(100 - PIENEZZA * 100)), ("reduce_menu_opacity", 15)):
        k = sostituisci(rf"(?m)^{chiave}=.*", f"{chiave}={quanto}", k, origine)
    # Testo dei controlli scelti: sulla selezione quello della selezione, sull'oro pieno scuro. Sul blu di WhiteSur il suo, bianco
    testi = ([] if t["scuro"] else [("PanelButtonCommand", "toggle", esa["testo"])]) if not t["accento"] else [("PanelButtonCommand", "toggle", "#2a1a06")] if t["scuro"] else [
        ("PanelButtonCommand", "toggle", esa["testo"]), ("MenuItem", "focus", esa["testo"]), ("MenuBarItem", "focus", esa["testo"])]
    for parte, stato, colore in testi:
        k = sostituisci(rf"(?s)(\[{parte}\]\n(?:(?!\n\[).)*?\ntext\.{stato}\.color)=[^\n]*", rf"\g<1>={colore}", k, parte)
    k = sostituisci(r"(?m)^author=.*", "author=Neferion & Claude AI, da WhiteSur di Vince Liuice", k, origine)
    k = sostituisci(r"(?m)^comment=.*", f"comment={t['titolo']}", k, origine)
    pezzi[f"{destinazione}.kvconfig"] = k

    # Plasma: barra, dock, menu e notifiche
    origine = f"{SHARE}/plasma/desktoptheme/{t['origine']}"
    destinazione = f"plasma/desktoptheme/{t['nome']}"
    for cartella, _, file in os.walk(origine):
        for nome in file:
            percorso = os.path.join(cartella, nome)
            dentro = os.path.relpath(percorso, origine)
            if nome in ("metadata.json", "metadata.desktop", "colors", "AUTHORS", "LICENSE"):
                continue
            testo = leggi(percorso)
            if dentro == "plasmarc":
                # Sfondo per i monitor collegati dopo e per le attivita' nuove
                testo = sostituisci(r"(?m)^defaultWallpaperTheme=.*", "defaultWallpaperTheme=NeferOS-Dune", testo, dentro)
                testo = sostituisci(r"(?m)^defaultFileSuffix=.*", "defaultFileSuffix=.jxl", testo, dentro)
            if dentro in RIQUADRI:
                testo = riquadro(testo, t, RIQUADRI[dentro], dentro)
            elif dentro == "widgets/panel-background.svgz" and t["barra"]:
                testo = riquadro(testo, t, 1, dentro, t["barra"])
            elif nome.endswith((".svg", ".svgz")):
                testo = ricolora(testo, t)
            pezzi[f"{destinazione}/{dentro}"] = testo

    # Bordo delle finestre
    origine_bordo = f"{SHARE}/aurorae/themes/{t['origine']}"
    bordo = f"aurorae/themes/{t['bordo']}"
    pezzi[f"{bordo}/decoration.svg"] = striscia(ricolora(leggi(f"{origine_bordo}/decoration.svg"), t), t)
    rc = leggi(f"{origine_bordo}/{t['origine']}rc")
    _, testo_attiva, _, testo_ferma = t["finestra"]
    rc = sostituisci(r"(?m)^ActiveTextColor=.*", f"ActiveTextColor={numeri(testo_attiva)}", rc, "bordo")
    rc = sostituisci(r"(?m)^InactiveTextColor=.*", f"InactiveTextColor={numeri(testo_ferma)}", rc, "bordo")
    rc = sostituisci(r"(?m)^ButtonSpacing=.*", "ButtonSpacing=9", rc, "bordo")
    # Passando su un pulsante si accendono tutti e tre, come su macOS
    rc = sostituisci(r"(?m)^\[General\]$", "[General]\nButtonGroupHover=true", rc, "bordo")
    # La linea scura laterale esce di un pixel, altrimenti senza cornice il contenuto la copre
    for lato in ("PaddingLeft", "PaddingRight"):
        rc = sostituisci(rf"(?m)^{lato}=(\d+)$", lambda m, lato=lato: f"{lato}={int(m.group(1)) + 1}", rc, "bordo")
    pezzi[f"{bordo}/{t['bordo']}rc"] = rc
    for tipo in SEGNI:
        pezzi[f"{bordo}/{tipo}.svg"] = pulsante(tipo, t)
    bordi = [(bordo, t["bordo"])]
    if t["accento"]:
        # Lo stesso bordo con i pulsanti come su Windows, per chi sceglie quella barra: alti come la barra del titolo, e fino all'angolo
        bordi.append((f"{bordo}-windows", f"{t['bordo']}-windows"))
        pezzi[f"{bordo}-windows/decoration.svg"] = pezzi[f"{bordo}/decoration.svg"]
        rc = sostituisci(r"(?m)^ButtonGroupHover=.*\n", "", rc, "bordo")
        for chiave, valore in {"TitleHeight": ALTO, "ButtonHeight": ALTO, "ButtonWidth": LARGO, "ButtonSpacing": 0, "ButtonMarginTop": 0,
                               **{f"TitleEdge{lato}{quando}": 0 for lato in ("Top", "Bottom", "Right") for quando in ("", "Maximized")}}.items():
            rc = sostituisci(rf"(?m)^{chiave}=.*", f"{chiave}={valore}", rc, "bordo")
        pezzi[f"{bordo}-windows/{t['bordo']}-windowsrc"] = rc
        for tipo in SEGNI:
            pezzi[f"{bordo}-windows/{tipo}.svg"] = pulsante(tipo, t, windows=True)

    impronta = hashlib.sha256()
    for nome in sorted(pezzi):
        impronta.update(nome.encode() + b"\0" + pezzi[nome].encode("utf-8", "surrogateescape"))
    impronta.update(schema(t, "").encode())
    firma = impronta.hexdigest()[:8]
    versione = f"1.{firma}"

    colori = schema(t, firma)
    pezzi[f"color-schemes/{t['nome']}.colors"] = colori
    pezzi[f"{destinazione}/colors"] = colori
    pezzi[f"{destinazione}/metadata.json"] = metadati(leggi(f"{origine}/metadata.json"), t["nome"], t, versione)
    for cartella, nome in bordi:
        pezzi[f"{cartella}/metadata.json"] = metadati(leggi(f"{origine_bordo}/metadata.json"), nome, t, versione, windows=cartella != bordo)

    for cartella in (destinazione, *(cartella for cartella, _nome in bordi)):
        shutil.rmtree(f"{SHARE}/{cartella}", ignore_errors=True)
    for nome, testo in pezzi.items():
        scrivi(f"{SHARE}/{nome}", testo)
    print(f"{t['titolo']}: {len(pezzi)} file, firma {firma}")


for stile, coppia in STILI.items():
    for tema in coppia:
        crea(tema)
    scrivi(f"{SHARE}/neferos/gtk/{stile}-colori.css",
           "/* App GTK 4 e libadwaita con i colori del tema. File creato da build_files/aspetto/tema.py */\n" + "".join(map(libadwaita, coppia)))
scrivi(f"{SHARE}/neferos/gtk/neferos-windows-colori.css",
       "/* Gli stessi colori, con i pulsanti delle finestre come su Windows. File creato da build_files/aspetto/tema.py */\n"
       + "".join(libadwaita(tema, windows=True) for tema in STILI["neferos"]) + MISURE_WINDOWS)
