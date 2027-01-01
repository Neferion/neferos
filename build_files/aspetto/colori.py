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
    "gtk3": "NeferOS-Notte",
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
    # GNOME: barra, dock e veli che si stendono sopra lo sfondo
    "scrivania": {"barra": "rgba(7, 9, 22, 0.62)", "dock": "rgba(12, 16, 36, 0.80)", "bordo": "rgba(255, 255, 255, 0.10)",
                  "velo": "rgba(255, 255, 255, 0.10)", "velo_forte": "rgba(255, 255, 255, 0.18)", "menu": "rgba(16, 21, 46, 0.76)"},
}
GIORNO = {
    "scuro": False,
    "nome": "NeferOSGiorno",
    "titolo": "NeferOS Giorno",
    "inglese": "NeferOS Day",
    "bordo": "NeferOS-giorno",
    "origine": "WhiteSur",
    "kvantum": "",
    "gtk3": "NeferOS-Giorno",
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
    "scrivania": {"barra": "rgba(255, 248, 234, 0.92)", "dock": "rgba(255, 248, 234, 0.84)", "bordo": "rgba(90, 67, 38, 0.16)",
                  "velo": "rgba(60, 44, 24, 0.10)", "velo_forte": "rgba(60, 44, 24, 0.18)", "menu": "rgba(255, 250, 242, 0.9)"},
}

# L'altro stile da scegliere: WhiteSur con i colori che gli ha dato Vince Liuice, grigi neutri, blu e pulsanti tondi. "accento": None
# lascia il suo blu dov'e'. Le correzioni alle forme (angoli, bordi, riquadri che si leggono) sono le stesse di NeferOS.
NEUTRI = [(0, (0, 0, 0)), (255, (255, 255, 255))]
WHITESUR_SCURO = {
    "scuro": True,
    "nome": "NeferOSWhiteSurScuro",
    "titolo": "WhiteSur scuro",
    "inglese": "WhiteSur Dark",
    "bordo": "NeferOS-whitesur-scuro",
    "origine": "WhiteSur-dark",
    "kvantum": "Dark",
    "gtk3": "WhiteSur-Scuro",
    "rampa": NEUTRI,
    "accento": None,
    "selezione": ((49, 91, 239), (255, 255, 255)),
    "predefinito": None,
    "contorno": (49, 91, 239),
    "collegamento": (108, 148, 255),
    "insiemi": {
        "Window": ((54, 54, 54), (66, 66, 66), (242, 242, 242)),
        "View": ((36, 36, 36), (45, 45, 45), (242, 242, 242)),
        "Button": ((82, 82, 82), (74, 74, 74), (242, 242, 242)),
        "Header": ((54, 54, 54), (66, 66, 66), (242, 242, 242)),
        "Header][Inactive": ((45, 45, 45), (54, 54, 54), (196, 196, 196)),
        "Tooltip": ((51, 51, 51), (66, 66, 66), (242, 242, 242)),
        "Complementary": ((36, 36, 36), (51, 51, 51), (242, 242, 242)),
    },
    "barra": None,
    "riquadri": {"fondo": "#262626", "contorno": None, "lume": None},
    "striscia": ("#242424", "#1a1a1a"),
    "finestra": ((54, 54, 54), (242, 242, 242), (45, 45, 45), (150, 150, 150)),
    "luci": {"close": "#e9524a", "minimize": "#f1ae1b", "maximize": "#59c837", "spento": "#5d5d5d"},
    "scrivania": {"barra": "rgba(0, 0, 0, 0.45)", "dock": "rgba(36, 36, 36, 0.78)", "bordo": "rgba(255, 255, 255, 0.12)",
                  "velo": "rgba(255, 255, 255, 0.10)", "velo_forte": "rgba(255, 255, 255, 0.18)", "menu": "rgba(30, 30, 30, 0.78)"},
}
WHITESUR_CHIARO = {
    "scuro": False,
    "nome": "NeferOSWhiteSurChiaro",
    "titolo": "WhiteSur chiaro",
    "inglese": "WhiteSur Light",
    "bordo": "NeferOS-whitesur-chiaro",
    "origine": "WhiteSur",
    "kvantum": "",
    "gtk3": "WhiteSur-Chiaro",
    "rampa": NEUTRI,
    "accento": None,
    # Azzurro chiaro con le scritte scure, come il testo selezionato su macOS. Con il blu pieno e le scritte bianche dell'originale, nelle
    # Impostazioni la voce scelta era bianca su grigio chiaro: le finestre QML prendono il testo da qui e lo sfondo dal disegno di Kvantum
    "selezione": ((179, 215, 255), (36, 36, 36)),
    "predefinito": None,
    "contorno": (8, 96, 242),
    "collegamento": (8, 96, 242),
    "insiemi": {
        "Window": ((255, 255, 255), (242, 242, 242), (36, 36, 36)),
        "View": ((255, 255, 255), (245, 245, 245), (36, 36, 36)),
        "Button": ((255, 255, 255), (242, 242, 242), (36, 36, 36)),
        "Header": ((255, 255, 255), (242, 242, 242), (36, 36, 36)),
        "Header][Inactive": ((245, 245, 245), (242, 242, 242), (84, 84, 84)),
        "Tooltip": ((250, 250, 250), (242, 242, 242), (36, 36, 36)),
        "Complementary": ((51, 51, 51), (66, 66, 66), (242, 242, 242)),
    },
    "barra": ("#f8f8f8", 0.72),
    "riquadri": {"fondo": "#fafafa", "contorno": ("#000000", 0.16), "lume": 0.6},
    "striscia": ("#f5f5f5",),
    "finestra": ((255, 255, 255), (36, 36, 36), (245, 245, 245), (118, 118, 118)),
    "luci": {"close": "#fe6254", "minimize": "#fdc92d", "maximize": "#28d33f", "spento": "#cecece"},
    "scrivania": {"barra": "rgba(248, 248, 248, 0.88)", "dock": "rgba(248, 248, 248, 0.82)", "bordo": "rgba(0, 0, 0, 0.12)",
                  "velo": "rgba(0, 0, 0, 0.08)", "velo_forte": "rgba(0, 0, 0, 0.16)", "menu": "rgba(250, 250, 250, 0.9)"},
}
# Ogni stile ha un tema scuro e uno chiaro
STILI = {"neferos": (NOTTE, GIORNO), "whitesur": (WHITESUR_SCURO, WHITESUR_CHIARO)}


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
    if t["accento"] and 195 <= tinta * 360 <= 250 and forza > 0.35:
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
# Pulsanti delle finestre: il diamante del logo. Pieno chiude, mezzo riduce, vuoto ingrandisce. Per WhiteSur tre luci tonde.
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


