"""Controlli sul Gaming Center, da usare durante la build.

  catalogo   ogni voce è completa e la sua icona esiste
  finestra   la finestra si apre, si gira tutte le sezioni, cerca e apre le schede dei giochi, senza errori (serve uno
             schermo, anche finto). La guida è quella piccola in guida-prova.json, così non dipende dalla rete
  rete       i programmi del catalogo si trovano ancora dove li cerca, GE-Proton, XLM, Claude e ChatGPT compresi, e la
             guida ai giochi pubblicata si legge tutta
"""

import concurrent.futures
import gzip
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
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
        if voce.tipo not in ("sistema", "flatpak", "lutris", "web", "steam", "appimage", "pacchetto", "ffxiv"):
            problemi.append(f"{voce.id}: tipo sconosciuto {voce.tipo}")
        if not (voce.nome and voce.testo and voce.rif):
            problemi.append(f"{voce.id}: manca il nome, la descrizione o il riferimento")
        if voce.tipo in ("lutris", "appimage") and voce.rif.count("|") != 1:
            problemi.append(f"{voce.id}: in rif servono due parti, vedi l'inizio del catalogo")
        if voce.tipo == "sistema" and not Path(f"/usr/share/applications/{voce.rif}.desktop").exists():
            problemi.append(f"{voce.id}: {voce.rif}.desktop non è nell'immagine")
        if voce.avvio and not Path(f"/usr/share/applications/{voce.avvio}.desktop").exists():
            problemi.append(f"{voce.id}: {voce.avvio}.desktop non è nell'immagine")
        if voce.remoto != "flathub" and voce.remoto not in catalogo.DEPOSITI:
            problemi.append(f"{voce.id}: deposito sconosciuto {voce.remoto}")
        if voce.icona.startswith("gc-"):
            trovata = (CARTELLA / f"icone/{voce.icona}.svg").exists()
        else:
            trovata = not voce.icona or any(Path("/usr/share/icons").glob(f"*/apps/*/{voce.icona}.*"))
        if not trovata:
            problemi.append(f"{voce.id}: manca l'icona {voce.icona}")
        if voce.tipo == "pacchetto":
            if voce.rif.count("|") != 2 or voce.rif.split()[0] not in ("deb", "rpm"):
                problemi.append(f"{voce.id}: rif non è fatto come dice l'inizio del catalogo")
            with tempfile.TemporaryDirectory() as prov:
                chiave = subprocess.run(["gpg", "--homedir", prov, "--show-keys", "--with-colons", CARTELLA / f"chiavi/{voce.id}.gpg"],
                                        capture_output=True, text=True)
            impronte = [riga.split(":")[9] for riga in chiave.stdout.splitlines() if riga.startswith("fpr")]
            if impronte != [catalogo.CHIAVI.get(voce.id)]:
                problemi.append(f"{voce.id}: la chiave non è quella attesa {impronte}")
    # Quello che serve per aprire i pacchetti: un giorno Bazzite potrebbe togliere qualcosa
    problemi += [f"manca {c}" for c in ("gpgv", "rpm2cpio", "cpio", "tar", "xz", "zstd", "head", "update-desktop-database") if not shutil.which(c)]
    for _nome, _titolo, simbolo, _testo, _gruppi in catalogo.SEZIONI:
        if not (CARTELLA / f"icone/{simbolo}.svg").exists():
            problemi.append(f"manca il simbolo {simbolo}")
    print(f"{len(voci)} voci")
    return problemi


def controlla_finestra():
    problemi = []

    def imprevisto(tipo, errore, dove):
        """Un errore dentro la finestra non la chiude, e la prova resterebbe ad aspettare."""
        problemi.append("".join(traceback.format_exception(tipo, errore, dove)))
        app.quit()

    sys.excepthook = imprevisto
    import finestra
    import guida
    from gi.repository import GLib

    guida.CACHE.mkdir(parents=True, exist_ok=True)
    guida.FILE.write_bytes(gzip.compress((Path(__file__).parent / "guida-prova.json").read_bytes()))
    guida.voto_di_oggi = lambda _numero: ("Oro", 1234)
    prova = guida.leggi()
    schede = [*prova.dati["steam"], *prova.dati["altri"], "1"]
    manca = set(guida.BREVI) - {prova.voce(chiave)["e"] for chiave in schede}
    if manca:
        problemi.append(f"in guida-prova.json manca un gioco per: {', '.join(manca)}")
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
        elif schede:
            if [f.get_child().voce.id for f in app.finestra.trovati] != ["battlenet"]:
                problemi.append("cercando World of Warcraft non esce Battle.net")
            if [f.get_child().chiave for f in app.finestra.trovati_giochi] != ["world of warcraft"]:
                problemi.append("cercando World of Warcraft non esce la sua guida")
            while schede:
                app.finestra.mostra_gioco(schede.pop())
            return True
        app.quit()
        return False

    GLib.timeout_add(700, avanti)
    app.run([])
    return problemi


