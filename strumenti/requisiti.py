"""Scrive sito/requisiti.txt: i pacchetti con cui si costruisce il sito, con versione e impronta, presi da PyPI.

Chi costruisce il sito può anche pubblicarlo: con le impronte pip prende proprio quei file, e si ferma se qualcuno li ha cambiati.

  python3 strumenti/requisiti.py      mette le ultime versioni. Poi si riprova il sito prima di tenerle
"""

import json
import urllib.request
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "sito/requisiti.txt"

righe = ["# Scritto da strumenti/requisiti.py"]
for nome in ("pillow", "markdown-it-py", "mdurl"):  # mdurl serve a markdown-it-py
    with urllib.request.urlopen(f"https://pypi.org/pypi/{nome}/json", timeout=30) as risposta:
        dati = json.load(risposta)
    pacchetti = [f for f in dati["urls"] if f["packagetype"] == "bdist_wheel" and ("none-any" in f["filename"] or ("manylinux" in f["filename"] and "x86_64" in f["filename"]))]
    righe.append(f"{nome}=={dati['info']['version']} " + " ".join(f"\\\n    --hash=sha256:{f['digests']['sha256']}" for f in pacchetti))
FILE.write_text("\n".join(righe) + "\n")
