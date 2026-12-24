#!/usr/bin/env python3
"""Crea i temi "NeferOS Notte" (blu notte e oro) e "NeferOS Giorno" (sabbia e oro).

Uso: tema.py CARTELLA_SHARE        (nella build: /usr/share)

Forme di finestre, menu e pannelli vengono dal tema WhiteSur di Vince Liuice: qui cambiano
i colori, e il risultato resta GPL-3.0 come l'originale. Gli schemi di colore e i pulsanti
delle finestre sono nostri.
SPDX-FileCopyrightText: 2026 Neferion & Claude AI
SPDX-License-Identifier: GPL-3.0-or-later
"""
import base64
import colorsys
import gzip
import hashlib
import json
import os
import re
import shutil
import sys
import xml.etree.ElementTree as ET

SHARE = sys.argv[1].rstrip("/")

# ---------------------------------------------------------------------------
# Tavolozze
# ---------------------------------------------------------------------------
# Quanto sono piene le finestre che lasciano intravedere lo sfondo. Vale anche per il terminale
# (Opacity in NeferOS*.colorscheme) e per la striscia che regge gli angoli tondi in basso.
PIENEZZA = 0.88
VISITATO = (168, 130, 220)  # collegamenti gia' aperti

# "rampa" traduce i grigi di WhiteSur: a sinistra il grigio, a destra il nostro colore.
# "insiemi" e' lo schema di colori di KDE: per ogni parte sfondo, sfondo alternativo e testo.
NOTTE = {
    "scuro": True,
    "nome": "NeferOSNotte",
    "titolo": "NeferOS Notte",
    "bordo": "NeferOS-notte",
    "origine": "WhiteSur-dark",
    "kvantum": "Dark",
    "rampa": [(0, (4, 6, 16)), (26, (12, 16, 36)), (36, (18, 23, 48)), (45, (23, 29, 59)), (54, (28, 35, 69)),
              (66, (35, 43, 81)), (80, (43, 52, 95)), (101, (56, 66, 115)), (128, (84, 95, 145)),
              (160, (134, 146, 188)), (190, (178, 187, 216)), (222, (222, 227, 240)), (255, (255, 255, 255))],
    "accento": ((168, 105, 28), (204, 136, 44), (240, 180, 85)),
    "selezione": ((56, 72, 150), (255, 255, 255)),
    # Il pulsante predefinito delle finestre di dialogo: KDE ci scrive sopra in chiaro, quindi
    # l'oro pieno non va bene. Bronzo con il bordo d'oro.
    "predefinito": ("#8a5418", "#f0b455"),
    "contorno": (240, 180, 85),
    "collegamento": (150, 176, 255),
    "insiemi": {
        "Window": ((28, 35, 69), (35, 43, 81), (238, 241, 250)),
        "View": ((18, 23, 48), (25, 31, 62), (238, 241, 250)),
        "Button": ((48, 57, 102), (41, 50, 92), (238, 241, 250)),
        "Header": ((28, 35, 69), (35, 43, 81), (238, 241, 250)),
        "Header][Inactive": ((23, 29, 59), (28, 35, 69), (208, 214, 234)),
        "Tooltip": ((26, 33, 66), (41, 50, 92), (238, 241, 250)),
        "Complementary": ((18, 23, 48), (28, 35, 69), (238, 241, 250)),
    },
    "barra": None,
    "riquadri": {"fondo": "#121730", "contorno": None, "lume": None},
    "striscia": ("#242424", "#1a1a1a"),
    "finestra": ((28, 35, 69), (238, 241, 250), (23, 29, 59), (150, 160, 196)),
}
GIORNO = {
    "scuro": False,
    "nome": "NeferOSGiorno",
    "titolo": "NeferOS Giorno",
    "bordo": "NeferOS-giorno",
    "origine": "WhiteSur",
    "kvantum": "",
    "rampa": [(0, (20, 18, 30)), (60, (52, 50, 72)), (110, (104, 98, 112)), (160, (160, 151, 150)),
              (200, (208, 198, 186)), (225, (232, 223, 209)), (240, (243, 236, 224)), (248, (249, 244, 235)),
              (255, (255, 253, 248))],
    "accento": ((150, 90, 18), (190, 120, 28), (204, 136, 44)),
    "selezione": ((236, 200, 140), (44, 34, 20)),
    "predefinito": None,
    "contorno": (190, 120, 28),
    "collegamento": (52, 82, 190),
    # Il bianco e' appena caldo ma non pieno: da un bianco piu' giallo KDE ricava bordi e campi
    # disattivati di un giallo acceso.
    "insiemi": {
        "Window": ((251, 249, 245), (243, 236, 224), (39, 37, 55)),
        "View": ((251, 249, 245), (246, 240, 230), (39, 37, 55)),
        "Button": ((251, 249, 245), (243, 236, 224), (39, 37, 55)),
        "Header": ((251, 249, 245), (243, 236, 224), (39, 37, 55)),
        "Header][Inactive": ((247, 241, 231), (243, 236, 224), (74, 70, 86)),
        "Tooltip": ((251, 247, 240), (246, 240, 230), (39, 37, 55)),
        "Complementary": ((47, 45, 66), (58, 56, 77), (243, 236, 224)),
    },
    # Nell'originale barra e dock restano neri anche nel tema chiaro: qui diventano avorio.
    "barra": ("#fff8ea", 0.72),
    # Lo stesso vale per i riquadri: menu, notifiche, suggerimenti
    "riquadri": {"fondo": "#fffaf2", "contorno": ("#5a4326", 0.2), "lume": 0.6},
    "striscia": ("#f5f5f5",),
    "finestra": ((251, 249, 245), (39, 37, 55), (247, 241, 231), (115, 109, 120)),
}


