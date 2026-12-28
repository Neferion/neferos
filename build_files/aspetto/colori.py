"""Colori e pulsanti di NeferOS, uguali per KDE e per GNOME. Li usano tema.py (KDE) e gnome/build_files/tema.py.

SPDX-FileCopyrightText: 2026 Neferion & Claude AI
SPDX-License-Identifier: GPL-3.0-or-later
"""
import base64
import colorsys
import re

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
    "inglese": "NeferOS Night",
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
    "inglese": "NeferOS Day",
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
# App GTK 4
# ---------------------------------------------------------------------------
def colori_gtk(t):
    """I colori che libadwaita (GTK 4) e adw-gtk3 (GTK 3) chiamano per nome."""
    parti = t["insiemi"]
    finestra, alterno, testo = parti["Window"]
    elenco, elenco_alterno, testo_elenco = parti["View"]
    lato = elenco if t["scuro"] else elenco_alterno
    ferma, testo_barra = parti["Header][Inactive"][0], parti["Header"][2]
    return {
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


def pulsanti_gtk(t):
    """Le regole che mettono i diamanti nelle finestre delle app GTK 4."""
    regole = []
    for tipo in ("close", "minimize", "maximize", "restore"):
        nome = f"windowcontrols > button.{'maximize' if tipo == 'restore' else tipo}"
        prima = "window.maximized " if tipo == "restore" else ""
        # Passando su un pulsante si accendono tutti e tre
        sopra = nome.replace("windowcontrols", "windowcontrols:hover")
        for selettore, stato in ((nome, "active"), (f"{nome}:backdrop", "inactive"), (sopra, "hover"),
                                 (f"{sopra}:backdrop", "hover"), (f"{sopra}:active", "pressed")):
            regole.append(f"{prima}{selettore} {{ background-image: {pulsante_gtk(tipo, stato, t['scuro'])}; }}")
    return regole


def ora_del_giorno(t, variabili, regole=()):
    """Un pezzo di foglio di stile che vale solo col tema chiaro o solo con quello scuro."""
    righe = [f"    --{nome}-color: {esadecimale(c)};" for nome, c in variabili.items()]
    modo = "dark" if t["scuro"] else "light"
    return "\n".join([f"@media (prefers-color-scheme: {modo}) {{", ":root {", *righe, "}", *regole, "}", ""])


def libadwaita(t):
    """Colori e pulsanti per le app GTK 4. Cambiano anche ad app aperta, quando si passa al chiaro o allo scuro."""
    return ora_del_giorno(t, colori_gtk(t), pulsanti_gtk(t))