TONDO = "M1.7 8A6.3 6.3 0 1 1 14.3 8A6.3 6.3 0 1 1 1.7 8Z"
DENTRO = "M2.3 8A5.7 5.7 0 1 1 13.7 8A5.7 5.7 0 1 1 2.3 8Z"
FRECCE = {"maximize": "M5.3 5.3L9.2 5.3L5.3 9.2ZM10.7 10.7L6.8 10.7L10.7 6.8Z", "restore": "M7.6 7.6L7.6 4.2L4.2 7.6ZM8.4 8.4L8.4 11.8L11.8 8.4Z"}


def luci(tipo, t):
    """I pulsanti di WhiteSur: un cerchio con il bordo appena piu' scuro, e il segno quando ci si passa sopra."""
    pieno = tuple(int(t["luci"]["maximize" if tipo == "restore" else tipo][i:i + 2], 16) for i in (1, 3, 5))
    spento = tuple(int(t["luci"]["spento"][i:i + 2], 16) for i in (1, 3, 5))

    def tondo(colore, segno=False):
        disegno = (f'<path d="{TONDO}" {tinta(esadecimale(mescola(colore, (0, 0, 0), 0.18)))}/>'
                   f'<path d="{DENTRO}" {tinta(esadecimale(colore))}/>')
        nero = esadecimale(mescola(colore, (0, 0, 0), 0.72))
        if segno and tipo in FRECCE:
            disegno += f'<path d="{FRECCE[tipo]}" {tinta(nero)}/>'
        elif segno:
            disegno += f'<path d="{SEGNI[tipo]}" fill="none" stroke="{nero}" stroke-width="1.4" stroke-linecap="round"/>'
        return disegno

    return {
        "active": tondo(pieno), "inactive": tondo(spento), "hover": tondo(pieno, True), "hover-inactive": tondo(pieno, True),
        "pressed": tondo(mescola(pieno, (0, 0, 0), 0.22), True), "deactivated": f'<g opacity=".45">{tondo(spento)}</g>',
        "deactivated-inactive": f'<g opacity=".45">{tondo(spento)}</g>',
    }


