#!/usr/bin/env python3
"""Disegna le immagini con cui il Portale fa scegliere la barra: NeferOS o come su Windows, di notte e di giorno, nei due stili.

Sono disegni e non foto: in una tessera piccola una barra vera sarebbe alta tre punti. Servono djxl, rsvg-convert, pillow e, per lo stile
WhiteSur, le sue icone come le prepara la costruzione: in un PC con NeferOS stanno in /usr/share/icons/NeferOSWhiteSur.

    python3 strumenti/anteprime-barra.py [CARTELLA-DELLE-ICONE]
"""
import base64
import io
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

QUI = Path(__file__).resolve().parent.parent
SFONDO = QUI / "system_files/usr/share/wallpapers/NeferOS-Dune/contents"
DOVE = QUI / "system_files/usr/share/neferos/portale"
ICONE_WHITESUR = Path(sys.argv[1] if len(sys.argv) > 1 else "/usr/share/icons/NeferOSWhiteSur")
# Quelle che in WhiteSur hanno un disegno loro. Il Gaming Center e il Portale tengono il nostro
WHITESUR = {"folder": "places/scalable/folder", "user-trash": "places/scalable/user-trash", "computer": "devices/scalable/computer", "file": "apps/scalable/org.kde.dolphin",
            "macchine": "apps/scalable/virt-manager", "terminale": "apps/scalable/org.kde.konsole", "impostazioni": "apps/scalable/systemsettings"}
COLORI = {
    "notte": {"barra": "#0b1030", "filo": "#ffffff", "testo": "#f4f6ff", "lato": "#11183c", "finestra": "#1c2450", "riga": "#3a4580", "oro": "#f2b04c"},
    "giorno": {"barra": "#f7f3ec", "filo": "#000000", "testo": "#1f2540", "lato": "#efe9df", "finestra": "#fdfbf8", "riga": "#ddd5c8", "oro": "#c9861f"},
}
COLORI_WHITESUR = {
    "notte": {"barra": "#1c1c1e", "filo": "#ffffff", "testo": "#f5f5f7", "lato": "#242424", "finestra": "#333333", "riga": "#5a5a5c"},
    "giorno": {"barra": "#f4f4f6", "filo": "#000000", "testo": "#1d1d1f", "lato": "#ececee", "finestra": "#ffffff", "riga": "#d2d2d7"},
}


def dentro(immagine, tipo="PNG"):
    dati = io.BytesIO()
    immagine.save(dati, tipo, quality=90)
    return f"data:image/{tipo.lower()};base64,{base64.b64encode(dati.getvalue()).decode()}"


def icona(nome, x, y, lato, c):
    if "oro" not in c and nome in WHITESUR:
        fatta = subprocess.run(["rsvg-convert", "-w", str(lato * 2), "-h", str(lato * 2), ICONE_WHITESUR / f"{WHITESUR[nome]}.svg"], capture_output=True, check=True).stdout
        foto = Image.open(io.BytesIO(fatta))
    else:
        foto = Image.open(QUI / f"icone/foto/{nome}.png").convert("RGBA").resize((lato * 2, lato * 2), Image.Resampling.LANCZOS)
    return f'<image x="{x}" y="{y}" width="{lato}" height="{lato}" href="{dentro(foto)}"/>'


def simbolo(x, y, r, colore):
    """Il nostro segno: un diamante dentro un cerchio."""
    d = r * 0.5
    return (f'<circle cx="{x}" cy="{y}" r="{r - r * .11}" fill="none" stroke="{colore}" stroke-width="{r * .22}"/>'
            f'<path d="M{x} {y - d}L{x + d} {y}L{x} {y + d}L{x - d} {y}Z" fill="{colore}"/>')


def pulsanti(x, y, c, ordine):
    """Chiudi pieno, riduci a meta', ingrandisci vuoto. In WhiteSur tre cerchi: rosso, giallo e verde. Con la barra come su Windows, a destra,
    il nostro stile ha trattino, quadrato e X."""
    if "oro" in c and ordine == "IAX":
        return (f'<path transform="translate({x} {y})" d="M-16-.5H-6M10-5.5h7a1.6 1.6 0 0 1 1.6 1.6v7a1.6 1.6 0 0 1-1.6 1.6h-7a1.6 1.6 0 0 1-1.6-1.6v-7a1.6 1.6 0 0 1 1.6-1.6zM33-5.5L43 4.5M43-5.5L33 4.5" '
                f'fill="none" stroke="{c["testo"]}" stroke-width="1.5" stroke-linecap="round"/>')
    if "oro" not in c:
        return "".join(f'<circle cx="{x + k * 21}" cy="{y}" r="6.5" fill="{dict(X="#ff5f57", I="#febc2e", A="#28c840")[quale]}"/>' for k, quale in enumerate(ordine))
    pezzi, r = [], 7.5
    for k, quale in enumerate(ordine):
        a = x + k * 21
        forma = f"M{a} {y - r}L{a + r} {y}L{a} {y + r}L{a - r} {y}Z"
        pezzi.append(f'<path d="{forma}" fill="{c["oro"] if quale == "X" else "none"}" stroke="{c["oro"]}" stroke-width="1.8" stroke-linejoin="round"/>')
        if quale == "I":
            pezzi.append(f'<path d="M{a - r} {y}H{a + r}L{a} {y + r}Z" fill="{c["oro"]}"/>')
    return "".join(pezzi)


