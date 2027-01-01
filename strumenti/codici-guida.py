#!/usr/bin/env python3
"""Disegna i codici QR che l'installatore mostra alla fine: la schermata blu, spiegata da neferos.org sul telefono.

    python3 strumenti/codici-guida.py

Serve segno (pip install segno). Restano nelle ISO gia' scaricate: le pagine a cui portano non vanno spostate."""
from pathlib import Path

import segno

DOVE = Path(__file__).resolve().parents[1] / "iso/live/shared/usr/share/cockpit/anaconda-webui"
for nome, pagina in {"neferos-guida.svg": "guida/#la-schermata-blu", "neferos-guida-en.svg": "en/guide/#the-blue-screen"}.items():
    segno.make(f"https://neferos.org/{pagina}", error="m", boost_error=False).save(DOVE / nome, border=3, dark="#0b1024", light="#fff", xmldecl=False, omitsize=True)
