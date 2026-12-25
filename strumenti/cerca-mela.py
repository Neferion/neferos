#!/usr/bin/env python3
"""Cerca il logo Apple nelle icone, a qualunque dimensione e posizione.

Va lanciato quando si cambia ICONE_COMMIT in build_files/aspetto/icone.sh:

    pip install fonttools opencv-python-headless
    git clone https://github.com/vinceliuice/WhiteSur-icon-theme
    python3 strumenti/cerca-mela.py WhiteSur-icon-theme

Con un secondo argomento controlla un'altra cartella, per esempio le icone gia' installate.
La sagoma da cercare viene letta dal tema stesso (remote-desktop.svg), cosi' non sta in questo repository.
"""
import re
import sys
from pathlib import Path

import cv2
import numpy as np
from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path

LATO = 64
SOGLIA = 0.95  # le sagome vere stanno sopra 0,98, tutto il resto sotto 0,88
PASSI = np.linspace(0, 1, 9)[1:]


def contorni(d):
    """Divide un tracciato SVG in contorni chiusi, con le curve ridotte a segmenti."""
    penna = RecordingPen()
    try:
        parse_path(d, penna)
    except Exception:
        return []
    trovati, punti = [], []
    for comando, valori in penna.value:
        if comando in ("moveTo", "closePath", "endPath"):
            if len(punti) > 2:
                trovati.append(punti)
            punti = [valori[0]] if comando == "moveTo" else punti[:1]
        elif comando == "lineTo":
            punti.append(valori[0])
        else:
            curva = np.array([punti[-1], *valori], float)
            for t in PASSI:
                c = curva
                while len(c) > 1:
                    c = c[:-1] * (1 - t) + c[1:] * t
                punti.append(tuple(c[0]))
    if len(punti) > 2:
        trovati.append(punti)
    return trovati


def sagoma(punti):
    """Disegna il contorno in un quadrato, cosi' dimensione e posizione non contano."""
    a = np.array(punti, float)
    angolo = a.min(0)
    misura = a.max(0) - angolo
    if misura.min() < 1e-6:
        return None, 0
    tela = np.zeros((LATO, LATO), np.uint8)
    cv2.fillPoly(tela, [np.round((a - angolo) / misura * (LATO - 1) * 16).astype(np.int32)], 1, shift=4)
    return tela.astype(bool), misura[0] / misura[1]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    tema = Path(sys.argv[1])
    cartella = Path(sys.argv[2]) if len(sys.argv) > 2 else tema
    campione = next(tema.rglob("remote-desktop.svg"), None)
    tracciato = re.search(r' d="(M14\.225 15\.594[^"]+)"', campione.read_text()) if campione else None
    if not tracciato:
        sys.exit("In remote-desktop.svg non c'e' piu' la sagoma di riferimento: va scelto un altro file.")
    mela, proporzione = sagoma(contorni(tracciato[1])[0])

    trovate = 0
    for file in sorted(cartella.rglob("*.svg")):
        if file.is_symlink():
            continue
        for d in re.findall(r'\sd="([^"]{60,})"', file.read_text(errors="replace")):
            uguale = False
            for punti in contorni(d):
                forma, p = sagoma(punti)
                if forma is None or not 0.7 < p / proporzione < 1.4:
                    continue
                if (forma & mela).sum() / (forma | mela).sum() > SOGLIA:
                    uguale = True
                    break
            if uguale:
                print(file.relative_to(cartella))
                trovate += 1
                break
    print(f"Icone con la mela: {trovate}")
    sys.exit(1 if trovate else 0)


if __name__ == "__main__":
    main()
