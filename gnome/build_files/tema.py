#!/usr/bin/env python3
"""Colori di NeferOS per GNOME: scrivania, app GTK e terminale.

Uso: tema.py CARTELLA_SHARE        (nella build: /usr/share)

I fogli di stile della scrivania nascono da quelli di GNOME che sono nell'immagine: ogni regola che contiene un
colore viene riscritta con i nostri. Quando GNOME cambia forma a un menu, NeferOS lo segue da sola. Quello che ha
anche una forma nostra (barra, dock, angoli) sta in scrivania.css, qui accanto.
SPDX-FileCopyrightText: 2026 Neferion & Claude AI
SPDX-License-Identifier: GPL-3.0-or-later
"""
import re
import string
import sys
from pathlib import Path

import gi

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "aspetto"))
from colori import SFUMATURA, STILI, colori_gtk, esadecimale, ora_del_giorno, pulsanti_gtk, stati, traduci  # noqa: E402

gi.require_version("Gio", "2.0")
from gi.repository import Gio  # noqa: E402

SHARE = Path(sys.argv[1])
QUI = Path(__file__).resolve().parent
ESTENSIONE = SHARE / "gnome-shell/extensions/neferos@neferion"
TINTA = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([\d\s.,%]+\)")
# Blur my Shell sfoca quello che sta dietro i menu e ci stende sopra un velo grigio. Il nostro e' piu' pieno: di
# notte resta blu, di giorno non si sporca con lo scuro della sfocatura. Qui, per ogni velo, se prende quello scuro o quello chiaro.
VELI = {"rgba(30, 30, 33, 0.5)": 0, "rgba(255, 255, 255, 0.58)": 1, "rgba(255, 255, 255, 0.65)": 1}
# Le altre proprieta' con un colore sono sfondi, bordi e ombre
TESTO = {"color", "selected-color", "caret-color", "-st-caret-color", "warning-color"}


def scrivi(percorso, testo):
    percorso.parent.mkdir(parents=True, exist_ok=True)
    percorso.write_text(testo, encoding="utf-8")


# ---------------------------------------------------------------------------
# Scrivania
# ---------------------------------------------------------------------------
def leggi_colore(scritto):
    """(rosso, verde, blu, trasparenza come era scritta oppure None)"""
    if scritto.startswith("#"):
        cifre = scritto[1:]
        if len(cifre) in (3, 4):
            cifre = "".join(c * 2 for c in cifre)
        colore = tuple(int(cifre[i:i + 2], 16) for i in (0, 2, 4))
        return colore, None if len(cifre) == 6 else f"{int(cifre[6:8], 16) / 255:.3g}"
    parti = [p.strip() for p in scritto[scritto.index("(") + 1:-1].split(",")]
    return tuple(int(p) for p in parti[:3]), parti[3] if len(parti) == 4 else None


def compagni(t):
    """Il tema scuro e quello chiaro dello stesso stile."""
    return next(coppia for coppia in STILI.values() if t in coppia)


def nostro(scritto, proprieta, t):
    notte = compagni(t)[0]
    colore, alfa = leggi_colore(scritto)
    chiaro = min(colore) >= 200
    if alfa is not None and colore == (0, 0, 0):
        return scritto  # ombre
    if t["scuro"]:
        nuovo = t["insiemi"]["Window"][2] if proprieta in TESTO and min(colore) >= 245 else traduci(colore, t)
    elif proprieta in TESTO:
        # Anche di giorno qualche parte di GNOME resta scura, e li' il testo e' chiaro
        nuovo = notte["insiemi"]["Window"][2] if chiaro else traduci(colore, t)
    elif chiaro:
        nuovo = traduci(colore, t, anche_estremi=True)
    else:
        # Veli scuri sopra un fondo chiaro, oppure parti che restano scure: queste prendono il colore della notte
        nuovo = traduci(colore, t if alfa is not None and float(alfa) < 0.5 else notte)
    nuovo = tuple(round(max(0, min(255, x))) for x in nuovo)
    return esadecimale(nuovo) if alfa is None else f"rgba({nuovo[0]}, {nuovo[1]}, {nuovo[2]}, {alfa})"


def regole(testo):
    testo = re.sub(r"/\*.*?\*/", "", testo, flags=re.S)
    for selettori, corpo in re.findall(r"([^{}]+)\{([^{}]*)\}", testo):
        voci = [voce.partition(":") for voce in corpo.split(";") if ":" in voce]
        yield " ".join(selettori.split()), [(nome.strip(), valore.strip()) for nome, _, valore in voci]


def davanti(selettori):
    """Aggiunge a ogni selettore il contenitore di tutta la scrivania, cosi' la nostra regola vale piu' dell'originale.

    Blur my Shell mette le sue classi proprio su quel contenitore: li' il nome va attaccato, senza spazio."""
    nuovi = []
    for s in (s.strip() for s in selettori.split(",")):
        if re.match(r"\.(bms-popup|overview-components|blurred-overview)", s):
            nuovi.append("#uiGroup" + s)
        nuovi.append("#uiGroup " + s)
    return ", ".join(nuovi)


