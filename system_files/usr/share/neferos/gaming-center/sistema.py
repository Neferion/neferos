"""Il lavoro vero del Gaming Center: installare, togliere, avviare e guardare com'è messo il PC.

Qui non c'è interfaccia. Le funzioni che durano girano in un thread a parte (vedi Operaio) e
ricevono un Compito, con cui dicono a che punto sono e controllano se la persona ha annullato.
"""

import base64
import contextlib
import fcntl
import functools
import gzip
import hashlib
import html
import http.client
import io
import json
import lzma
import os
import queue
import re
import shutil
import sqlite3
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from compression import zstd
from datetime import datetime
from pathlib import Path

import gi

gi.require_version("Flatpak", "1.0")
from gi.repository import Flatpak, Gio, GLib  # noqa: E402

import steam  # noqa: E402
from catalogo import BROWSER, DEPOSITI, FLATHUB, VOCI  # noqa: E402
from lingua import decimale, dico  # noqa: E402
from prepara import GE as NOSTRO_GE  # noqa: E402
from steam import Problema  # noqa: E402

CASA = Path.home()
CONFIG = Path(GLib.get_user_config_dir())
DATI = Path(GLib.get_user_data_dir())
CACHE = Path(GLib.get_user_cache_dir()) / "neferos-gaming-center"
CARTELLA = Path(__file__).resolve().parent
PROTON_DI_STEAM = DATI / "Steam/compatibilitytools.d"
PNG = b"\x89PNG"
PROVE = 4  # quante volte si riprende un'installazione, se qualcun altro le toglie i pezzi
PEZZO_SPARITO = re.compile(r"(file|content) object|not installed|no such file|opendir", re.I)
VERSIONE_GE = ".neferos"  # il file, dentro la sua cartella, in cui scriviamo quale versione è
GE = "https://api.github.com/repos/GloriousEggroll/proton-ge-custom/releases?per_page=10"
# Chi apre i servizi messi nel menu, e dove sono i nostri disegni. Il Portale, che usa questo modulo, ci mette i suoi
APRE, ICONE = "neferos-gaming-center", [CARTELLA]
# Un programma che parte subito, e che nessuno firma: una versione precisa, con la sua impronta. Quando ne esce una nuova lo dice la costruzione
XLM = ("https://github.com/Blooym/xlm/releases/download/v0.4.0/xlm-x86_64-unknown-linux-gnu",
       "b839f633b5ae4cea65346e51a0d89d5c2cf6e93e3fc1f46de75d3e3081628691")


class Annullato(Exception):
    pass


# --- Lavori in corso ---------------------------------------------------------------------------


class Compito:
    """Un lavoro lungo: chi lo fa chiama avanti(), chi guarda riceve ogni cambiamento."""

    def __init__(self, voce, titolo, lavoro, quando_cambia):
        self.voce, self.titolo, self.lavoro = voce, titolo, lavoro
        self.quando_cambia = quando_cambia
        self.annulla = Gio.Cancellable()
        self.stato = "coda"     # coda, lavoro, fatto, errore, annullato
        self.frazione = None    # da 0 a 1; None = non si sa
        self.testo = dico("In coda")
        self.errore = ""
        self.tecnico = ""

    def avanti(self, frazione=None, testo=None):
        self.controlla()
        GLib.idle_add(self._cambia, "lavoro", frazione, testo)

    def controlla(self):
        if self.annulla.is_cancelled():
            raise Annullato

    def _cambia(self, stato, frazione=None, testo=None):
        self.stato, self.frazione = stato, frazione
        if testo is not None:
            self.testo = testo
        self.quando_cambia(self)
        return GLib.SOURCE_REMOVE


class Operaio:
    """Una cosa alla volta e in un thread a parte, così la finestra non si blocca mai."""

    def __init__(self):
        self.coda = queue.Queue()
        threading.Thread(target=self._giro, daemon=True).start()

    def aggiungi(self, compito):
        self.coda.put(compito)

    def _giro(self):
        while True:
            compito = self.coda.get()
            try:
                compito.avanti(None, dico("Preparo"))
                compito.lavoro(compito)
                fine = "fatto"
            except Annullato:
                fine = "annullato"
            except Exception as errore:  # il thread non deve mai fermarsi
                fine = "annullato" if compito.annulla.is_cancelled() else "errore"
                compito.errore, compito.tecnico = in_parole_semplici(errore)
            GLib.idle_add(compito._cambia, fine)


def in_parole_semplici(errore):
    """Da un errore qualsiasi a (cosa dire alla persona, dettaglio tecnico)."""
    tecnico = getattr(errore, "message", None) or str(errore) or type(errore).__name__
    if isinstance(errore, Problema):
        return str(errore), ""
    if isinstance(errore, subprocess.TimeoutExpired):
        return dico("Ci ha messo troppo e mi sono fermato. Riprova."), tecnico
    if isinstance(errore, GLib.Error):
        if errore.matches(Flatpak.Error.quark(), Flatpak.Error.OUT_OF_SPACE) or errore.matches(
            Gio.io_error_quark(), Gio.IOErrorEnum.NO_SPACE
        ) or "min-free-space" in tecnico:
            return dico("Lo spazio sul disco non basta. Libera qualche GB e riprova."), tecnico
        if errore.matches(Flatpak.Error.quark(), Flatpak.Error.PERMISSION_DENIED) or re.search(
            r"not allowed for user|not authorized|dismissed", tecnico, re.I
        ):
            return dico("Serve il permesso di un amministratore, e non è arrivato."), tecnico
        if errore.matches(Flatpak.Error.quark(), Flatpak.Error.REMOTE_NOT_FOUND):
            return dico("Flathub non è ancora pronto su questo PC. Riprova fra qualche minuto."), tecnico
        # Certi programmi Flathub non può copiarli, e li fa scaricare dal sito di chi li fa: se lì la versione cambia, il file non c'è più
        if re.search(r"downloading .*status 4(04|10)", tecnico, re.I):
            return dico("Chi fa questo programma ha appena cambiato versione, e su Flathub c'è ancora quella vecchia. Riprova fra qualche giorno."), tecnico
        # Senza rete Flatpak non dice "manca la rete": dice che il programma non esiste
        if errore.matches(Flatpak.Error.quark(), Flatpak.Error.REF_NOT_FOUND) and _flathub_risponde():
            return dico("Questo programma non è più disponibile nel suo store."), tecnico
    if isinstance(errore, OSError) and getattr(errore, "errno", None) == 28:
        return dico("Lo spazio sul disco non basta. Libera qualche GB e riprova."), tecnico
    if isinstance(errore, (urllib.error.URLError, TimeoutError, ConnectionError)) or re.search(
        r"resolve host|name resolution|could(n't| not) (resolve|connect)|network|timed? ?out|connection|dial tcp|curl|unable to load summary|no such ref",
        tecnico, re.I,
    ):
        return dico("Non riesco a scaricare. Controlla la connessione e riprova."), tecnico
    return dico("Qualcosa non ha funzionato."), tecnico


def _flathub_risponde():
    try:
        return bool(_scarica("https://dl.flathub.org/repo/flathub.flatpakrepo", 8))
    except (OSError, ValueError):
        return False


# --- Flatpak -----------------------------------------------------------------------------------


def _impianti():
    impianti = []
    for nome, apri in (("sistema", Flatpak.Installation.new_system), ("utente", Flatpak.Installation.new_user)):
        try:
            impianti.append((nome, apri(None)))
        except GLib.Error:
            pass  # la cartella dell'utente può non esserci ancora
    return impianti


