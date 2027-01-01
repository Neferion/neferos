#!/usr/bin/env python3
"""Ritaglia le foto della guida e le mette al loro posto: docs/ per l'italiano, docs/en/ per l'inglese.

Le foto si fanno da GitHub con «Giro nel sistema», opzione foto, una volta per lingua e per desktop. Poi, con pillow installato:

    gh run download NUMERO -D CARTELLA
    python3 strumenti/foto-guida.py CARTELLA docs        oppure docs/en

Le finestre stanno sempre nello stesso punto (le mette in fila giro/foto.py), quindi i ritagli valgono per tutte e due le lingue.
Quelle dell'installatore e del menu all'accensione arrivano invece dalle prove delle ISO.
"""
import sys
from pathlib import Path

from PIL import Image

RITAGLI = {
    "desktop-giorno": ("desktop-giorno", None),
    "desktop-notte": ("desktop-notte", None),
    "whitesur-notte": ("desktop-whitesur-notte", None),
    "whitesur-giorno": ("desktop-whitesur-giorno", None),
    "desktop": ("gaming-center-inizio", None),
    "gaming-center": ("gaming-center-negozi", (370, 115, 1550, 915)),
    "guida-giochi": ("guida-giochi", (620, 162, 1550, 628)),
    "guida-scheda": ("guida-scheda", (640, 146, 1280, 868)),
    "portale": ("portale-inizio", (340, 78, 1580, 952)),
    "portale-sistema": ("portale-sistema", (340, 78, 1580, 952)),
    "aggiornamenti": ("portale-aggiornamenti", (340, 78, 1580, 952)),
    "questo-pc": ("questo-pc", None),
    "barra-windows": ("barra-windows", None),
    "avvisi": ("avvisi", (1500, 0, 1920, 354)),
}

cartella, dove = Path(sys.argv[1]), Path(sys.argv[2])


def foto(nome):
    trovate = sorted(cartella.rglob(f"[0-9][0-9][0-9]-{nome}.png"))
    return Image.open(trovate[-1]).convert("RGB") if trovate else None


def salva(immagine, nome):
    immagine.save(dove / f"{nome}.jpg", quality=88, optimize=True, progressive=True)
    print(dove / f"{nome}.jpg", immagine.size)


if any(cartella.rglob("giro-neferos-gnome*")):
    salva(foto("desktop-notte"), "gnome")
else:
    for nome, (scena, riquadro) in RITAGLI.items():
        if intera := foto(scena):
            salva(intera.crop(riquadro) if riquadro else intera, nome)
    if (cerca := foto("windows-cerca")) and (domanda := foto("windows-domanda")):
        due = Image.new("RGB", (1332, 470), "white")
        due.paste(cerca.crop((0, 0, 660, 470)), (0, 0))
        due.paste(domanda.crop((627, 317, 1293, 787)), (666, 0))
        salva(due, "windows")