def finestra(x, y, l, a, c, windows):
    righe = "".join(f'<rect x="{x + 18}" y="{y + 52 + k * 24}" width="{w}" height="9" rx="4.5" fill="{c["riga"]}"/>' for k, w in enumerate((58, 46, 62, 40)))
    cartelle = "".join(icona("folder", x + 124 + (k % 4) * 58, y + 46 + k // 4 * 62, 46, c) for k in range(8))
    segni = pulsanti(x + l - 62, y + 21, c, "IAX") if windows else pulsanti(x + 20, y + 21, c, "XIA")
    return (f'<rect x="{x}" y="{y + 8}" width="{l}" height="{a}" rx="15" fill="#000" opacity=".28" filter="url(#ombra)"/>'
            f'<rect x="{x}" y="{y}" width="{l}" height="{a}" rx="14" fill="{c["finestra"]}"/>'
            f'<path d="M{x} {y + 14}a14 14 0 0 1 14-14h86v{a}h-86a14 14 0 0 1-14-14z" fill="{c["lato"]}"/>{righe}{cartelle}{segni}'
            f'<rect x="{x + .5}" y="{y + .5}" width="{l - 1}" height="{a - 1}" rx="13.5" fill="none" stroke="{c["filo"]}" opacity=".12"/>')


def disegna(stile, barra, ora):
    c, windows = (COLORI_WHITESUR if stile else COLORI)[ora], barra == "windows"
    with tempfile.NamedTemporaryFile(suffix=".png") as grande:
        subprocess.run(["djxl", SFONDO / f"images{'_dark' if ora == 'notte' else ''}/3840x2160.jxl", grande.name], check=True, capture_output=True)
        sfondo = dentro(Image.open(grande.name).convert("RGB").resize((1536, 864), Image.Resampling.LANCZOS), "JPEG")
    testo = f'font-family="Inter" font-weight="500" fill="{c["testo"]}"'
    if windows:
        app = "".join(icona(nome, 66 + k * 46, 388, 34, c) for k, nome in enumerate(("file", "gaming_center", "macchine", "terminale", "impostazioni", "portale")))
        cose = (finestra(236, 74, 372, 236, c, True) + icona("computer", 34, 26, 58, c) + icona("user-trash", 34, 112, 58, c)
                + f'<rect x="38" y="90" width="50" height="7" rx="3.5" fill="#fff" opacity=".9"/><rect x="42" y="176" width="42" height="7" rx="3.5" fill="#fff" opacity=".9"/>'
                f'<rect y="378" width="768" height="54" fill="{c["barra"]}" opacity=".93"/><rect y="378" width="768" height="1" fill="{c["filo"]}" opacity=".14"/>'
                f'{simbolo(36, 405, 15, c["testo"])}{app}'
                f'<g transform="translate(-22 0)"><path d="M618 399h4l7-6v24l-7-6h-4z" fill="{c["testo"]}"/><path d="M634 399.5q4 5.5 0 11" fill="none" stroke="{c["testo"]}" stroke-width="2.4" stroke-linecap="round"/>'
                f'<path d="M651 400a13 13 0 0 1 18 0M655 405a7.5 7.5 0 0 1 10 0" fill="none" stroke="{c["testo"]}" stroke-width="2.4" stroke-linecap="round"/><circle cx="660" cy="411" r="2.2" fill="{c["testo"]}"/></g>'
                f'<text x="752" y="401" text-anchor="end" font-size="14.5" {testo}>11:48</text><text x="752" y="419" text-anchor="end" font-size="14.5" {testo}>01/01/2027</text>')
    else:
        nomi = ("file", "gaming_center", "macchine", "terminale", "impostazioni", "portale", "user-trash")
        largo = len(nomi) * 50 + 22
        x = (768 - largo) / 2
        parole = "".join(f'<rect x="{p}" y="11" width="{w}" height="8" rx="4" fill="{c["testo"]}" opacity=".8"/>' for p, w in ((46, 28), (86, 46), (144, 36), (192, 52)))
        cose = (finestra(198, 66, 372, 236, c, False) + f'<rect width="768" height="30" fill="{c["barra"]}" opacity=".9"/>{simbolo(24, 15, 9.5, c["testo"])}{parole}'
                f'<text x="754" y="20.5" text-anchor="end" font-size="15" {testo}>11:48</text>'
                f'<rect x="{x}" y="354" width="{largo}" height="66" rx="20" fill="{c["barra"]}" opacity=".82"/>'
                f'<rect x="{x + .5}" y="354.5" width="{largo - 1}" height="65" rx="19.5" fill="none" stroke="{c["filo"]}" opacity=".2"/>'
                + "".join(icona(nome, x + 14 + k * 50, 364, 44, c) for k, nome in enumerate(nomi)))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="768" height="432"><defs><filter id="ombra" x="-20%" y="-20%" width="140%" height="150%"><feGaussianBlur stdDeviation="12"/></filter></defs>'
           f'<image width="768" height="432" href="{sfondo}"/>{cose}</svg>')
    foto = subprocess.run(["rsvg-convert", "--unlimited"], input=svg.encode(), capture_output=True, check=True).stdout
    file = DOVE / f"barra-{stile}{barra}-{ora}.jpg"
    Image.open(io.BytesIO(foto)).convert("RGB").save(file, quality=88, optimize=True, progressive=True)
    print(file.relative_to(QUI), file.stat().st_size)


for stile in ("", "whitesur-"):
    for barra in ("neferos", "windows"):
        for ora in COLORI:
            disegna(stile, barra, ora)