def flatpak_installati():
    """{identificativo: "sistema" o "utente"}"""
    trovati = {}
    for nome, impianto in _impianti():
        try:
            for app in impianto.list_installed_refs_by_kind(Flatpak.RefKind.APP, None):
                trovati.setdefault(app.get_name(), nome)
        except GLib.Error:
            pass
    return trovati


def _pezzi():
    """Tutto quello che Flatpak ha su questo PC, come "runtime/org.kde.Platform/x86_64/6.10"."""
    pezzi = set()
    for _nome, impianto in _impianti():
        with contextlib.suppress(GLib.Error):
            pezzi |= {pezzo.format_ref() for pezzo in impianto.list_installed_refs(None)}
    return pezzi


def _esegui(compito, transazione, verbo, messi=None, saltati=None):
    """Porta a termine una transazione di Flatpak mostrando un avanzamento unico per tutti i pezzi. In "messi" scrive quelli
    che ha installato, con il loro deposito, anche se poi si ferma, e in "saltati" quelli in più che non sono arrivati."""
    pesi, necessari, stato = {}, set(), {"fatti": 0, "totale": 1, "massimo": 0}

    def pronta(tr):
        for operazione in tr.get_operations():
            rif = operazione.get_ref()
            pesi[rif] = max(operazione.get_download_size(), 1)
            if rif.startswith("app/"):
                necessari.add(rif)
                try:
                    necessari.add("runtime/" + operazione.get_metadata().get_string("Application", "runtime"))
                except GLib.Error:
                    pass
        stato["totale"] = max(sum(pesi.values()), 1)
        return True

    def nuova(_tr, operazione, avanzamento):
        peso = pesi.get(operazione.get_ref(), 1)

        def cambia(a):
            frazione = min((stato["fatti"] + peso * a.get_progress() / 100) / stato["totale"], 1)
            frazione = stato["massimo"] = max(frazione, stato["massimo"])  # la barra non torna mai indietro
            GLib.idle_add(compito._cambia, "lavoro", frazione, f"{verbo} {round(frazione * 100)}%")

        avanzamento.set_update_frequency(200)
        avanzamento.connect("changed", cambia)
        cambia(avanzamento)

    def finita(_tr, operazione, _commit, _esito):
        stato["fatti"] += pesi.get(operazione.get_ref(), 1)
        if messi is not None and operazione.get_operation_type() == Flatpak.TransactionOperationType.INSTALL:
            messi[operazione.get_ref()] = operazione.get_remote()

    def errore(_tr, operazione, _errore, _dettagli):
        # Se manca un pezzo in più, come una traduzione, si va avanti: il programma funziona lo stesso
        if operazione.get_ref() in necessari or compito.annulla.is_cancelled():
            return False
        if saltati is not None and operazione.get_operation_type() == Flatpak.TransactionOperationType.INSTALL:
            saltati[operazione.get_ref()] = operazione.get_remote()
        return True

    transazione.connect("ready", pronta)
    transazione.connect("new-operation", nuova)
    transazione.connect("operation-done", finita)
    transazione.connect("operation-error", errore)
    transazione.run(compito.annulla)


def _aggiungi_deposito(impianto, nome, file, compito):
    """Il deposito di un produttore, dal suo file .flatpakrepo: indirizzo e chiave di firma."""
    impianto.add_remote(Flatpak.Remote.new_from_file(nome, GLib.Bytes.new(file)), True, compito.annulla)
    _controlla_le_firme(impianto)


def _controlla_le_firme(impianto):
    """Da sola la libreria controlla la firma dei programmi ma non quella dell'elenco. Il comando di flatpak tutte e due, e qui si fa come lui: anche
    per i depositi aggiunti dal Gaming Center prima del 2027."""
    scritto = (Path(impianto.get_path().get_path()) / "repo/config").read_text(encoding="utf-8")
    for deposito in impianto.list_remotes(None):
        nome = deposito.get_name()
        if nome in ("flathub", *DEPOSITI) and not re.search(rf'^\[remote "{re.escape(nome)}"\]\n(?:[^\[].*\n)*?gpg-verify-summary=', scritto, re.M):
            deposito.set_gpg_verify(True)
            impianto.modify_remote(deposito, None)


def installa_flatpak(compito, app, remoto="flathub", ramo="stable"):
    if app in flatpak_installati():
        return
    if remoto == "flathub":
        impianto = Flatpak.Installation.new_system(compito.annulla)
    else:
        # Il produttore ha un deposito suo: si mette nella cartella della persona, che non chiede
        # la password. I componenti comuni arrivano comunque da Flathub.
        impianto = Flatpak.Installation.new_user(compito.annulla)
        compito.avanti(None, dico("Aggiungo il deposito del produttore"))
        _aggiungi_deposito(impianto, "flathub", Path("/etc/flatpak/remotes.d/flathub.flatpakrepo").read_bytes(), compito)
        _aggiungi_deposito(impianto, remoto, _scarica(DEPOSITI[remoto]), compito)
    # Una volta al giorno il sistema si aggiorna, e toglie i pezzi che nessun programma usa: anche quelli appena scaricati qui, se il
    # programma non è ancora arrivato. Allora si guarda che cosa manca e lo si rimette.
    messi, saltati = {f"app/{app}/{Flatpak.get_default_arch()}/{ramo}": remoto}, {}
    for prova in range(PROVE):
        presenti = _pezzi()
        mancano = {pezzo: deposito for pezzo, deposito in messi.items() if pezzo not in presenti}
        solo_in_piu = not mancano
        # I pezzi in più, come i decodificatori video, si riprovano una volta: se no arrivano solo con l'aggiornamento di domani
        mancano |= {pezzo: deposito for pezzo, deposito in saltati.items() if pezzo not in presenti}
        saltati = {}
        if not mancano:
            break
        transazione = Flatpak.Transaction.new_for_installation(impianto, compito.annulla)
        transazione.add_default_dependency_sources()
        for pezzo, deposito in mancano.items():
            transazione.add_install(deposito, pezzo, None)
        try:
            _esegui(compito, transazione, dico("Scarico"), messi, None if solo_in_piu else saltati)
        except GLib.Error as errore:
            if solo_in_piu and not compito.annulla.is_cancelled():
                break  # il programma c'è, e funziona
            if compito.annulla.is_cancelled() or prova == PROVE - 1 or not PEZZO_SPARITO.search(errore.message):
                raise
            time.sleep(5)


def togli_flatpak(compito, app):
    for _nome, impianto in _impianti():
        for rif in impianto.list_installed_refs_by_kind(Flatpak.RefKind.APP, compito.annulla):
            if rif.get_name() == app:
                transazione = Flatpak.Transaction.new_for_installation(impianto, compito.annulla)
                transazione.add_uninstall(rif.format_ref())
                _esegui(compito, transazione, dico("Tolgo"))


# --- Lutris ------------------------------------------------------------------------------------


def lutris_installati():
    """I giochi che Lutris ha finito di installare. Il suo archivio si legge soltanto."""
    archivio = DATI / "lutris/pga.db"
    if not archivio.exists():
        return set()
    try:
        with sqlite3.connect(f"file:{archivio}?mode=ro", uri=True, timeout=1) as db:
            return {riga[0] for riga in db.execute("SELECT slug FROM games WHERE installed = 1")}
    except sqlite3.Error:
        return set()


# --- Servizi nel browser -----------------------------------------------------------------------


def _voce_web(voce):
    return DATI / f"applications/neferos-cloud-{voce.id}.desktop"