def controlla_rete():
    # I loghi scaricati per prova non devono restare nell'immagine
    with tempfile.TemporaryDirectory() as prov:
        os.environ["XDG_CACHE_HOME"] = prov
        return controlla_negozi() + controlla_proton() + controlla_assistenti() + controlla_guida()


def controlla_negozi():
    indirizzi = {}
    for voce in catalogo.tutte():
        if voce.tipo == "flatpak" and voce.remoto == "flathub":
            indirizzi[voce.id] = f"https://flathub.org/api/v2/appstream/{voce.rif}"
        elif voce.tipo == "lutris":
            indirizzi[voce.id] = f"https://lutris.net/api/installers/{voce.rif.split('|')[0]}"
        elif voce.tipo == "appimage":
            indirizzi[voce.id] = voce.rif.split("|")[0]
    indirizzi |= {f"{v.id} nel browser": v.browser for v in catalogo.tutte() if v.browser}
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


def controlla_assistenti():
    """I pacchetti si cercano come fa il programma, con firme e impronte, senza scaricarli. Dei loghi basta che ce ne sia uno."""
    import sistema

    problemi = []
    for voce in catalogo.tutte():
        try:
            if voce.tipo == "pacchetto":
                versione, indirizzo, _impronta, peso, _aperto = sistema.ultimo_pacchetto(voce)
                richiesta = urllib.request.Request(indirizzo, method="HEAD", headers={"User-Agent": "NeferOS"})
                with urllib.request.urlopen(richiesta, timeout=30) as risposta:
                    if int(risposta.headers["Content-Length"]) != peso:
                        problemi.append(f"{voce.nome}: il pacchetto non pesa quanto dice l'elenco")
                print(f"{voce.nome} {versione}")
        except sistema.Problema as errore:
            problemi.append(f"{voce.nome}: {errore}")
        except OSError as errore:
            print(f"{voce.nome}: non controllato, {errore}")
        if voce.logo and not sistema.logo_ufficiale(voce):
            print(f"{voce.nome}: logo non trovato")
    return problemi


def controlla_guida():
    """La guida che scaricano i PC, letta per intero come la leggono loro, e i file per Final Fantasy XIV."""
    import ffxiv
    import guida

    problemi = []
    letta = guida.leggi()
    if letta:
        for dove in ("steam", "altri"):
            for chiave, voce in letta.dati[dove].items():
                for marca in ("nvidia", "amd", ""):
                    guida.consiglio(voce, letta, marca)
                    guida.avviso(voce, letta, marca)
        problemi += [f"guida: {voce['t']} consiglia {i}, che non è in catalogo" for dove in ("steam", "altri")
                     for voce in letta.dati[dove].values() for i in voce.get("voci", ()) if i not in catalogo.VOCI]
        print(f"guida del {letta.dati['fatta']}: {len(letta.nomi)} giochi")
    else:
        print("guida ai giochi: non scaricata")
    for indirizzo in (ffxiv.GPOSINGWAY, ffxiv.COMPILATORE[0], ffxiv.RESHADE.format(ffxiv._versione_di_reshade())):
        try:
            richiesta = urllib.request.Request(indirizzo, method="HEAD", headers={"User-Agent": "NeferOS"})
            urllib.request.urlopen(richiesta, timeout=30).close()
        except urllib.error.HTTPError as errore:
            problemi.append(f"Final Fantasy XIV: {errore.code} da {indirizzo}")
        except OSError as errore:
            print(f"{indirizzo}: non controllato, {errore}")
    return problemi


def controlla_proton():
    """Cerca l'ultimo GE-Proton come fa il programma, senza scaricarlo: i nomi dei file sono già cambiati una volta."""
    import sistema

    def esiste(indirizzo):
        richiesta = urllib.request.Request(indirizzo, method="HEAD", headers={"User-Agent": "NeferOS"})
        urllib.request.urlopen(richiesta, timeout=30).close()

    problemi = []
    for nome in ("GE-Proton", "XLM"):
        try:
            if nome == "XLM":
                esiste(sistema.XLM)
                continue
            versione, archivio, impronta = sistema.ultimo_ge()
            esiste(archivio)
            if len(sistema._scarica(impronta).split()[0]) != 128:
                problemi.append(f"GE-Proton: l'impronta di {versione} non è SHA-512")
            print(f"ultimo Proton: {versione}")
        except sistema.Problema as errore:
            problemi.append(f"GE-Proton: {errore}")
        except urllib.error.HTTPError as errore:
            if errore.code == 404:
                problemi.append(f"{nome}: non c'è più {errore.url}")
            else:
                print(f"{nome}: non controllato, GitHub ha risposto {errore.code}")
        except OSError as errore:
            print(f"{nome}: non controllato, {errore}")
    return problemi


problemi = {"catalogo": controlla_catalogo, "finestra": controlla_finestra, "rete": controlla_rete}[sys.argv[1]]()
print("\n".join(problemi))
sys.exit(bool(problemi))
