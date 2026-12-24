"""Controlli sul Gaming Center, da usare durante la build.

  catalogo   ogni voce è completa e la sua icona esiste
  finestra   la finestra si apre, si gira tutte le sezioni e cerca, senza errori (serve uno schermo, anche finto)
  rete       i programmi del catalogo si trovano ancora nei loro negozi
"""

import concurrent.futures
import sys
import urllib.error
import urllib.request
from pathlib import Path

CARTELLA = Path("/usr/share/neferos/gaming-center")
sys.path.insert(0, str(CARTELLA))

import catalogo  # noqa: E402


def controlla_catalogo():
    problemi = []
    voci = list(catalogo.tutte())
    if len({v.id for v in voci}) != len(voci):
        problemi.append("due voci hanno lo stesso id")
    problemi += [f"consigliata ma non in catalogo: {i}" for i in catalogo.CONSIGLIATI if i not in catalogo.VOCI]
    for voce in voci:
        if voce.tipo not in ("sistema", "flatpak", "lutris", "web", "steam"):
            problemi.append(f"{voce.id}: tipo sconosciuto {voce.tipo}")
        if not (voce.nome and voce.testo and voce.rif):
            problemi.append(f"{voce.id}: manca il nome, la descrizione o il riferimento")
        if voce.tipo == "lutris" and voce.rif.count("|") != 1:
            problemi.append(f"{voce.id}: per Lutris servono installazione e gioco")
        if voce.tipo == "sistema" and not Path(f"/usr/share/applications/{voce.rif}.desktop").exists():
            problemi.append(f"{voce.id}: {voce.rif}.desktop non è nell'immagine")
        if voce.remoto != "flathub" and voce.remoto not in catalogo.DEPOSITI:
            problemi.append(f"{voce.id}: deposito sconosciuto {voce.remoto}")
        if voce.icona.startswith("gc-"):
            trovata = (CARTELLA / f"icone/{voce.icona}.svg").exists()
        else:
            trovata = not voce.icona or any(Path("/usr/share/icons").glob(f"*/apps/*/{voce.icona}.*"))
        if not trovata:
            problemi.append(f"{voce.id}: manca l'icona {voce.icona}")
    for _nome, _titolo, simbolo, _testo, _gruppi in catalogo.SEZIONI:
        if not (CARTELLA / f"icone/{simbolo}.svg").exists():
            problemi.append(f"manca il simbolo {simbolo}")
    print(f"{len(voci)} voci")
    return problemi


def controlla_finestra():
    problemi = []
    sys.excepthook = lambda tipo, errore, _dove: problemi.append(f"{tipo.__name__}: {errore}")
    import finestra
    from gi.repository import GLib

    app = finestra.App()
    passi = ["inizio", *(s[0] for s in catalogo.SEZIONI)]

    def avanti():
        if not app.finestra:
            problemi.append("la finestra non si è aperta")
        elif passi:
            app.finestra.vai(passi.pop(0))
            return True
        elif not app.finestra.cerca.get_text():
            app.finestra.cerca.set_text("world of warcraft")
            return True
        elif [f.get_child().voce.id for f in app.finestra.trovati] != ["battlenet"]:
            problemi.append("cercando World of Warcraft non esce Battle.net")
        app.quit()
        return False

    GLib.timeout_add(700, avanti)
    app.run([])
    return problemi


def controlla_rete():
    indirizzi = {}
    for voce in catalogo.tutte():
        if voce.tipo == "flatpak" and voce.remoto == "flathub":
            indirizzi[voce.id] = f"https://flathub.org/api/v2/appstream/{voce.rif}"
        elif voce.tipo == "lutris":
            indirizzi[voce.id] = f"https://lutris.net/api/installers/{voce.rif.split('|')[0]}"
    indirizzi |= {nome: indirizzo for nome, indirizzo in catalogo.DEPOSITI.items()}
    indirizzi[catalogo.BROWSER[0]] = f"https://flathub.org/api/v2/appstream/{catalogo.BROWSER[0]}"

    def guarda(coppia):
        nome, indirizzo = coppia
        try:
            richiesta = urllib.request.Request(indirizzo, headers={"User-Agent": "NeferOS"})
            with urllib.request.urlopen(richiesta, timeout=30) as risposta:
                corpo = risposta.read()
        except urllib.error.HTTPError as errore:
            return f"{nome}: non c'è più ({errore.code}) {indirizzo}" if errore.code == 404 else None
        except OSError:
            return None  # la rete della build ha avuto un problema: non è colpa del catalogo
        if "lutris.net" in indirizzo and b'"count": 0' in corpo.replace(b'"count":0', b'"count": 0'):
            return f"{nome}: Lutris non ha più questa installazione"
        return None

    with concurrent.futures.ThreadPoolExecutor(8) as squadra:
        return [p for p in squadra.map(guarda, indirizzi.items()) if p]


problemi = {"catalogo": controlla_catalogo, "finestra": controlla_finestra, "rete": controlla_rete}[sys.argv[1]]()
print("\n".join(problemi))
sys.exit(bool(problemi))