def scrivania(t, originale, dorata, estensione=False):
    """Le regole con un colore, riscritte. "dorata" mette l'oro di NeferOS, o il blu di WhiteSur, al posto del colore in risalto di GNOME."""
    risalto = {}
    if dorata:
        gtk = colori_gtk(t)
        risalto = {"-st-accent-color": esadecimale(gtk["accent-bg"]), "-st-accent-fg-color": esadecimale(gtk["accent-fg"])}
    trovate = []
    for selettori, voci in regole(originale):
        cambiate = []
        for posto, (nome, valore) in enumerate(voci):
            # Blur my Shell scrive il blu di GNOME e subito dopo il colore in risalto: conta il secondo
            if any(altro == nome and "-st-accent" in dopo for altro, dopo in voci[posto + 1:]):
                continue
            nuovo = TINTA.sub(lambda m, nome=nome: compagni(t)[VELI[m[0]]]["scrivania"]["menu"] if estensione and m[0] in VELI else nostro(m[0], nome, t), valore)
            for vecchio, tinta in risalto.items():
                nuovo = nuovo.replace(vecchio, tinta)
            if nuovo != valore:
                cambiate.append(f"  {nome}: {nuovo};")
        if cambiate:
            trovate.append("\n".join([f"{davanti(selettori) if estensione else selettori} {{", *cambiate, "}"]))
    return trovate


def valori(t):
    """I colori che scrivania.css chiama per nome."""
    finestra, alterno, testo = t["insiemi"]["Window"]
    return {
        "finestra": esadecimale(finestra), "alterno": esadecimale(alterno), "testo": esadecimale(testo),
        "elenco": esadecimale(t["insiemi"]["View"][0]), "oro": esadecimale(t["contorno"]),
        # Nella panoramica e sulle schermate di accesso e di blocco lo sfondo e' sempre scuro
        "chiaro": esadecimale(compagni(t)[0]["insiemi"]["Window"][2]),
        # Il segno sotto le app aperte: il diamante d'oro, o il puntino di WhiteSur
        "segno": 'transparent !important; background-image: url("diamante.svg"); background-size: 7px 7px' if t["accento"]
                 else f"{esadecimale(testo)} !important; border-radius: 4px",
        "misura": "7px" if t["accento"] else "4px", **t["scrivania"],
    }


def fogli():
    risorsa = Gio.Resource.load(str(SHARE / "gnome-shell/gnome-shell-theme.gresource"))
    forma = string.Template((QUI / "scrivania.css").read_text(encoding="utf-8"))
    for stile, ora, variante, t in ((stile, *una) for stile, (notte, giorno) in STILI.items() for una in (("notte", "dark", notte), ("giorno", "light", giorno))):
        percorso = f"/org/gnome/shell/theme/gnome-shell-{variante}.css"
        originale = bytes(risorsa.lookup_data(percorso, Gio.ResourceLookupFlags.NONE).get_data()).decode()
        for nome, dorata in ((f"{ora}.css", False), (f"{ora}-oro.css", True)):
            righe = scrivania(t, originale, dorata)
            if len(righe) < 300:
                raise SystemExit(f"nel foglio di stile di GNOME ho trovato solo {len(righe)} regole con un colore")
            # Queste due estensioni colorano per conto loro menu, notifiche, barra e dock
            for altra in ("blur-my-shell@aunetx", "dash-to-dock@micxgx.gmail.com"):
                foglio = ESTENSIONE.parent / altra / "stylesheet.css"
                righe += scrivania(t, foglio.read_text(encoding="utf-8"), dorata, estensione=True)
            testa = (f"/* {t['titolo']}. File creato da gnome/build_files/tema.py con le regole di GNOME Shell e Dash to\n"
                     "   Dock (GPL-2.0-or-later) e di Blur my Shell (GPL-3.0-or-later): vale quest'ultima licenza. */\n")
            scrivi(ESTENSIONE / f"{stile}-{nome}", testa + "\n".join(righe) + "\n" + forma.substitute(valori(t)))
            print(f"scrivania, {stile}-{nome}: {len(righe)} regole")


# ---------------------------------------------------------------------------
# App GTK
# ---------------------------------------------------------------------------
TESTA = "/* {} con i colori di NeferOS. File creato da gnome/build_files/tema.py */\n"


def gtk4():
    """App GTK 4 e libadwaita. L'oro, o il blu di WhiteSur, sta a parte: chi sceglie un altro colore in risalto vede quello di GNOME."""
    for stile, coppia in STILI.items():
        fogli = {"colori": "", "oro": ""}
        for t in coppia:
            voci = colori_gtk(t)
            oro = {nome: voci.pop(nome) for nome in ("accent-bg", "accent-fg", "accent")}
            fogli["colori"] += ora_del_giorno(t, voci, pulsanti_gtk(t))
            fogli["oro"] += ora_del_giorno(t, oro)
        for nome, testo in fogli.items():
            scrivi(SHARE / f"neferos/gtk/{stile}-{nome}.css", TESTA.format("App GTK 4 e libadwaita") + testo)