def _logo_nel_menu(voce):
    return DATI / f"neferos/loghi/{voce.id}.png"


def browser_adatto(installati=None):
    installati = flatpak_installati() if installati is None else installati
    return next((b for b in BROWSER if b in installati), None)


def prepara_browser(compito):
    browser = browser_adatto()
    if not browser:
        browser = BROWSER[0]
        installa_flatpak(compito, browser)
    # Senza questo permesso il browser non vede i controller
    subprocess.run(["flatpak", "override", "--user", "--filesystem=/run/udev:ro", browser], check=True, capture_output=True)
    return browser


def installa_web(compito, voce):
    """Prepara il browser e mette il servizio nel menu, con la sua icona. Vale anche per i programmi che hanno un servizio gemello."""
    browser = prepara_browser(compito)
    indirizzo = urllib.parse.urlsplit(voce.browser or voce.rif)
    # È il nome che il browser dà alla finestra: serve a mostrare nel dock l'icona del servizio e non la sua
    marca = {"com.microsoft.Edge": "msedge", "com.brave.Browser": "brave"}.get(browser, "chrome")
    classe = f"{marca}-{indirizzo.netloc}_{indirizzo.path.replace('/', '_')}-Default"
    # Un disegno nostro, oppure il nome di un'icona del tema
    icona = next((file for c in ICONE for tipo in ("png", "svg") if (file := c / f"icone/{voce.icona}.{tipo}").exists()), voce.icona)
    if voce.logo and (logo := logo_ufficiale(voce)):
        icona = _logo_nel_menu(voce)
        icona.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(logo, icona)
    file = _voce_web(voce)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(
        "[Desktop Entry]\nType=Application\n"
        f"Name={voce.nome}{dico(' nel browser') if voce.browser else ''}\nComment={voce.testo}\n"
        f"Exec={APRE} --browser {voce.id}\n"
        f"Icon={icona}\n"
        f"Categories={voce.menu};\nStartupWMClass={classe}\n"
    )


def togli_web(voce):
    _voce_web(voce).unlink(missing_ok=True)
    _logo_nel_menu(voce).unlink(missing_ok=True)


def avvia_web(voce):
    browser = browser_adatto()
    if not browser:
        raise Problema(dico("Per {0} serve un browser come Chrome, e non c'è più. Installa di nuovo {1} da qui.", voce.nome, voce.nome))
    subprocess.Popen(["flatpak", "run", browser, "--no-first-run", f"--app={voce.browser or voce.rif}"], start_new_session=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# --- Proton e strumenti di Steam ---------------------------------------------------------------


def _scarica(indirizzo, tempo=30):
    richiesta = urllib.request.Request(indirizzo, headers={"User-Agent": "NeferOS-Gaming-Center"})
    with urllib.request.urlopen(richiesta, timeout=tempo) as risposta:
        return risposta.read()


def _scarica_file(compito, indirizzo, file, verbo=dico("Scarico"), impronta="sha512"):
    richiesta = urllib.request.Request(indirizzo, headers={"User-Agent": "NeferOS-Gaming-Center"})
    impronta = hashlib.new(impronta)
    with urllib.request.urlopen(richiesta, timeout=30) as risposta, open(file, "wb") as uscita:
        totale, fatti, ultimo = int(risposta.headers.get("Content-Length") or 0), 0, -1
        while pezzo := risposta.read(1 << 18):
            uscita.write(pezzo)
            impronta.update(pezzo)
            fatti += len(pezzo)
            percento = fatti * 100 // totale if totale else 0
            if percento != ultimo:
                ultimo = percento
                compito.avanti(fatti / totale if totale else None, f"{verbo} {percento}%" if totale else verbo)
            compito.controlla()
    return impronta.hexdigest()


def scarica_lui(compito, cosa, file, verbo=dico("Scarico")):
    """cosa è (indirizzo, impronta SHA-256): se arriva qualcos'altro non si usa."""
    if _scarica_file(compito, cosa[0], file, verbo, "sha256") != cosa[1]:
        raise Problema(ROVINATO)


def _versioni_ge():
    """Le ultime pubblicate, dalla più nuova: (quando, nome, indirizzo dell'archivio, indirizzo dell'impronta)."""
    for versione in json.loads(_scarica(GE)):
        file = {f["name"]: f["browser_download_url"] for f in versione["assets"]}
        # I nomi sono cambiati nel tempo: con o senza "-x86_64". Mai la versione per processori ARM.
        archivio = next((n for n in file if n.endswith("-x86_64.tar.gz")), None) or next(
            (n for n in file if n.endswith(".tar.gz") and "aarch64" not in n and "arm64" not in n), None)
        nome = archivio and archivio.removesuffix(".tar.gz")
        if archivio and f"{nome}.sha512sum" in file and not versione["draft"] and not versione["prerelease"]:
            yield datetime.fromisoformat(versione["published_at"]).timestamp(), nome, file[archivio], file[f"{nome}.sha512sum"]


def ultimo_ge(adesso=None):
    """(nome, indirizzo dell'archivio, indirizzo dell'impronta) di quella da installare: l'ultima uscita da almeno due giorni, perché una con un
    guaio di solito viene ritirata prima. Ma se ce n'è già una più nuova, adesso, resta lei."""
    versioni = list(_versioni_ge())
    if not versioni:
        raise Problema(dico("Nessuna delle ultime versioni di GE-Proton ha un archivio per questo PC. Riprova domani."))
    scelta = next((v for v in versioni if time.time() - v[0] >= 2 * 86400), versioni[0])
    return next((v for v in versioni[:versioni.index(scelta)] if v[1] == adesso), scelta)[1:]


def versione_ge():
    """La versione del GE-Proton che teniamo aggiornato noi, come GE-Proton11-20-x86_64. None se non c'è."""
    try:
        return (PROTON_DI_STEAM / NOSTRO_GE / VERSIONE_GE).read_text()
    except OSError:
        return None


def proton_installati():
    """(byte occupati dal nostro GE-Proton, [(nome, byte)] delle altre versioni aggiunte a mano, dalla più nuova)."""
    if not PROTON_DI_STEAM.is_dir():
        return 0, []
    ordine = lambda c: [int(n) for n in re.findall(r"\d+", c.name)]  # noqa: E731
    cartelle = [c for c in PROTON_DI_STEAM.iterdir() if (c / "proton").exists() and c.name != NOSTRO_GE]
    return _peso(PROTON_DI_STEAM / NOSTRO_GE), [(c.name, _peso(c)) for c in sorted(cartelle, key=ordine, reverse=True)]


def ha_ge():
    return any(PROTON_DI_STEAM.glob("GE-Proton*/proton"))


def _peso(cartella):
    totale = 0
    for radice, _dirs, file in os.walk(cartella):
        for f in file:
            try:
                totale += os.lstat(os.path.join(radice, f)).st_size
            except OSError:
                pass
    return totale


def installa_ge(compito):
    """Installa l'ultimo GE-Proton, o mette l'ultimo al posto di quello che c'è. Per Steam ha sempre lo stesso nome: i giochi
    che lo usano passano da soli alla versione nuova."""
    compito.avanti(None, dico("Cerco l'ultima versione"))
    nome, archivio, impronta = ultimo_ge(versione_ge())
    if nome == versione_ge():
        return
    PROTON_DI_STEAM.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(PROTON_DI_STEAM).free < 4e9:
        raise Problema(dico("Per GE-Proton servono 4 GB liberi. Libera un po' di spazio e riprova."))
    # La cartella provvisoria sta sullo stesso disco: alla fine basta rinominarla, e una versione
    # scaricata a metà non compare mai in Steam.
    with tempfile.TemporaryDirectory(prefix=".neferos-", dir=PROTON_DI_STEAM.parent, ignore_cleanup_errors=True) as prov:
        file, dentro, arrivo = Path(prov) / "proton.tar.gz", Path(prov) / "dentro", PROTON_DI_STEAM / NOSTRO_GE
        dentro.mkdir()
        trovata = _scarica_file(compito, archivio, file, dico("Scarico GE-Proton"))
        compito.avanti(None, dico("Controllo il file"))
        if trovata not in _scarica(impronta).decode().lower():
            raise Problema(dico("Il file scaricato è rovinato. Riprova."))
        compito.avanti(None, dico("Estraggo"))
        _estrai(compito, file, dentro)
        # Il nome della cartella dentro l'archivio cambia da una versione all'altra
        estratta = next((c for c in dentro.iterdir() if (c / "proton").exists()), None)
        if not estratta:
            raise Problema(dico("L'archivio di GE-Proton non è fatto come mi aspettavo. Non ho installato niente."))
        (estratta / "compatibilitytool.vdf").write_text(steam.come_steam({"compatibilitytools": {"compat_tools": {NOSTRO_GE: {
            "install_path": ".", "display_name": dico("GE-Proton (sempre l'ultimo)"), "from_oslist": "windows", "to_oslist": "linux"}}}}))
        (estratta / VERSIONE_GE).write_text(nome)
        if steam.in_uso(NOSTRO_GE):
            raise Problema(dico("C'è un gioco aperto che usa GE-Proton. Riprova quando hai finito."))
        if arrivo.exists():
            arrivo.rename(Path(prov) / "vecchia")
        estratta.rename(arrivo)


def _comando(compito, *comando, cartella=None, ingresso=subprocess.DEVNULL):
    """Esegue un comando e aspetta quanto serve, anche che la persona scriva la password. Si può annullare."""
    with tempfile.TemporaryFile() as uscita:
        processo = subprocess.Popen(comando, cwd=cartella, stdin=ingresso, stdout=uscita, stderr=subprocess.STDOUT)
        while processo.poll() is None:
            if compito.annulla.is_cancelled():
                processo.terminate()
                processo.wait()
                raise Annullato
            try:
                processo.wait(0.2)
            except subprocess.TimeoutExpired:
                pass
        uscita.seek(0)
        testo = uscita.read().decode(errors="replace").strip()
    return processo.returncode, testo


def _estrai(compito, file, dove):
    codice, testo = _comando(compito, "tar", "-xf", file, "-C", dove, "--no-same-owner")
    if codice:
        raise OSError(testo or dico("tar non è riuscito"))


def togli_proton(compito, nome):
    cartella = (PROTON_DI_STEAM / nome).resolve()
    if cartella.parent != PROTON_DI_STEAM.resolve():
        raise Problema(dico("Questa versione non è in una cartella che posso toccare."))
    if steam.in_uso(nome):
        raise Problema(dico("C'è un gioco aperto che la usa. Riprova quando hai finito."))
    compito.avanti(None, dico("Tolgo"))
    shutil.rmtree(cartella)


def installa_xlcore(compito):
    """Come lo script ufficiale di XLM, senza passare da un terminale."""
    if not (DATI / "Steam/steam.sh").exists():
        raise Problema(dico("Apri Steam almeno una volta, fai l'accesso e poi riprova."))
    PROTON_DI_STEAM.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="neferos-xlm-") as prov:
        programma = Path(prov) / "xlm"
        scarica_lui(compito, XLM, programma)
        programma.chmod(0o755)
        compito.avanti(None, dico("Lo aggiungo a Steam"))
        esito = subprocess.run(
            [programma, "install-steam-tool", "--xlm-updater-disable",
             "--extra-launch-args=--run-as-steam-compat-tool=true", "--steam-compat-path", f"{PROTON_DI_STEAM}/"],
            capture_output=True, text=True, timeout=300)
    if esito.returncode:
        raise OSError((esito.stderr or esito.stdout).strip()[-400:])


