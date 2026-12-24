#!/usr/bin/env python3
"""Ridisegna il logo di NeferOS con i caratteri del terminale.

Uso: logo-terminale.py notte|giorno [righe] > logo.txt

Le misure sono quelle di neferos-logo.svg, disegnato su 256 punti. "notte" ha gli ori chiari
del logo, "giorno" gli stessi ori scuriti per leggersi su uno sfondo chiaro.
SPDX-FileCopyrightText: 2026 Neferion & Claude AI
SPDX-License-Identifier: Apache-2.0
"""
import sys

# Per ogni tema: sfumatura dell'anello e sfumatura del diamante
ORI = {
    "notte": (((0.0, (255, 231, 176)), (0.5, (240, 180, 85)), (1.0, (194, 122, 34))),
              ((0.0, (255, 246, 222)), (1.0, (243, 185, 92)))),
    "giorno": (((0.0, (196, 132, 40)), (0.5, (170, 104, 22)), (1.0, (128, 74, 12))),
               ((0.0, (204, 138, 44)), (1.0, (150, 88, 16)))),
}
CAMPIONI = 8
SEGNI = " .:-=+*#%@"


def sfuma(tappe, t):
    t = min(1.0, max(0.0, t))
    for (a, ca), (b, cb) in zip(tappe, tappe[1:]):
        if t <= b:
            k = (t - a) / (b - a)
            return tuple(x + (y - x) * k for x, y in zip(ca, cb))
    return tappe[-1][1]


def colore(x, y, anello, diamante):
    """Colore del logo in un punto, o None fuori dal disegno."""
    dx, dy = x - 128, y - 128
    if abs(dx) + abs(dy) <= 61:
        return sfuma(diamante, (y - 67) / 122)
    if 88 <= (dx * dx + dy * dy) ** 0.5 <= 112:
        vx, vy = 136, 196
        return sfuma(anello, ((x - 60) * vx + (y - 30) * vy) / (vx * vx + vy * vy))
    return None


def cella(x0, y0, largo, alto, ori):
    """Il carattere dipende da quanta parte della cella e' coperta dal disegno."""
    presi = [c for i in range(CAMPIONI) for j in range(CAMPIONI)
             if (c := colore(x0 + largo * (i + 0.5) / CAMPIONI, y0 + alto * (j + 0.5) / CAMPIONI, *ori))]
    segno = SEGNI[round(len(presi) / CAMPIONI**2 * (len(SEGNI) - 1))]
    if segno == " ":
        return " "
    r, g, b = (round(sum(c[k] for c in presi) / len(presi)) for k in range(3))
    return f"\x1b[1;38;2;{r};{g};{b}m{segno}\x1b[0m"


def disegna(tema, righe):
    colonne = round(righe * 22 / 9 / 2) * 2  # in Konsole, col nostro carattere, una cella misura 9x22 punti
    largo, alto = 232 / colonne, 232 / righe
    for r in range(righe):
        print("".join(cella(12 + c * largo, 12 + r * alto, largo, alto, ORI[tema]) for c in range(colonne)))
    print(f"{colonne}x{righe}", file=sys.stderr)


if __name__ == "__main__":
    disegna(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 17)
