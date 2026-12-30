#!/usr/bin/env python3
"""Controlla README e guida: ogni collegamento e ogni foto che stanno in questo repository devono esistere, e le pagine in inglese
devono avere le stesse sezioni, tabelle, elenchi, comandi e indirizzi di quelle in italiano.

    python3 strumenti/documenti.py            tutto quello che si può vedere da qui
    python3 strumenti/documenti.py --rete     prova anche ad aprire i siti citati
"""
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
COPPIE = {"README.md": "README.en.md", "docs/README.md": "docs/en/README.md", "docs/iso.md": "docs/en/install.md", "docs/gnome.md": "docs/en/gnome.md",
          "docs/macchina-virtuale.md": "docs/en/virtual-machine.md", "docs/progetto.md": "docs/en/project.md", "docs/novita.md": "docs/en/changelog.md"}
# Come si dicono in inglese le parole che stanno dentro ai comandi
PAROLE = {"neferos-aspetto": "neferos-look", "neferos-avvio": "neferos-startup", "neferos-rapporto": "neferos-report", "stato": "status", "spento": "off",
          "escludi": "exclude", "includi": "include", "leggero": "light", "completo": "full", "giorno": "day", "notte": "night", "iniziale": "initial",
          "NUMERO": "NUMBER", "NOME": "NAME", "comando": "command", "Maiusc": "Shift", "Spazio": "Space", "Stamp": "Print Screen"}
problemi = []


def ancora(titolo):
    """Il nome che GitHub dà a un titolo."""
    titolo = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", titolo).strip().lower()
    return re.sub(r"[^\w\- ]", "", titolo).replace(" ", "-")


def senza_codice(testo):
    return re.sub(r"^ *```.*?^ *```", "", testo, flags=re.S | re.M)


def titoli(testo):
    return re.findall(r"^(#+) (.+)$", senza_codice(testo), re.M)


def codice(testo):
    """I comandi e i nomi scritti come codice, uno per uno."""
    blocchi = [riga.strip() for blocco in re.findall(r"^ *```\w*\n(.*?)^ *```", testo, re.S | re.M) for riga in blocco.splitlines()]
    return blocchi + re.findall(r"`([^`\n]+)`", senza_codice(testo))


def in_inglese(pezzo):
    return re.sub(r"[\w-]+", lambda p: PAROLE.get(p[0], p[0]), pezzo)


pagine = {nome: (RADICE / nome).read_text() for coppia in COPPIE.items() for nome in coppia}
siti = set()
for nome, testo in pagine.items():
    for dove in re.findall(r"\]\(([^)\s]+)\)", testo):
        if dove.startswith("http"):
            siti.add(dove.split("#")[0])
            continue
        file, _, punto = dove.partition("#")
        meta = (RADICE / nome).parent.joinpath(file).resolve() if file else RADICE / nome
        if not meta.exists():
            problemi.append(f"{nome}: {dove} non c'è")
        elif punto and punto not in [ancora(t) for _, t in titoli(meta.read_text())]:
            problemi.append(f"{nome}: nella pagina {meta.name} manca il punto #{punto}")

for italiana, inglese in COPPIE.items():
    una, altra = pagine[italiana], pagine[inglese]
    if [livello for livello, _ in titoli(una)] != [livello for livello, _ in titoli(altra)]:
        problemi.append(f"{inglese}: le sezioni non sono quelle di {italiana}")
    for cosa, forma in (("righe di tabella", r"^\|"), ("voci di elenco", r"^ *(?:- |\d+\. )"), ("foto", r"^!\["), ("parti che si aprono", r"^<details>")):
        quante = [len(re.findall(forma, senza_codice(t), re.M)) for t in (una, altra)]
        if quante[0] != quante[1]:
            problemi.append(f"{inglese}: {quante[1]} {cosa}, in italiano sono {quante[0]}")
    for cosa, qui, la in (("codice", Counter(map(in_inglese, codice(una))), Counter(codice(altra))),
                          ("indirizzi", Counter(re.findall(r"\((https?://[^)]+)\)", una)), Counter(re.findall(r"\((https?://[^)]+)\)", altra.replace("neferos.org/en/guide/", "neferos.org/guida/").replace("neferos.org/en/download/", "neferos.org/scarica/").replace("https://neferos.org/en/", "https://neferos.org/")))),
                          # Le istruzioni nascoste per la guida sul sito: vedi sito/guida.py
                          ("istruzioni per il sito", Counter(re.findall(r"<!-- (\w+: ?[a-z ]*|passo) ?", una)), Counter(re.findall(r"<!-- (\w+: ?[a-z ]*|passo) ?", altra)))):
        if qui != la:
            problemi.append(f"{inglese}, {cosa}: manca {sorted((qui - la).elements())}, in più {sorted((la - qui).elements())}")
    if Counter(Path(f).name for f in re.findall(r"^!\[[^\]]*\]\(([^)]+)\)", una, re.M)) != Counter(Path(f).name for f in re.findall(r"^!\[[^\]]*\]\(([^)]+)\)", altra, re.M)):
        problemi.append(f"{inglese}: le foto non sono le stesse di {italiana}")

versione = (RADICE / "system_files/usr/share/neferos/versione").read_text().strip()
problemi += [f"{nome}: non dice che siamo alla {versione}" for nome in ("README.md", "README.en.md") if f" {versione}.**" not in pagine[nome]]
problemi += [f"{nome}: la prima versione non è la {versione}" for nome in ("docs/novita.md", "docs/en/changelog.md") if titoli(pagine[nome])[1] != ("##", versione)]

if "--rete" in sys.argv:
    for sito in sorted(siti):
        esito = subprocess.run(["curl", "-sSL", "-m", "20", "-o", "/dev/null", "-w", "%{http_code}", "-A", "Mozilla/5.0", sito], capture_output=True, text=True).stdout
        print(esito, sito)

print("\n".join(problemi) or f"{len(pagine)} pagine a posto, {len(siti)} siti citati")
raise SystemExit(bool(problemi))