# --- Programmi in un file solo (AppImage) ------------------------------------------------------

PROGRAMMI = DATI / "neferos/programmi"


def _pezzi_appimage(voce):
    """Il programma, la sua voce di menu e la sua icona, che può avere più misure."""
    nome = voce.rif.split("|")[1]
    return PROGRAMMI / f"{voce.id}.AppImage", DATI / f"applications/{nome}.desktop", [*(DATI / "icons/hicolor").glob(f"*/apps/{nome}.*")]


def installa_appimage(compito, voce):
    """Lo scarica dal produttore, lo controlla e lo mette nel menu con il nome e l'icona che ha dentro."""
    compito.avanti(None, dico("Cerco l'ultima versione"))
    foglio, nome = voce.rif.split("|")
    # È il foglio che il programma stesso legge per aggiornarsi
    ultima = dict(re.findall(r"^(path|sha512): *['\"]?([^'\"\s]+)", _scarica(foglio).decode(), re.M))
    if len(ultima) != 2:
        raise Problema(dico("Non riconosco l'ultima versione di {0}. Riprova domani.", voce.nome))
    programma, menu, _icone = _pezzi_appimage(voce)
    PROGRAMMI.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(PROGRAMMI).free < 2e9:
        raise Problema(dico("Per {0} servono 2 GB liberi. Libera un po' di spazio e riprova.", voce.nome))
    with tempfile.TemporaryDirectory(prefix=".neferos-", dir=PROGRAMMI) as prov:
        file, dentro = Path(prov) / "programma", Path(prov) / "squashfs-root"
        trovata = _scarica_file(compito, urllib.parse.urljoin(foglio, ultima["path"]), file)
        compito.avanti(None, dico("Controllo il file"))
        if bytes.fromhex(trovata) != base64.b64decode(ultima["sha512"]):
            raise Problema(dico("Il file scaricato è rovinato. Riprova."))
        file.chmod(0o755)
        compito.avanti(None, dico("Lo aggiungo al menu"))
        for parte in ("*.desktop", "usr/share/icons/hicolor/*"):
            codice, testo = _comando(compito, file, "--appimage-extract", parte, cartella=prov)
            if codice:
                raise OSError(testo or dico("Il file non si apre"))
        voce_sua = (dentro / f"{nome}.desktop").read_text()
        for icona in (dentro / "usr/share/icons/hicolor").glob(f"*/apps/{nome}.*"):
            arrivo = DATI / "icons" / icona.relative_to(dentro / "usr/share/icons")
            arrivo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(icona, arrivo)
        # Il nome non contiene la versione: così, quando si aggiorna da solo, il programma resta allo stesso posto
        file.rename(programma)
        menu.parent.mkdir(parents=True, exist_ok=True)
        menu.write_text(re.sub(r"^Exec=.*$", lambda _: f'Exec="{programma}" %U\nTryExec={programma}', voce_sua, flags=re.M))


def togli_appimage(voce):
    programma, menu, icone = _pezzi_appimage(voce)
    for file in (programma, menu, *icone):
        file.unlink(missing_ok=True)


# --- Programmi ufficiali in un pacchetto .deb o .rpm -------------------------------------------
# Nascono per essere installati nel sistema, che in NeferOS non si tocca. Lo stesso pacchetto, preso dal
# deposito firmato di chi lo fa, si apre nella cartella della persona: senza password, e si toglie senza tracce.
# Ogni versione ha la sua cartella, e "attuale" è un collegamento a quella in uso.