def stati(tipo, t):
    if "luci" in t:
        return luci(tipo, t)
    scuro = t["scuro"]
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


# Con la barra come su Windows (portale/barra.py) anche i pulsanti sono quelli che conosce chi arriva da li': trattino, quadrato e X, larghi e
# attaccati all'angolo. Passandoci sopra si accende solo quello, e la X diventa rossa. La misura e' quella della barra del titolo.
LARGO, ALTO, ANGOLO = 46, 34, 12
WINDOWS = {
    "close": "M18.5 12.5L27.5 21.5M27.5 12.5L18.5 21.5",
    "minimize": "M18 17.5L28 17.5",
    "maximize": "M20 12.5H26A1.5 1.5 0 0 1 27.5 14V20A1.5 1.5 0 0 1 26 21.5H20A1.5 1.5 0 0 1 18.5 20V14A1.5 1.5 0 0 1 20 12.5Z",
    "restore": "M19.5 14.5H24.5A1 1 0 0 1 25.5 15.5V20.5A1 1 0 0 1 24.5 21.5H19.5A1 1 0 0 1 18.5 20.5V15.5A1 1 0 0 1 19.5 14.5ZM20.5 12.5H25.5A2 2 0 0 1 27.5 14.5V19.5",
}
ROSSO, ROSSO_PREMUTO = "#c42b1c", "#a92417"


def segno_windows(tipo, colore):
    return f'<path d="{WINDOWS[tipo]}" fill="none" stroke="{colore}" stroke-width="{1.1 if tipo == "close" else 1}" stroke-linejoin="round"/>'


def colori_windows(tipo, t):
    """Per ogni stato il colore del segno, e quello che gli sta dietro: None quando non c'e' niente."""
    sfondo, testo, _, fermo = t["finestra"]
    if tipo == "close":
        sopra, premuto = ("#ffffff", ROSSO), ("#ffffff", ROSSO_PREMUTO)
    else:
        sopra, premuto = ((esadecimale(testo), esadecimale(mescola(sfondo, testo, quanto))) for quanto in (0.12, 0.2))
    return {"active": (esadecimale(testo), None), "inactive": (esadecimale(fermo), None), "hover": sopra, "hover-inactive": sopra, "pressed": premuto}


def stati_windows(tipo, t):
    # In alto a destra la finestra e' tonda, e la X ci sta dentro
    forma = f"M0 0H{LARGO - ANGOLO}A{ANGOLO} {ANGOLO} 0 0 1 {LARGO} {ANGOLO}V{ALTO}H0Z" if tipo == "close" else f"M0 0H{LARGO}V{ALTO}H0Z"
    disegni = {stato: (f'<path d="{forma}" {tinta(dietro)}/>' if dietro else "") + segno_windows(tipo, segno) for stato, (segno, dietro) in colori_windows(tipo, t).items()}
    return disegni | dict.fromkeys(("deactivated", "deactivated-inactive"), f'<g opacity=".35">{disegni["inactive"]}</g>')


def pulsante(tipo, t, windows=False):
    """Tutti gli stati di un pulsante in un file solo, come li vuole il bordo delle finestre di KDE."""
    disegni, largo, alto = (stati_windows(tipo, t), LARGO, ALTO) if windows else (stati(tipo, t), 16, 16)
    passo = largo + 4
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{passo * len(disegni)}" height="{alto}" viewBox="0 0 {passo * len(disegni)} {alto}">{SFUMATURA}'
    for i, (stato, disegno) in enumerate(disegni.items()):
        # Il quadrato quasi invisibile tiene fissa la misura: senza, il rombo verrebbe stirato
        svg += (f'<g id="{stato}-center" transform="translate({passo * i} 0)">'
                f'<path d="M0 0h{largo}v{alto}H0z" fill="#000" fill-opacity="0.004"/>{disegno}</g>')
    return svg + "</svg>\n"


def nel_css(svg):
    return f'url("data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}")'


def pulsante_gtk(tipo, stato, t):
    """Un solo stato, dentro il CSS. E' grande 64 punti perche' resti nitido anche sugli schermi 4K."""
    return nel_css('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 16 16">'
                   f'{SFUMATURA}{stati(tipo, t)[stato]}</svg>')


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
        # Oro pieno con scritte scure, blu con scritte bianche; per i testi in quel colore un tono che si legga sullo sfondo
        "accent-bg": t["contorno"], "accent-fg": leggibile((26, 18, 6), [t["contorno"]], 4.5) if t["accento"] else (255, 255, 255),
        "accent": leggibile(t["contorno"], (finestra, alterno, elenco), 4.5),
    }


