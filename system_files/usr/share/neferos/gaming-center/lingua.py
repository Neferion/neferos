"""Italiano e inglese, per il Gaming Center e per il Portale.

Nel codice le frasi sono scritte in italiano, con dico(). I file inglese.json, uno per programma, dicono come si dicono in
inglese: a sinistra l'italiano, a destra l'inglese, e i gruppi servono solo a chi li legge. Chi ha il sistema in un'altra
lingua vede l'inglese. Che non manchi niente lo controlla build_files/inglese.py a ogni costruzione.
"""

import json
import re
from pathlib import Path

from gi.repository import GLib

CARTELLA = Path(__file__).resolve().parent
ITALIANO = GLib.get_language_names()[0].startswith("it")


def _leggi():
    parole = {}
    for file in sorted(CARTELLA.parent.glob("*/inglese.json")):
        for gruppo in json.loads(file.read_text()).values():
            parole |= gruppo
    return parole


INGLESE = {} if ITALIANO else _leggi()


def dico(frase, *pezzi):
    """La frase nella lingua di questo PC. Quello che cambia sta al posto di {0}, {1} e così via, e segue la frase."""
    frase = INGLESE.get(frase, frase)
    return re.sub(r"\{(\d)\}", lambda buco: str(pezzi[int(buco[1])]), frase) if pezzi else frase


def ordinale(giorno):
    """Il giorno del mese: in italiano il primo è 1°."""
    return "1°" if ITALIANO and giorno == 1 else str(giorno)


def decimale(numero, cifre=1):
    """12,5 in italiano, 12.5 in inglese."""
    testo = f"{numero:.{cifre}f}"
    return testo.replace(".", ",") if ITALIANO else testo


def migliaia(numero):
    """400.400 in italiano, 400,400 in inglese."""
    testo = f"{numero:,}"
    return testo.replace(",", ".") if ITALIANO else testo