ROVINATO = dico("Il file scaricato è rovinato. Riprova.")


def _con_firma(voce, indice, firma):
    """L'indice di un deposito, solo se l'ha firmato il produttore."""
    testo = _scarica(indice)
    with tempfile.TemporaryDirectory(prefix="neferos-firma-") as prov:
        scritto, firmato = Path(prov) / "indice", Path(prov) / "firma"
        scritto.write_bytes(testo)
        firmato.write_bytes(_scarica(firma))
        esito = subprocess.run(["gpgv", "--homedir", prov, "--keyring", CARTELLA / f"chiavi/{voce.id}.gpg", firmato, scritto],
                               capture_output=True, timeout=30)
    if esito.returncode:
        raise Problema(dico("La firma di {0} non torna, quindi non ho installato niente. Riprova fra un'ora.", voce.nome))
    return testo


def _con_impronta(indirizzo, sha256):
    dati = _scarica(indirizzo)
    if hashlib.sha256(dati).hexdigest() != sha256:
        raise Problema(ROVINATO)
    return dati


def _numeri(versione):
    return [int(n) for n in re.findall(r"\d+", versione)]


def ultimo_pacchetto(voce):
    """(versione, indirizzo, SHA-256, byte da scaricare, byte una volta aperto) dell'ultima versione.

    Come fanno apt e dnf: la firma garantisce l'indice, l'indice garantisce l'elenco e l'elenco il pacchetto."""
    dove, nome, _menu = voce.rif.split("|")
    tipo, deposito = dove.split()
    versioni = []
    if tipo == "deb":
        base = f"{deposito}/dists/stable"
        indice = _con_firma(voce, f"{base}/Release", f"{base}/Release.gpg").decode()
        impronta = re.search(r"^ ([0-9a-f]{64}) +\d+ main/binary-amd64/Packages$", indice, re.M)[1]
        elenco = _con_impronta(f"{base}/main/binary-amd64/by-hash/SHA256/{impronta}", impronta).decode()
        for blocco in elenco.split("\n\n"):
            campi = dict(re.findall(r"^([\w-]+): (.+)$", blocco, re.M))
            if campi.get("Package") == nome:
                versioni.append((campi["Version"], campi["Filename"], campi["SHA256"], int(campi["Size"]), int(campi["Installed-Size"]) << 10))
    else:
        indice = ET.fromstring(_con_firma(voce, f"{deposito}/repodata/repomd.xml", f"{deposito}/repodata/repomd.xml.asc"))
        primo = indice.find("{*}data[@type='primary']")
        file = primo.find("{*}location").get("href")
        elenco = _con_impronta(f"{deposito}/{file}", primo.findtext("{*}checksum"))
        elenco = {".gz": gzip, ".xz": lzma, ".zst": zstd}[Path(file).suffix].decompress(elenco)
        for pacchetto in ET.fromstring(elenco).findall("{*}package"):
            if pacchetto.findtext("{*}name") == nome and pacchetto.findtext("{*}arch") == "x86_64":
                numero, peso = pacchetto.find("{*}version"), pacchetto.find("{*}size")
                versioni.append((f"{numero.get('ver')}-{numero.get('rel')}", pacchetto.find("{*}location").get("href"),
                                 pacchetto.findtext("{*}checksum"), int(peso.get("package")), int(peso.get("installed"))))
    if not versioni:
        raise Problema(dico("{0} non è più nel deposito di chi lo fa.", voce.nome))
    versione, file, *resto = max(versioni, key=lambda v: _numeri(v[0]))
    if not re.fullmatch(r"[\w.+~-]+", versione):
        raise Problema(dico("Non riconosco l'ultima versione di {0}. Riprova domani.", voce.nome))
    return versione, f"{deposito}/{file}", *resto