# ---------------------------------------------------------------------------
# Colori
# ---------------------------------------------------------------------------
def mescola(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def luce(c):
    canali = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in (x / 255 for x in c)]
    return 0.2126 * canali[0] + 0.7152 * canali[1] + 0.0722 * canali[2]


def contrasto(a, b):
    a, b = sorted((luce(a), luce(b)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def leggibile(colore, fondi, minimo):
    """Schiarisce o scurisce un colore quanto basta per leggerlo su tutti gli sfondi dati."""
    verso = (255, 255, 255) if luce(fondi[0]) < 0.2 else (0, 0, 0)
    for passo in range(101):
        c = tuple(round(x) for x in mescola(colore, verso, passo / 100))
        if min(contrasto(c, f) for f in fondi) >= minimo:
            return c
    raise SystemExit(f"nessun colore leggibile a partire da {colore}")


def traduci(c, t, anche_estremi=False):
    """Grigi sulla rampa, blu d'accento in oro. Gli altri colori restano come sono."""
    if not anche_estremi and c in ((0, 0, 0), (255, 255, 255)):
        return c
    if max(c) - min(c) <= 14:
        g = sum(c) / 3
        for (a, ca), (b, cb) in zip(t["rampa"], t["rampa"][1:]):
            if g <= b:
                return mescola(ca, cb, (g - a) / (b - a))
    tinta, chiarezza, forza = colorsys.rgb_to_hls(*(x / 255 for x in c))
    if 195 <= tinta * 360 <= 250 and forza > 0.35:
        scuro, pieno, vivo = t["accento"]
        return scuro if chiarezza < 0.42 else pieno if chiarezza < 0.64 else vivo
    return c


def numeri(c):
    return ",".join(str(round(max(0, min(255, x)))) for x in c)


def esadecimale(c):
    return "#%02x%02x%02x" % tuple(round(max(0, min(255, x))) for x in c)


def ricolora(testo, t):
    def uno(m):
        s = m.group(0)[1:]
        return esadecimale(traduci(tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)), t))
    return re.sub(r"#[0-9a-fA-F]{6}\b", uno, testo)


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
            "Active": leggibile(t["accento"][2], fondi, 4.5),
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
        "[General]", f"ColorScheme={t['nome']}", f"Name={t['titolo']}", f"X-NeferOS-Firma={firma}", "",
        "[KDE]", "contrast=4", "",
        "[WM]", f"activeBackground={numeri(attiva)}", f"activeBlend={numeri(attiva)}",
        f"activeForeground={numeri(testo_attiva)}", f"inactiveBackground={numeri(ferma)}",
        f"inactiveBlend={numeri(ferma)}", f"inactiveForeground={numeri(testo_ferma)}", "",
    ]
    return "\n".join(righe)


# ---------------------------------------------------------------------------
# Pulsanti delle finestre: il diamante del logo. Pieno chiude, mezzo riduce, vuoto ingrandisce.
# ---------------------------------------------------------------------------
def rombo(r, tondo=0.20, verso=1):
    punte = [(8, 8 - r), (8 + r, 8), (8, 8 + r), (8 - r, 8)][::verso]
    d = ""
    for i, (x, y) in enumerate(punte):
        (px, py), (sx, sy) = punte[i - 1], punte[(i + 1) % 4]
        d += (f"{'M' if i == 0 else 'L'}{x + (px - x) * tondo:.2f} {y + (py - y) * tondo:.2f}"
              f"Q{x:.2f} {y:.2f} {x + (sx - x) * tondo:.2f} {y + (sy - y) * tondo:.2f}")
    return d + "Z"


# KDE copia questi disegni per le app GTK, ma copia nere le linee sfumate e aggiunge un contorno
# nero alle forme che non ne hanno uno. Percio' l'anello non e' una linea ma una forma piena con
# il buco (due rombi percorsi in versi opposti), e ogni forma ha un contorno invisibile.
def tinta(colore, bordo=None):
    return f'fill="{colore}" stroke="{bordo or colore}" stroke-width=".01"'


