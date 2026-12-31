#!/usr/bin/env python3
"""Le anteprime dei temi, dalle foto vere: quelle del Portale e quelle che KDE mostra nelle Impostazioni.

Le foto si fanno da GitHub con «Giro nel sistema», opzione foto, una volta per KDE e una per GNOME. Poi, con pillow installato:

    gh run download NUMERO -D CARTELLA
    python3 strumenti/anteprime-temi.py CARTELLA
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

cartella, progetto = Path(sys.argv[1]), Path(__file__).resolve().parent.parent
PORTALE = progetto / "system_files/usr/share/neferos/portale"
TEMI = progetto / "system_files/usr/share/plasma/look-and-feel"
STILI = {"": ("org.neferos.desktop", "org.neferos.giorno.desktop"), "whitesur-": ("org.neferos.whitesur.scuro.desktop", "org.neferos.whitesur.chiaro.desktop")}
PICCOLA = (768, 432)


def salva(immagine, file, **come):
    immagine.save(file, optimize=True, **come)
    print(file.relative_to(progetto), immagine.size, file.stat().st_size // 1000, "kB")


def meta_e_meta(giorno, notte):
    """Giorno a sinistra e notte a destra, con il taglio un po' inclinato."""
    largo, alto = giorno.size
    maschera = Image.new("L", (largo * 4, alto * 4), 0)
    ImageDraw.Draw(maschera).polygon([(0, 0), (largo * 4 * 0.62, 0), (largo * 4 * 0.38, alto * 4), (0, alto * 4)], fill=255)
    return Image.composite(giorno, notte, maschera.resize((largo, alto), Image.LANCZOS))


desktop = "gnome" if any(cartella.rglob("giro-neferos-gnome*")) else "kde"
for stile, pacchetti in STILI.items():
    ore = {}
    for ora, pacchetto in zip(("notte", "giorno"), pacchetti):
        trovate = sorted(cartella.rglob(f"[0-9][0-9][0-9]-desktop-{stile}{ora}.png"))
        if not trovate:
            continue
        intera = Image.open(trovate[-1]).convert("RGB")
        ore[ora] = intera.resize(PICCOLA, Image.LANCZOS)
        salva(ore[ora], PORTALE / f"{desktop}-{stile}{ora}.jpg", quality=86, progressive=True)
        if desktop == "kde":
            salva(intera, TEMI / pacchetto / "contents/previews/fullscreenpreview.jpg", quality=86, progressive=True)
            salva(intera.resize((600, 337), Image.LANCZOS), TEMI / pacchetto / "contents/previews/preview.png")
    if desktop == "kde" and len(ore) == 2:
        salva(meta_e_meta(ore["giorno"], ore["notte"]), PORTALE / f"{desktop}-{stile}auto.jpg", quality=86, progressive=True)
