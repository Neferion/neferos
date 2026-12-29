"""Fotografa le icone: python3 fai.py [nome ...]

Senza nomi le rifa' tutte: una ventina di secondi l'una su un processore da poco. Le foto da 512 punti vanno in foto/, e da li'
build_files/aspetto/programmi.py fa tutte le misure. Quelle di riserva del Gaming Center vanno da lui, da 128 punti, e quella
dell'installatore nei file della chiavetta.

Servono Python 3.13, Blender come libreria e il carattere Inter: pip install bpy shapely svgelements scipy fonttools pillow
"""

import sys
from pathlib import Path

from dispositivi import *
from PIL import Image

QUI = Path(__file__).resolve().parent
RISERVE = QUI.parent / "system_files/usr/share/neferos/gaming-center/icone"
CHIAVETTA = QUI.parent / "iso/live/shared/usr/share/icons/hicolor"


def fai(nome, lato=512, campioni=64):
    file = QUI / "foto" / f"{nome}.png"
    if nome in SIMBOLI:
        fai_cartella(nome, file, lato, campioni)
    elif nome.startswith("user-trash"):
        fai_cestino(nome.endswith("full"), file, lato, campioni)
    else:
        scena(lato, campioni)
        (I | E)[nome]()
        scatta(file)
    if nome.startswith("gc_"):
        Image.open(file).resize((128, 128), Image.Resampling.LANCZOS).save(RISERVE / f"{nome.replace('_', '-')}.png", optimize=True)
        file.unlink()
    if nome == "installa":
        for misura in (48, 64, 128, 256):
            piccola = CHIAVETTA / f"{misura}x{misura}/apps/neferos-installa.png"
            Image.open(file).resize((misura, misura), Image.Resampling.LANCZOS).save(piccola, optimize=True)
        file.unlink()
    print(nome, flush=True)


if __name__ == "__main__":
    (QUI / "foto").mkdir(exist_ok=True)
    for nome in sys.argv[1:] or [*SIMBOLI, "user-trash", "user-trash-full", *I, *E]:
        fai(nome)