SFUMATO = tinta("url(#oro)", "#f0b455")
PIENO = rombo(7.95)
ANELLO = PIENO + rombo(6.05, 0.19, -1)
META = "M1.84 8L14.16 8Q14.72 8 13.6 9.4L9.4 13.6Q8 15 6.6 13.6L2.4 9.4Q1.28 8 1.84 8Z"
SEGNI = {
    "close": "M5.9 5.9L10.1 10.1M10.1 5.9L5.9 10.1",
    "minimize": "M5.2 8L10.8 8",
    "maximize": "M8 5.2L8 10.8M5.2 8L10.8 8",
    "restore": "M5.4 10.6L10.6 5.4",
}


def fase(tipo, linea, pieno):
    forme = {
        "close": f'<path d="{rombo(6.4)}" {pieno}/>' if linea != pieno else "",
        "minimize": f'<path d="{META}" {pieno}/>',
        "maximize": "",
        "restore": f'<path d="{rombo(3.1)}" {pieno}/>',
    }
    contorno = PIENO if tipo == "close" and linea == pieno else ANELLO
    return forme[tipo] + f'<path d="{contorno}" {linea}/>'


def acceso(tipo, pieno, segno):
    return (f'<path d="{PIENO}" {pieno}/>'
            f'<path d="{SEGNI[tipo]}" fill="none" stroke="{segno}" stroke-width="1.5" stroke-linecap="round"/>')


SFUMATURA = ('<defs><linearGradient id="oro" gradientUnits="userSpaceOnUse" x1="3" y1="1" x2="12" y2="15">'
             '<stop stop-color="#ffe7b0"/><stop offset=".5" stop-color="#f0b455"/>'
             '<stop offset="1" stop-color="#c27a22"/></linearGradient></defs>')


def stati(tipo, scuro):
    spento = tinta("#46538a" if scuro else "#b9ab95")
    fermo = fase(tipo, spento, spento)
    sopra = acceso(tipo, SFUMATO, "#2a1a06")
    return {
        "active": fase(tipo, SFUMATO if scuro else tinta("#c27a22"), SFUMATO),
        "inactive": fermo,
        "hover": sopra,
        "hover-inactive": sopra,
        "pressed": acceso(tipo, tinta("#b8741e"), "#1a0f02"),
        "deactivated": f'<g opacity=".35">{fermo}</g>',
        "deactivated-inactive": f'<g opacity=".35">{fermo}</g>',
    }


def pulsante(tipo, scuro):
    """Tutti gli stati di un pulsante in un file solo, come li vuole il bordo delle finestre di KDE."""
    disegni = stati(tipo, scuro)
    largo = 20 * len(disegni)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{largo}" height="16" viewBox="0 0 {largo} 16">{SFUMATURA}'
    for i, (stato, disegno) in enumerate(disegni.items()):
        # Il quadrato quasi invisibile tiene fissa la misura: senza, il rombo verrebbe stirato
        svg += (f'<g id="{stato}-center" transform="translate({20 * i} 0)">'
                f'<path d="M0 0h16v16H0z" fill="#000" fill-opacity="0.004"/>{disegno}</g>')
    return svg + "</svg>\n"


def pulsante_gtk(tipo, stato, scuro):
    """Un solo stato, dentro il CSS. E' grande 64 punti perche' resti nitido anche sugli schermi 4K."""
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 16 16">'
           f'{SFUMATURA}{stati(tipo, scuro)[stato]}</svg>')
    return f'url("data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}")'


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