def _apri_pacchetto(compito, file, dove):
    with open(file, "rb") as pacchetto:
        if pacchetto.read(8) != b"!<arch>\n":
            # .rpm: rpm2cpio lo trasforma in un archivio che cpio sa aprire
            prima, poi = ["rpm2cpio", file], ["cpio", "-idm", "--quiet", "--no-absolute-filenames"]
        else:
            # .deb: tanti pezzi in fila, ognuno con 60 byte di intestazione. I file del programma sono in data.tar.
            # Si prende quel pezzo e basta: un byte di troppo in fondo, che nei .deb è normale, fa fallire zstd e gzip
            while (testa := pacchetto.read(60)) and not testa.startswith(b"data.tar"):
                peso = int(testa[48:58])
                pacchetto.seek(peso + peso % 2, 1)
            compresso = {b".xz": "--xz", b".zst": "--zstd", b".gz": "--gzip"}.get(testa[8:16].strip(b" /"))
            if not compresso:
                raise OSError(dico("Nel .deb manca data.tar, o è compresso in un modo che non conosco"))
            os.lseek(pacchetto.fileno(), pacchetto.tell(), os.SEEK_SET)
            prima, poi = ["head", "-c", str(int(testa[48:58]))], ["tar", "-x", compresso, "--no-same-owner"]
        with subprocess.Popen(prima, stdin=pacchetto, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as fonte:
            try:
                codice, testo = _comando(compito, *poi, cartella=dove, ingresso=fonte.stdout)
            finally:
                fonte.terminate()
    if codice:
        raise OSError(testo or dico("Il pacchetto non si apre"))


@contextlib.contextmanager
def _da_solo(voce):
    """Un lavoro alla volta sullo stesso programma: l'aggiornamento di ogni giorno può partire mentre c'è la finestra aperta."""
    radice = PROGRAMMI / voce.id
    radice.mkdir(parents=True, exist_ok=True)
    with open(PROGRAMMI / f".{voce.id}.blocco", "w") as blocco:
        try:
            fcntl.flock(blocco, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Problema(dico("{0} si sta già aggiornando. Riprova fra qualche minuto.", voce.nome)) from None
        yield radice


def installa_pacchetto(compito, voce):
    """Installa l'ultima versione, o aggiorna quella che c'è. Chi ha il programma aperto continua a usare la sua."""
    compito.avanti(None, dico("Cerco l'ultima versione"))
    versione, indirizzo, impronta, peso, aperto = ultimo_pacchetto(voce)
    with _da_solo(voce) as radice:
        attuale, arrivo = radice / "attuale", radice / versione
        if attuale.exists() and _numeri(attuale.resolve().name) >= _numeri(versione):
            return
        serve = peso + aperto + 5e8
        if shutil.disk_usage(radice).free < serve:
            raise Problema(dico("Per {0} servono {1} GB liberi. Libera un po' di spazio e riprova.", voce.nome, decimale(serve / 1e9)))
        with tempfile.TemporaryDirectory(prefix=".neferos-", dir=radice, ignore_cleanup_errors=True) as prov:
            file, dentro = Path(prov) / "pacchetto", Path(prov) / "dentro"
            dentro.mkdir()
            if _scarica_file(compito, indirizzo, file, impronta="sha256") != impronta:
                raise Problema(ROVINATO)
            compito.avanti(None, dico("Estraggo"))
            _apri_pacchetto(compito, file, dentro)
            if not _menu_del_pacchetto(voce, dentro).exists():
                raise Problema(dico("Il pacchetto di {0} non è fatto come mi aspettavo. Non ho installato niente.", voce.nome))
            shutil.rmtree(arrivo, ignore_errors=True)
            dentro.rename(arrivo)
        _metti_nel_menu(voce, radice, arrivo)
        # Il collegamento cambia in un colpo solo: o c'è la versione vecchia o c'è la nuova
        nuovo = radice / ".attuale"
        nuovo.unlink(missing_ok=True)
        nuovo.symlink_to(versione)
        nuovo.replace(attuale)
        _togli_versioni_vecchie(radice, arrivo)


def _menu_del_pacchetto(voce, dove):
    return dove / f"usr/share/applications/{voce.rif.split('|')[2]}.desktop"


def _metti_nel_menu(voce, radice, versione):
    """La voce di menu è quella del produttore, con il percorso di questo PC e la sua icona."""
    testo = _menu_del_pacchetto(voce, versione).read_text()
    testo = re.sub(r"^Exec=(\S+)", lambda m: f'Exec="{radice}/attuale/usr/bin/{m[1]}"', testo, flags=re.M)
    testo = re.sub(r"^Icon=.*$", f"Icon=neferos-{voce.id}", testo, flags=re.M)
    # Restano solo gli indirizzi suoi, con cui il browser lo richiama dopo l'accesso. ChatGPT si propone
    # anche per aprire i siti e i documenti: quello lo sceglie la persona
    tipi = re.search(r"^MimeType=(.*)$", testo, re.M)
    suoi = [t for t in (tipi[1] if tipi else "").split(";") if re.fullmatch(r"x-scheme-handler/(?!https?$).+", t)]
    testo = re.sub(r"^MimeType=.*$", f"MimeType={';'.join(suoi)};", testo, flags=re.M)
    for icona in (*versione.glob("usr/share/icons/hicolor/*/apps/*.png"), *versione.glob("usr/share/pixmaps/*.png")):
        misura = icona.parent.parent.name if icona.parent.name == "apps" else "512x512"
        copia = DATI / f"icons/hicolor/{misura}/apps/neferos-{voce.id}.png"
        copia.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(icona, copia)
    menu = DATI / f"applications/{voce.rif.split('|')[2]}.desktop"
    menu.parent.mkdir(parents=True, exist_ok=True)
    menu.write_text(testo)
    _aggiorna_il_menu()


def _aggiorna_il_menu():
    # Senza questo elenco i browser non sanno quale programma apre gli indirizzi claude:// e codex://
    subprocess.run(["update-desktop-database", "-q", DATI / "applications"], check=False, capture_output=True)


def _togli_versioni_vecchie(radice, buona):
    """Via tutto tranne la versione buona e quelle ancora aperte, che se ne vanno la prossima volta."""
    aperti = set()
    for processo in Path("/proc").glob("[0-9]*/exe"):
        with contextlib.suppress(OSError):
            aperti.add(os.readlink(processo))
    for cartella in radice.iterdir():
        dove = cartella.resolve()
        if cartella.is_symlink() or dove == buona.resolve() or any(a.startswith(f"{dove}/") for a in aperti):
            continue
        shutil.rmtree(cartella, ignore_errors=True)


def togli_pacchetto(voce):
    with _da_solo(voce) as radice:
        shutil.rmtree(radice)
    for file in (DATI / f"applications/{voce.rif.split('|')[2]}.desktop", *(DATI / "icons/hicolor").glob(f"*/apps/neferos-{voce.id}.png")):
        file.unlink(missing_ok=True)
    _aggiorna_il_menu()


def in_silenzio():
    """Un Compito per chi lavora senza finestra."""
    return Compito("", "", None, lambda _compito: None)


def aggiorna_da_soli():
    """Il giro di ogni giorno, chiamato da neferos-programmi.timer: questi su Linux non si aggiornano da soli."""
    for chi, impianto in _impianti():
        if chi == "utente" and (Path(impianto.get_path().get_path()) / "repo/config").exists():
            _controlla_le_firme(impianto)
    giro = [("GE-Proton", versione_ge, installa_ge)]
    for voce in VOCI.values():
        if voce.tipo == "pacchetto":
            attuale = PROGRAMMI / voce.id / "attuale"
            giro.append((voce.nome, lambda a=attuale: a.resolve().name if a.exists() else None, lambda c, v=voce: installa_pacchetto(c, v)))
    for nome, versione, installa_ultima in giro:
        if not (prima := versione()):
            continue
        try:
            installa_ultima(in_silenzio())
            dopo = versione()
            print(f"{nome}: {dopo}" + (f", prima era {prima}" if dopo != prima else ", è già l'ultima"))
        except Exception as errore:  # uno che non si aggiorna non deve fermare gli altri
            print(f"{nome}: resta {prima}.", *in_parole_semplici(errore))


# --- Stato, installazione e avvio di una voce --------------------------------------------------


def presenti():
    """Gli id delle voci già installate."""
    import ffxiv  # qui e non in cima, perché ffxiv usa questo modulo

    flatpak, lutris = flatpak_installati(), lutris_installati()
    ffxiv.collega_textools()  # Lutris lo installa per conto suo: il primo momento buono per accorgersene è questo
    trovate = set()
    for voce in VOCI.values():
        if voce.tipo == "sistema":
            c_e = trova_desktop(voce.rif) is not None
        elif voce.tipo == "flatpak":
            c_e = voce.rif in flatpak
        elif voce.tipo == "lutris":
            c_e = voce.rif.split("|")[1] in lutris
        elif voce.tipo == "web":
            c_e = _voce_web(voce).exists()
        elif voce.tipo == "appimage":
            c_e = _pezzi_appimage(voce)[0].exists()
        elif voce.tipo == "pacchetto":
            c_e = (PROGRAMMI / voce.id / "attuale").exists()
        elif voce.tipo == "ffxiv":
            c_e = ffxiv.installato()
        elif voce.tipo in ("portale", "pagina"):
            c_e = bool(voce.avvio) and trova_desktop(voce.avvio) is not None
        else:
            c_e = (PROTON_DI_STEAM / voce.rif).is_dir()
        if c_e:
            trovate.add(voce.id)
    return trovate


def trova_desktop(nome):
    for cartella in (DATI, *map(Path, GLib.get_system_data_dirs())):
        file = cartella / f"applications/{nome}.desktop"
        if file.exists():
            return file
    return None


def installa(compito, voce):
    if voce.tipo == "flatpak":
        installa_flatpak(compito, voce.rif, voce.remoto, voce.ramo)
        if voce.cartelle:
            subprocess.run(["flatpak", "override", "--user", *(f"--filesystem={cartella}" for cartella in voce.cartelle), voce.rif], check=True, capture_output=True)
    elif voce.tipo == "web":
        installa_web(compito, voce)
    elif voce.tipo == "steam":
        installa_xlcore(compito)
    elif voce.tipo == "appimage":
        installa_appimage(compito, voce)
    elif voce.tipo == "pacchetto":
        installa_pacchetto(compito, voce)
    elif voce.tipo == "ffxiv":
        import ffxiv

        ffxiv.installa(compito)


def togli(compito, voce):
    if voce.browser:
        togli_web(voce)
    if voce.tipo == "flatpak":
        togli_flatpak(compito, voce.rif)
    elif voce.tipo == "web":
        togli_web(voce)
    elif voce.tipo == "steam":
        togli_proton(compito, voce.rif)
    elif voce.tipo == "appimage":
        togli_appimage(voce)
    elif voce.tipo == "pacchetto":
        compito.avanti(None, dico("Tolgo"))
        togli_pacchetto(voce)
    elif voce.tipo == "ffxiv":
        import ffxiv

        compito.avanti(None, dico("Tolgo"))
        ffxiv.togli()


def _apri(nome, indirizzo=None, gettone=None):
    """Come un clic nel menu di KDE: il programma parte per conto suo e resta aperto anche se si chiude il Gaming Center."""
    comando = ["kstart", "--application", nome]
    if indirizzo:
        comando += ["--url", indirizzo]
    ambiente = dict(os.environ)
    if gettone:
        ambiente["XDG_ACTIVATION_TOKEN"] = gettone
    subprocess.Popen(comando, env=ambiente, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def installa_con_lutris(voce, gettone=None):
    _apri("net.lutris.Lutris", f"lutris:install/{voce.rif.split('|')[0]}", gettone)


def avvia(voce, gettone=None):
    if voce.tipo == "web":
        avvia_web(voce)
    elif voce.tipo == "lutris":
        _apri("net.lutris.Lutris", f"lutris:rungame/{voce.rif.split('|')[1]}", gettone)
    elif voce.tipo == "steam":
        _apri("steam", "steam://nav/games/details/39210", gettone)
    elif voce.tipo == "appimage":
        _apri(voce.rif.split("|")[1], None, gettone)
    elif voce.tipo == "pacchetto":
        _apri(voce.rif.split("|")[2], None, gettone)
    else:
        _apri(voce.avvio or voce.rif, None, gettone)


def icona_da_flathub(app):
    """Il percorso dell'icona del programma, prendendola da Flathub la prima volta. None se non si può."""
    for locale in (Path("/var/lib/flatpak/appstream/flathub/x86_64/active/icons/128x128") / f"{app}.png", CACHE / f"{app}.png"):
        if locale.exists():
            return locale
    try:
        dati = _scarica(f"{FLATHUB}{app}.png", 10)
    except (OSError, ValueError):
        return None
    if not dati.startswith(PNG):
        return None
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / f"{app}.png").write_bytes(dati)
    return CACHE / f"{app}.png"


def logo_pronto(voce):
    file = CACHE / f"logo-{voce.id}.png"
    return file if file.exists() and time.time() - file.stat().st_mtime < 30 * 86400 else None


def logo_ufficiale(voce):
    """Il logo vero, dal sito di chi fa il programma. NeferOS non ne porta una copia: lo prende questo PC, una volta al mese."""
    if pronto := logo_pronto(voce):
        return pronto
    file = CACHE / f"logo-{voce.id}.png"
    for indirizzo in voce.logo.split():
        with contextlib.suppress(OSError, ValueError, LookupError, EOFError, http.client.HTTPException):
            dati = _scarica_pagina(indirizzo)
            if not dati.startswith(PNG):
                dati = _scarica(urllib.parse.urljoin(indirizzo, _logo_della_pagina(dati.decode(errors="replace"))), 15)
            if dati.startswith(PNG):
                CACHE.mkdir(parents=True, exist_ok=True)
                file.write_bytes(_angoli_tondi(dati))
                return file
    return file if file.exists() else None


def _scarica_pagina(indirizzo):
    """Una pagina, compressa se il sito lo sa fare: quelle del Play Store pesano un decimo."""
    richiesta = urllib.request.Request(indirizzo, headers={"User-Agent": "NeferOS-Gaming-Center", "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(richiesta, timeout=15) as risposta:
        dati = risposta.read()
        return gzip.decompress(dati) if risposta.headers.get("Content-Encoding") == "gzip" else dati


def _logo_della_pagina(testo):
    """Nel Play Store, l'icona che ha caricato chi fa il programma. Altrove, la più grande fra quelle in PNG che la pagina
    dichiara per i telefoni e per le schede del browser."""
    if trovata := re.search(r'<meta property="og:image" content="(https://play-lh\.googleusercontent\.com/[^"]+)"', testo):
        return html.unescape(trovata[1])
    icone = []
    for tag in re.findall(r"<link\b[^>]*>", testo, re.I):
        campi = {nome.lower(): html.unescape(valore) for nome, valore in re.findall(r"""([\w-]+)\s*=\s*["']([^"']*)""", tag)}
        if "icon" in campi.get("rel", "") and ".png" in campi.get("href", ""):
            misura = re.match(r"\d+", campi.get("sizes", ""))
            icone.append((int(misura[0]) if misura else 0, campi["href"]))
    return max(icone)[1]


def _angoli_tondi(dati):
    """Le icone per i telefoni sono quadrati pieni: angoli e margine li mette chi le mostra. Le altre tengono la loro forma."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return dati
    with Image.open(io.BytesIO(dati)) as aperta:
        logo = aperta.convert("RGBA")
    logo.thumbnail((256, 256), Image.Resampling.LANCZOS)
    if logo.getchannel("A").getbbox() == (0, 0, *logo.size):
        # Appena dentro l'angolo: sul bordo anche un quadrato può essere sfumato
        if logo.getpixel((logo.width * 3 // 100, logo.height * 3 // 100))[3] > 200:
            larga, alta = logo.width * 4, logo.height * 4  # disegnata grande e poi rimpicciolita, per avere i bordi lisci
            maschera = Image.new("L", (larga, alta))
            ImageDraw.Draw(maschera).rounded_rectangle((0, 0, larga - 1, alta - 1), radius=larga * 0.225, fill=255)
            logo.putalpha(maschera.resize(logo.size, Image.Resampling.LANCZOS))
        margine = logo.width // 14  # quanto ne hanno le icone del tema, così fra le altre non sembra più grande
        foglio = Image.new("RGBA", (logo.width + 2 * margine, logo.height + 2 * margine))
        foglio.paste(logo, (margine, margine))
        logo = foglio
    uscita = io.BytesIO()
    logo.save(uscita, "PNG")
    return uscita.getvalue()


# --- Com'è messo il PC -------------------------------------------------------------------------


def scheda_video(testo=None):
    """{"nome", "driver", "marca", "vera"} della scheda su cui gireranno i giochi, oppure None."""
    if testo is None:
        try:
            testo = subprocess.run(["vulkaninfo", "--summary"], capture_output=True, text=True, timeout=20).stdout
        except (OSError, subprocess.TimeoutExpired):
            return None
    schede = []
    for blocco in re.split(r"^GPU\d+:", testo, flags=re.M)[1:]:
        campi = dict(re.findall(r"^\s*(\w+)\s*=\s*(.*?)\s*$", blocco, re.M))
        ordine = {"PHYSICAL_DEVICE_TYPE_DISCRETE_GPU": 0, "PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU": 1}.get(campi.get("deviceType"), 2)
        marca = {"0x10de": "nvidia", "0x1002": "amd", "0x8086": "intel"}.get(campi.get("vendorID", "").lower(), "")
        nome = re.sub(r"^NVIDIA |\s*\(.*\)$", "", campi.get("deviceName", ""))
        driver = campi.get("driverInfo", "").split(" (")[0]
        schede.append((ordine, {"nome": nome, "driver": driver, "marca": marca, "vera": ordine < 2}))
    return min(schede, key=lambda s: s[0])[1] if schede else None


# Sulle schede Intel, e su alcune AMD, la decodifica video di Vulkan è spenta finché un programma non la chiede. Quello di NVIDIA la chiede da sé.
VIDEO_ACCESI = {"ANV_DEBUG": "video-decode", "RADV_EXPERIMENTAL": "video_decode"}


def decodifica_video(testo=None):
    """Se una scheda video decodifica H.264 o H.265 con Vulkan, come vuole il programma di GeForce NOW. None = non si sa."""
    if testo is None:
        try:
            esito = subprocess.run(["vulkaninfo"], env={**os.environ, **VIDEO_ACCESI}, capture_output=True, text=True, errors="replace", timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return None
        testo = esito.stdout
        if esito.returncode and "GPU0" not in testo:
            return None
    return bool(re.search(r"\bVK_KHR_video_decode_h26[45]\b", testo))


@functools.cache
def macchina_virtuale():
    try:
        return subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def core_vcache():
    """(core con la 3D V-Cache, regola attiva). Il primo è vuoto se il processore non ne ha bisogno."""
    try:
        core = subprocess.run(["neferos-game", "--core"], capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        core = ""
    return core, Path("/run/systemd/user/app-steam-.scope.d/50-neferos-vcache.conf").exists()


def tetto_shader():
    """Quanti GB di shader già preparati possono restare sul disco, con la scheda video di questo PC. None: il limite di partenza, che è 1."""
    with contextlib.suppress(KeyError, ValueError, AttributeError):
        if Path("/proc/driver/nvidia/version").exists():
            return int(os.environ["__GL_SHADER_DISK_CACHE_SIZE"]) / 2**30
        quanto, unita = re.fullmatch(r"(\d+)([KMG]?)", os.environ["MESA_SHADER_CACHE_MAX_SIZE"]).groups()
        return int(quanto) / {"K": 2**20, "M": 2**10}.get(unita, 1)  # senza unità sono GB
    return None


def gia_attive():
    """[(titolo, spiegazione, c'è davvero)]: si guarda il sistema acceso, non quello che dovrebbe essere."""
    kernel = Path("/proc/sys/kernel/osrelease").read_text().strip()
    pausa = Path("/usr/lib/systemd/system/uupd.service.d/50-neferos.conf").exists()
    ntsync = Path("/dev/ntsync").exists()
    di_bazzite = "ogc" in kernel or "bazzite" in kernel
    shader = tetto_shader()
    tetto = Path("/proc/sys/vm/dirty_bytes").read_text().strip() == "268435456"
    return [
        (dico("Kernel per i giochi"), kernel if di_bazzite else dico("Questo non è quello di Bazzite: {0}", kernel), di_bazzite),
        ("NTSYNC", dico("I giochi per Windows si sincronizzano nel kernel, con meno scatti.") if ntsync else dico("In questo avvio non è attivo."), ntsync),
        (dico("Gli shader non si rifanno ogni volta"), dico("Quelli già preparati restano sul disco, fino a {0} GB invece di 1.", decimale(shader, int(shader % 1 > 0))) if shader and shader > 1
         else dico("Vale dal prossimo accesso.") if shader is None else dico("Una tua impostazione li ferma a {0} GB.", decimale(shader)), bool(shader) and shader > 1),
        (dico("Un download non inceppa il gioco"), dico("Quello che si scarica va sul disco un po' alla volta, e il gioco che carica non resta ad aspettare.") if tetto else dico("In questo avvio non è attivo."), tetto),
        (dico("Aggiornamenti in pausa mentre giochi"), dico("Con i giochi di Steam e con quelli per Windows. Ripartono quando chiudi il gioco.") if pausa else dico("Manca la regola di NeferOS."), pausa),
    ]


# Le stesse righe che scrivono i comandi di Bazzite "global-dlss" e "global-fsr4": così i due
# non si pestano i piedi. Valgono per tutti i giochi dal prossimo accesso.
AMBIENTE = {"dlss": ("99-proton-dlss.conf", "PROTON_DLSS_UPGRADE"), "fsr4": ("99-proton-fsr4.conf", "PROTON_FSR4_UPGRADE")}


def ambiente_acceso(cosa):
    nome, variabile = AMBIENTE[cosa]
    file = CONFIG / "environment.d" / nome
    valori = re.findall(rf"^\s*{variabile}\s*=(.*)$", file.read_text(), re.M) if file.exists() else []
    return bool(valori) and valori[-1].strip().strip("\"'") not in ("", "0")  # se è scritta due volte vale l'ultima


def accendi_ambiente(cosa, acceso):
    nome, variabile = AMBIENTE[cosa]
    file = CONFIG / "environment.d" / nome
    righe = [r for r in (file.read_text().splitlines() if file.exists() else []) if not re.match(rf"\s*{variabile}\s*=", r)]
    if acceso:
        righe.append(f"{variabile}=1")
    if righe:
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("\n".join(righe) + "\n")
    else:
        file.unlink(missing_ok=True)


def scheduler_acceso():
    try:
        stato = Path("/sys/kernel/sched_ext/state").read_text().strip()
    except OSError:
        return None  # il kernel non lo prevede
    return stato == "enabled"


def accendi_scheduler(compito, acceso):
    comando = ("scxctl", "start", "--sched", "lavd", "--mode", "gaming") if acceso else ("scxctl", "stop")
    codice, testo = _comando(compito, *comando)
    if codice:
        raise OSError(testo[-400:])
    # Il comando torna subito, lo scheduler entra nel kernel un attimo dopo
    for _ in range(60):
        if scheduler_acceso() == acceso:
            return
        compito.controlla()
        time.sleep(0.5)
    raise OSError(dico("lo scheduler non si è acceso" if acceso else "lo scheduler non si è spento"))


def accendi_vcache(compito, acceso):
    codice, testo = _comando(compito, "pkexec", "/usr/libexec/neferos-vcache", "--accendi" if acceso else "--spegni")
    if codice in (126, 127):
        raise Problema(dico("Serve il permesso di un amministratore, e non è arrivato."))
    if codice:
        raise OSError(testo[-400:])
    subprocess.run(["systemctl", "--user", "daemon-reload"], check=False)


# I controlli di "ujust check-anticheat", con la stessa domanda in italiano e dove si rimedia
ANTICHEAT = {
    "Supported hardware": (dico("Dispositivo supportato"), ""),
    "Secure Boot enabled": (dico("Secure Boot acceso"), "bios"),
    "Only well-known Machine Owner Keys": (dico("Solo chiavi di firma conosciute"), ""),
    "TPM 2.0": ("TPM 2.0 acceso", "bios"),
    "Measured boot": (dico("Avvio registrato dal TPM"), "bios"),
    "Signed kernel": (dico("Kernel firmato"), ""),
    "Signed kernel modules": (dico("Driver firmati"), ""),
    "IOMMU enabled, passthrough disabled": (dico("IOMMU acceso"), "qui"),
    "Kernel lockdown integrity mode": (dico("Kernel protetto dalle modifiche"), "qui"),
    "Kexec disabled": (dico("Cambio di kernel al volo bloccato"), "qui"),
    "BPF LSM active": (dico("Controllo di sicurezza BPF attivo"), ""),
}


def leggi_anticheat(testo):
    """[(esito, domanda in italiano, dove si rimedia, dettaglio originale)]"""
    testo = re.sub(r"\x1b\[[0-9;]*m|\x1b\(B", "", testo)
    righe = []
    for esito, nome, dettaglio in re.findall(r"^\[(PASS|FAIL|SKIP)\] (.+)\n?((?:^ {7}.*\n?)*)", testo, re.M):
        titolo, dove = ANTICHEAT.get(nome.strip(), (nome.strip(), ""))
        righe.append((esito, titolo, dove, " ".join(dettaglio.split())))
    return righe


def controlla_anticheat(prepara=False):
    comando = ["ujust", "check-anticheat"] + (["--set-kargs"] if prepara else [])
    esito = subprocess.run(comando, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    righe = leggi_anticheat(esito.stdout)
    if not righe:
        if esito.returncode in (126, 127):
            raise Problema(dico("Il controllo chiede la password di un amministratore, e non è arrivata."))
        raise OSError((esito.stderr or esito.stdout).strip()[-400:] or dico("nessuna risposta"))
    return righe