def gtk3():
    """App GTK 3 (Dischi, Gestore macchine virtuali): il tema adw-gtk3 che c'e' in Bazzite, ricolorato."""
    forma = (QUI / "gtk3.css").read_text(encoding="utf-8")
    for t in (t for coppia in STILI.values() for t in coppia):
        cartella, base = SHARE / "themes" / t["gtk3"], "adw-gtk3-dark" if t["scuro"] else "adw-gtk3"
        originale = (SHARE / f"themes/{base}/gtk-3.0/gtk.css").read_text(encoding="utf-8")
        # Le immagini restano le sue, gli angoli delle finestre diventano tondi come nelle altre
        originale = originale.replace('url("assets/', f'url("../../{base}/gtk-3.0/assets/').replace("url('assets/", f"url('../../{base}/gtk-3.0/assets/")
        originale, quanti = re.subn(r"(?m)^(\s*border[a-z-]*-radius: )15px", r"\g<1>12px", originale)
        # L'ultimo colore scritto con lo stesso nome e' quello che conta
        colori = [f"@define-color {nome.replace('-', '_')}_color {esadecimale(c)};" for nome, c in colori_gtk(t).items()]
        if quanti < 5 or "@define-color window_bg_color" not in originale:
            raise SystemExit(f"il tema {base} e' cambiato: angoli {quanti}")
        scrivi(cartella / "gtk-3.0/gtk.css", TESTA.format("App GTK 3: il tema adw-gtk3 di lassekongo83 (LGPL-2.1)") + originale + "\n" + "\n".join(colori) + "\n" + forma)
        if t["scuro"]:
            # Le app fatte con libhandy, come Dischi, di notte cercano il foglio con questo nome: se non c'e' tornano grigie
            scrivi(cartella / "gtk-3.0/gtk-dark.css", '@import url("gtk.css");\n')
        # Per GTK 4 il tema non conta, ma senza questa cartella le app che non usano libadwaita si lamentano
        scrivi(cartella / "index.theme", "\n".join([
            "[Desktop Entry]", "Type=X-GNOME-Metatheme", f"Name={t['titolo']}", "Encoding=UTF-8", "",
            "[X-GNOME-Metatheme]", f"GtkTheme={t['gtk3']}", f"IconTheme={'NeferOS' if t in STILI['whitesur'] else ''}WhiteSur-{'dark' if t['scuro'] else 'light'}",
            "CursorTheme=WhiteSur-cursors", "ButtonLayout=close,minimize,maximize:", ""]))
        for tipo in ("close", "minimize", "maximize", "restore"):
            for stato in ("active", "inactive", "hover", "pressed"):
                # Disegnati grandi, cosi' restano nitidi anche sugli schermi 4K
                scrivi(cartella / f"gtk-3.0/pulsanti/{tipo}-{stato}.svg",
                       '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 16 16">'
                       f"{SFUMATURA}{stati(tipo, t)[stato]}</svg>\n")


# ---------------------------------------------------------------------------
# Terminale
# ---------------------------------------------------------------------------
def terminale():
    """Gli stessi colori di Konsole nella versione KDE, scritti come li vuole Ptyxis."""
    for nome, stile, file in (("NeferOS", "neferos", ("NeferOS", "NeferOSGiorno")), ("WhiteSur", "whitesur", ("WhiteSurScuro", "WhiteSurChiaro"))):
        righe = ["[Palette]", f"Name={nome}", "Primary=true", ""]
        for sezione, quale in (("Light", 1), ("Dark", 0)):
            t = STILI[stile][quale]
            testo = (QUI.parent / f"system_files/usr/share/konsole/{file[quale]}.colorscheme").read_text(encoding="utf-8")
            tinte = {parte: esadecimale(tuple(int(n) for n in colore.split(",")))
                     for parte, colore in re.findall(r"\[(\w+)\]\nColor=([\d,]+)", testo)}
            finestra, _alterno, scritte = t["insiemi"]["Window"]
            righe += [f"[{sezione}]", f"Background={tinte['Background']}", f"Foreground={tinte['Foreground']}",
                      f"Cursor={esadecimale(t['contorno'])}", f"TitlebarBackground={esadecimale(finestra)}",
                      f"TitlebarForeground={esadecimale(scritte)}"]
            righe += [f"Color{n}={tinte[f'Color{n}']}" for n in range(8)]
            righe += [f"Color{n + 8}={tinte[f'Color{n}Intense']}" for n in range(8)]
            righe.append("")
        scrivi(SHARE / f"neferos/terminale/{nome}.palette", "\n".join(righe))


fogli()
gtk4()
gtk3()
terminale()