def metadati(testo, nome, titolo, versione):
    d = json.loads(testo)
    d["KPlugin"].update({
        "Id": nome, "Name": titolo, "Version": versione, "License": "GPL-3.0-or-later",
        "Description": "Blue and gold theme by Neferion & Claude AI, based on WhiteSur by Vince Liuice",
        "Description[it]": "Tema blu e oro di Neferion & Claude AI, basato su WhiteSur di Vince Liuice",
    })
    for chiave in [k for k in d["KPlugin"] if k.startswith("Name[")]:
        del d["KPlugin"][chiave]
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
    destinazione = f"Kvantum/NeferOS/NeferOS{t['kvantum']}"
    pezzi[f"{destinazione}.svg"] = controlli(ricolora(leggi(f"{origine}.svg"), t), t)
    k = ricolora(leggi(f"{origine}.kvconfig"), t)
    for chiave, valore in (("highlight.color", esa["fondo"]), ("highlight.text.color", esa["testo"])):
        k = sostituisci(rf"(?m)^((?:inactive\.)?{re.escape(chiave)})=.*", rf"\1={valore}", k, origine)
    k = sostituisci(r"(?m)^link\.color=.*", f"link.color={esa['collegamento']}", k, origine)
    visitato = leggibile(VISITATO, t["insiemi"]["Window"][:2], 4.5)
    k = sostituisci(r"(?m)^link\.visited\.color=.*", f"link.visited.color={esadecimale(visitato)}", k, origine)
    for chiave, quanto in (("reduce_window_opacity", round(100 - PIENEZZA * 100)), ("reduce_menu_opacity", 15)):
        k = sostituisci(rf"(?m)^{chiave}=.*", f"{chiave}={quanto}", k, origine)
    # Testo dei controlli scelti: sulla selezione quello della selezione, sull'oro pieno scuro
    testi = [("PanelButtonCommand", "toggle", "#2a1a06")] if t["scuro"] else [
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
        pezzi[f"{bordo}/{tipo}.svg"] = pulsante(tipo, t["scuro"])

    impronta = hashlib.sha256()
    for nome in sorted(pezzi):
        impronta.update(nome.encode() + b"\0" + pezzi[nome].encode("utf-8", "surrogateescape"))
    impronta.update(schema(t, "").encode())
    firma = impronta.hexdigest()[:8]
    versione = f"1.{firma}"

    colori = schema(t, firma)
    pezzi[f"color-schemes/{t['nome']}.colors"] = colori
    pezzi[f"{destinazione}/colors"] = colori
    pezzi[f"{destinazione}/metadata.json"] = metadati(leggi(f"{origine}/metadata.json"), t["nome"], t["titolo"], versione)
    pezzi[f"{bordo}/metadata.json"] = metadati(leggi(f"{origine_bordo}/metadata.json"), t["bordo"], t["titolo"], versione)

    for cartella in (destinazione, bordo):
        shutil.rmtree(f"{SHARE}/{cartella}", ignore_errors=True)
    for nome, testo in pezzi.items():
        scrivi(f"{SHARE}/{nome}", testo)
    print(f"{t['titolo']}: {len(pezzi)} file, firma {firma}")


def libadwaita(t):
    """Colori e pulsanti per le app GTK 4. Cambiano anche ad app aperta, quando KDE passa al chiaro o allo scuro."""
    parti = t["insiemi"]
    finestra, alterno, testo = parti["Window"]
    elenco, elenco_alterno, testo_elenco = parti["View"]
    lato = elenco if t["scuro"] else elenco_alterno
    ferma, testo_barra = parti["Header][Inactive"][0], parti["Header"][2]
    voci = {
        "window-bg": finestra, "window-fg": testo, "view-bg": elenco, "view-fg": testo_elenco,
        "headerbar-bg": parti["Header"][0], "headerbar-fg": testo_barra, "headerbar-backdrop": ferma,
        "sidebar-bg": lato, "sidebar-fg": testo_elenco, "sidebar-backdrop": lato,
        "secondary-sidebar-bg": lato, "secondary-sidebar-fg": testo_elenco, "secondary-sidebar-backdrop": lato,
        "dialog-bg": finestra, "dialog-fg": testo, "popover-bg": alterno, "popover-fg": testo,
        "card-bg": alterno, "card-fg": testo, "thumbnail-bg": finestra, "thumbnail-fg": testo,
        # Oro pieno con scritte scure; per i testi in oro un tono che si legga sullo sfondo
        "accent-bg": t["contorno"], "accent-fg": leggibile((26, 18, 6), [t["contorno"]], 4.5),
        "accent": leggibile(t["contorno"], (finestra, alterno, elenco), 4.5),
    }
    righe = [f"    --{nome}-color: {esadecimale(c)};" for nome, c in voci.items()]
    regole = []
    for tipo in ("close", "minimize", "maximize", "restore"):
        nome = f"windowcontrols > button.{'maximize' if tipo == 'restore' else tipo}"
        prima = "window.maximized " if tipo == "restore" else ""
        # Passando su un pulsante si accendono tutti e tre
        sopra = nome.replace("windowcontrols", "windowcontrols:hover")
        for selettore, stato in ((nome, "active"), (f"{nome}:backdrop", "inactive"), (sopra, "hover"),
                                 (f"{sopra}:backdrop", "hover"), (f"{sopra}:active", "pressed")):
            regole.append(f"{prima}{selettore} {{ background-image: {pulsante_gtk(tipo, stato, t['scuro'])}; }}")
    modo = "dark" if t["scuro"] else "light"
    return "\n".join([f"@media (prefers-color-scheme: {modo}) {{", ":root {", *righe, "}", *regole, "}", ""])


for tema in (NOTTE, GIORNO):
    crea(tema)
scrivi(f"{SHARE}/neferos/gtk/neferos-colori.css",
       "/* App GTK 4 e libadwaita con i colori di NeferOS. File creato da build_files/aspetto/tema.py */\n"
       + libadwaita(NOTTE) + libadwaita(GIORNO))