def pulsanti_gtk(t):
    """Le regole che mettono i nostri pulsanti nelle finestre delle app GTK 4."""
    regole = []
    for tipo in ("close", "minimize", "maximize", "restore"):
        nome = f"windowcontrols > button.{'maximize' if tipo == 'restore' else tipo}"
        prima = "window.maximized " if tipo == "restore" else ""
        # Passando su un pulsante si accendono tutti e tre
        sopra = nome.replace("windowcontrols", "windowcontrols:hover")
        for selettore, stato in ((nome, "active"), (f"{nome}:backdrop", "inactive"), (sopra, "hover"),
                                 (f"{sopra}:backdrop", "hover"), (f"{sopra}:active", "pressed")):
            regole.append(f"{prima}{selettore} {{ background-image: {pulsante_gtk(tipo, stato, t)}; }}")
    return regole


# Intorno ai pulsanti c'e' un margine, e con questi non ci deve essere: il mouse spinto nell'angolo chiude la finestra. libadwaita lo mette nel
# riquadro dentro la barra, GTK da solo nella barra: qui si fa sempre come la prima, cosi' si sa quanto si devono allargare
MISURE_WINDOWS = f"""headerbar.titlebar {{ padding: 0; }}
headerbar.titlebar > windowhandle > box {{ padding: 6px 7px; }}
headerbar.titlebar.default-decoration > windowhandle > box {{ padding: 3px 4px; }}
windowcontrols.end {{ margin: -6px -7px -6px 4px; border-spacing: 0; }}
.collapse-spacing windowcontrols.end {{ margin-top: -6px; margin-bottom: -4px; }}
.default-decoration windowcontrols.end {{ margin: -3px -4px -3px 4px; }}
.collapse-spacing .default-decoration windowcontrols.end {{ margin-top: -3px; margin-bottom: -1px; }}
windowcontrols.end > button {{ min-width: {LARGO}px; min-height: {ALTO}px; margin: 0; padding: 0; border-radius: 0; background-size: {LARGO}px {ALTO}px; transition: none; }}
window:not(.maximized):not(.fullscreen):not(.tiled) windowcontrols.end > button.close {{ border-top-right-radius: {ANGOLO}px; }}
sheet windowcontrols.end > button {{ min-height: {ALTO + 12}px; }}
sheet windowcontrols.end > button.close {{ border-top-right-radius: 15px; }}
"""


def pulsanti_gtk_windows(t):
    """Gli stessi, come su Windows: il segno e' un disegno, quello che c'e' dietro un colore che riempie tutta l'altezza."""
    regole = []
    for tipo in ("close", "minimize", "maximize", "restore"):
        nome = f"{'window.maximized ' if tipo == 'restore' else ''}windowcontrols > button.{'maximize' if tipo == 'restore' else tipo}"
        colori = colori_windows(tipo, t)
        for selettore, stato in ((nome, "active"), (f"{nome}:backdrop", "inactive"), (f"{nome}:hover", "hover"), (f"{nome}:hover:backdrop", "hover"), (f"{nome}:hover:active", "pressed")):
            segno, dietro = colori[stato]
            disegno = nel_css(f'<svg xmlns="http://www.w3.org/2000/svg" width="{LARGO * 4}" height="{ALTO * 4}" viewBox="0 0 {LARGO} {ALTO}">{segno_windows(tipo, segno)}</svg>')
            regole.append(f"{selettore} {{ background-image: {disegno}; background-color: {dietro or 'transparent'}; }}")
    return regole


def ora_del_giorno(t, variabili, regole=()):
    """Un pezzo di foglio di stile che vale solo col tema chiaro o solo con quello scuro."""
    righe = [f"    --{nome}-color: {esadecimale(c)};" for nome, c in variabili.items()]
    modo = "dark" if t["scuro"] else "light"
    return "\n".join([f"@media (prefers-color-scheme: {modo}) {{", ":root {", *righe, "}", *regole, "}", ""])


def libadwaita(t, windows=False):
    """Colori e pulsanti per le app GTK 4. Cambiano anche ad app aperta, quando si passa al chiaro o allo scuro."""
    return ora_del_giorno(t, colori_gtk(t), pulsanti_gtk_windows(t) if windows else pulsanti_gtk(t))
