"""I disegni piccoli della schermata di avvio, nelle tre misure: punta di luce, diamante, lucchetto, campo e pallini della password.
Uso: python3 pezzi.py CARTELLA     (servono numpy, opencv e cairo). Quelli già pronti sono qui accanto."""
import math
import sys

import cv2
import numpy as np

try:
    import cairo
except ImportError:
    import cairocffi as cairo

D = sys.argv[1]


def png(nome, a, col):
    im = np.zeros((*a.shape, 4), np.uint8); c = np.broadcast_to(np.asarray(col, np.float32), (*a.shape, 3))
    im[..., :3] = np.round(c[..., ::-1]); im[..., 3] = np.round(np.clip(a, 0, 1) * 255); cv2.imwrite(f'{D}/{nome}', im, [cv2.IMWRITE_PNG_COMPRESSION, 9])
def tondo(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
for m, z in ((1080, 1), (1440, 4 / 3), (2160, 2)):
    def griglia(L): n = round(L * z); y, x = (np.mgrid[0:n, 0:n] - (n - 1) / 2) / z; return x, y, np.hypot(x, y)
    # la punta di luce che corre lungo l'anello
    x, y, r = griglia(120); k = np.exp(-(r / 18) ** 2)[..., None]
    png(f'{m}/punta.png', np.clip(np.exp(-(r / 7) ** 2) + .42 * np.exp(-r / 16), 0, 1) * np.clip((60 - r) / 14, 0, 1) * .92, np.array([255, 239, 210]) * k + np.array([255, 184, 112]) * (1 - k))
    # il diamante che respira: un alone e quattro raggi, come nel disegno
    x, y, r = griglia(220); l1 = np.abs(x) + np.abs(y)
    raggi = np.exp(-np.abs(y) / 1.5) * np.exp(-np.abs(x) / 34) + np.exp(-np.abs(x) / 1.5) * np.exp(-np.abs(y) / 31)
    png(f'{m}/stella.png', np.clip(.95 * np.exp(-(l1 / 11.5) ** 1.7) + .34 * np.exp(-r / 24) + .62 * raggi, 0, 1) * np.clip((110 - r) / 34, 0, 1), [255, 240, 214])
    def tela(w, h): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, round(w * z), round(h * z)); c = cairo.Context(s); c.scale(z, z); return s, c
    s, c = tela(56, 56); c.set_source_rgba(1, .93, .80, .95); c.set_line_width(3); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.arc(28, 21, 8.5, math.pi, 2 * math.pi); c.move_to(19.5, 21); c.line_to(19.5, 27); c.move_to(36.5, 21); c.line_to(36.5, 27); c.stroke()
    tondo(c, 14, 26, 28, 21, 5.5); c.fill(); c.set_operator(cairo.OPERATOR_CLEAR); c.arc(28, 35, 2.7, 0, 2 * math.pi); c.fill(); tondo(c, 26.9, 35, 2.2, 6, 1); c.fill(); s.write_to_png(f'{D}/{m}/lucchetto.png')
    s, c = tela(280, 44); tondo(c, 1, 1, 278, 42, 21); c.set_source_rgba(1, 1, 1, .11); c.fill_preserve(); c.set_source_rgba(1, .90, .72, .42); c.set_line_width(1.5); c.stroke(); s.write_to_png(f'{D}/{m}/campo.png')
    s, c = tela(10, 10); c.arc(5, 5, 4.4, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 1); c.fill(); s.write_to_png(f'{D}/{m}/pallino.png')
