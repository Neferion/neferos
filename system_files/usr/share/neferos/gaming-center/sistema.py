"""Il lavoro vero del Gaming Center: installare, togliere, avviare e guardare com'è messo il PC.

Qui non c'è interfaccia. Le funzioni che durano girano in un thread a parte (vedi Operaio) e
ricevono un Compito, con cui dicono a che punto sono e controllano se la persona ha annullato.
"""

import base64
import hashlib
import json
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
from pathlib import Path

import gi

gi.require_version("Flatpak", "1.0")
from gi.repository import Flatpak, Gio, GLib  # noqa: E402

from catalogo import BROWSER, DEPOSITI, VOCI  # noqa: E402

CASA = Path.home()
CONFIG = Path(GLib.get_user_config_dir())
DATI = Path(GLib.get_user_data_dir())
CACHE = Path(GLib.get_user_cache_dir()) / "neferos-gaming-center"
CARTELLA = Path(__file__).resolve().parent
PROTON_DI_STEAM = DATI / "Steam/compatibilitytools.d"
ICONE_FLATHUB = "https://dl.flathub.org/repo/appstream/x86_64/icons/128x128/"
GE = "https://api.github.com/repos/GloriousEggroll/proton-ge-custom/releases/latest"
XLM = "https://github.com/Blooym/xlm/releases/latest/download/xlm-x86_64-unknown-linux-gnu"


class Problema(Exception):
    """Un errore già scritto in parole semplici, da mostrare così com'è."""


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
        self.testo = "In coda"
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
                compito.avanti(None, "Preparo")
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
        return "Ci ha messo troppo e mi sono fermato. Riprova.", tecnico
    if isinstance(errore, GLib.Error):
        if errore.matches(Flatpak.Error.quark(), Flatpak.Error.OUT_OF_SPACE) or errore.matches(
            Gio.io_error_quark(), Gio.IOErrorEnum.NO_SPACE
        ) or "min-free-space" in tecnico:
            return "Lo spazio sul disco non basta. Libera qualche GB e riprova.", tecnico
        if errore.matches(Flatpak.Error.quark(), Flatpak.Error.PERMISSION_DENIED) or re.search(
            r"not allowed for user|not authorized|dismissed", tecnico, re.I
        ):
            return "Serve il permesso di un amministratore, e non è arrivato.", tecnico
        if errore.matches(Flatpak.Error.quark(), Flatpak.Error.REMOTE_NOT_FOUND):
            return "Flathub non è ancora pronto su questo PC. Riprova fra qualche minuto.", tecnico
        # Senza rete Flatpak non dice "manca la rete": dice che il programma non esiste
        if errore.matches(Flatpak.Error.quark(), Flatpak.Error.REF_NOT_FOUND) and _flathub_risponde():
            return "Questo programma non si trova più nel suo negozio.", tecnico
    if isinstance(errore, OSError) and getattr(errore, "errno", None) == 28:
        return "Lo spazio sul disco non basta. Libera qualche GB e riprova.", tecnico
    if isinstance(errore, (urllib.error.URLError, TimeoutError, ConnectionError)) or re.search(
        r"resolve host|could(n't| not) (resolve|connect)|network|timed? ?out|connection|curl|unable to load summary|no such ref",
        tecnico, re.I,
    ):
        return "Non riesco a scaricare. Controlla la connessione e riprova.", tecnico
    return "Qualcosa non ha funzionato.", tecnico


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


def _esegui(compito, transazione, verbo):
    """Porta a termine una transazione di Flatpak mostrando un avanzamento unico per tutti i pezzi."""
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

    def errore(_tr, operazione, _errore, _dettagli):
        # Se manca un pezzo in più, come una traduzione, si va avanti: il programma funziona lo stesso
        return operazione.get_ref() not in necessari and not compito.annulla.is_cancelled()

    transazione.connect("ready", pronta)
    transazione.connect("new-operation", nuova)
    transazione.connect("operation-done", finita)
    transazione.connect("operation-error", errore)
    transazione.run(compito.annulla)


def _aggiungi_deposito(impianto, nome, file, compito):
    """Il deposito di un produttore, dal suo file .flatpakrepo: indirizzo e chiave di firma."""
    deposito = Flatpak.Remote.new_from_file(nome, GLib.Bytes.new(file))
    impianto.add_remote(deposito, True, compito.annulla)


def installa_flatpak(compito, app, remoto="flathub", ramo="stable"):
    if app in flatpak_installati():
        return
    if remoto == "flathub":
        impianto = Flatpak.Installation.new_system(compito.annulla)
    else:
        # Il produttore ha un deposito suo: si mette nella cartella della persona, che non chiede
        # la password. I componenti comuni arrivano comunque da Flathub.
        impianto = Flatpak.Installation.new_user(compito.annulla)
        compito.avanti(None, "Aggiungo il deposito del produttore")
        _aggiungi_deposito(impianto, "flathub", Path("/etc/flatpak/remotes.d/flathub.flatpakrepo").read_bytes(), compito)
        _aggiungi_deposito(impianto, remoto, _scarica(DEPOSITI[remoto]), compito)
    transazione = Flatpak.Transaction.new_for_installation(impianto, compito.annulla)
    transazione.add_default_dependency_sources()
    transazione.add_install(remoto, f"app/{app}/{Flatpak.get_default_arch()}/{ramo}", None)
    _esegui(compito, transazione, "Scarico")


def togli_flatpak(compito, app):
    for _nome, impianto in _impianti():
        for rif in impianto.list_installed_refs_by_kind(Flatpak.RefKind.APP, compito.annulla):
            if rif.get_name() == app:
                transazione = Flatpak.Transaction.new_for_installation(impianto, compito.annulla)
                transazione.add_uninstall(rif.format_ref())
                _esegui(compito, transazione, "Tolgo")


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
    file = _voce_web(voce)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(
        "[Desktop Entry]\nType=Application\n"
        f"Name={voce.nome}{' nel browser' if voce.browser else ''}\nComment={voce.testo}\n"
        f"Exec=neferos-gaming-center --browser {voce.id}\n"
        f"Icon={CARTELLA}/icone/{voce.icona}.svg\n"
        f"Categories=Game;\nStartupWMClass={classe}\n"
    )


def avvia_web(voce):
    browser = browser_adatto()
    if not browser:
        raise Problema(f"Per {voce.nome} serve un browser come Chrome, e non c'è più. Installa di nuovo {voce.nome} da qui.")
    subprocess.Popen(["flatpak", "run", browser, "--no-first-run", f"--app={voce.browser or voce.rif}"], start_new_session=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# --- Proton e strumenti di Steam ---------------------------------------------------------------


def _scarica(indirizzo, tempo=30):
    richiesta = urllib.request.Request(indirizzo, headers={"User-Agent": "NeferOS-Gaming-Center"})
    with urllib.request.urlopen(richiesta, timeout=tempo) as risposta:
        return risposta.read()


def _scarica_file(compito, indirizzo, file, verbo="Scarico"):
    richiesta = urllib.request.Request(indirizzo, headers={"User-Agent": "NeferOS-Gaming-Center"})
    impronta = hashlib.sha512()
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


def ultimo_ge():
    """(nome, indirizzo dell'archivio, indirizzo dell'impronta) dell'ultima versione pubblicata."""
    versione = json.loads(_scarica(GE))
    file = {f["name"]: f["browser_download_url"] for f in versione["assets"]}
    # I nomi sono cambiati nel tempo: con o senza "-x86_64". Mai la versione per processori ARM.
    archivio = next((n for n in file if n.endswith("-x86_64.tar.gz")), None) or next(
        (n for n in file if n.endswith(".tar.gz") and "aarch64" not in n and "arm64" not in n), None)
    if not archivio:
        raise Problema("L'ultima versione di GE-Proton non ha un archivio per questo PC. Riprova domani.")
    nome = archivio.removesuffix(".tar.gz")
    impronta = file.get(f"{nome}.sha512sum")
    if not impronta:
        raise Problema("All'ultima versione di GE-Proton manca l'impronta per controllarla. Riprova domani.")
    return nome, file[archivio], impronta


def proton_installati():
    """[(nome, byte occupati)] delle versioni aggiunte a mano, dalla più nuova."""
    if not PROTON_DI_STEAM.is_dir():
        return []
    ordine = lambda c: [int(n) for n in re.findall(r"\d+", c.name)]  # noqa: E731
    cartelle = [c for c in PROTON_DI_STEAM.iterdir() if (c / "proton").exists()]
    return [(c.name, _peso(c)) for c in sorted(cartelle, key=ordine, reverse=True)]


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
    compito.avanti(None, "Cerco l'ultima versione")
    nome, archivio, impronta = ultimo_ge()
    PROTON_DI_STEAM.mkdir(parents=True, exist_ok=True)
    if (PROTON_DI_STEAM / nome).exists():
        return
    if shutil.disk_usage(PROTON_DI_STEAM).free < 4e9:
        raise Problema("Per GE-Proton servono 4 GB liberi. Libera un po' di spazio e riprova.")
    # La cartella provvisoria sta sullo stesso disco: alla fine basta rinominarla, e una versione
    # scaricata a metà non compare mai in Steam.
    with tempfile.TemporaryDirectory(prefix=".neferos-", dir=PROTON_DI_STEAM.parent) as prov:
        file = Path(prov) / "proton.tar.gz"
        trovata = _scarica_file(compito, archivio, file)
        compito.avanti(None, "Controllo il file")
        if trovata not in _scarica(impronta).decode().lower():
            raise Problema("Il file scaricato è rovinato. Riprova.")
        compito.avanti(None, "Estraggo")
        _estrai(compito, file, prov)
        estratta = Path(prov) / nome
        if not (estratta / "proton").exists():
            # Alcune versioni usano dentro l'archivio un nome un po' diverso
            estratta = next((c for c in Path(prov).iterdir() if (c / "proton").exists()), None)
            if not estratta:
                raise Problema("L'archivio di GE-Proton non è fatto come mi aspettavo. Non ho installato niente.")
        if not (PROTON_DI_STEAM / estratta.name).exists():
            estratta.rename(PROTON_DI_STEAM / estratta.name)


def _comando(compito, *comando, cartella=None):
    """Esegue un comando e aspetta quanto serve, anche che la persona scriva la password. Si può annullare."""
    with tempfile.TemporaryFile() as uscita:
        processo = subprocess.Popen(comando, cwd=cartella, stdin=subprocess.DEVNULL, stdout=uscita, stderr=subprocess.STDOUT)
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
        raise OSError(testo or "tar non è riuscito")


def togli_proton(compito, nome):
    cartella = (PROTON_DI_STEAM / nome).resolve()
    if cartella.parent != PROTON_DI_STEAM.resolve():
        raise Problema("Questa versione non è in una cartella che posso toccare.")
    compito.avanti(None, "Tolgo")
    shutil.rmtree(cartella)


def installa_xlcore(compito):
    """Come lo script ufficiale di XLM, senza passare da un terminale."""
    if not (DATI / "Steam/steam.sh").exists():
        raise Problema("Apri Steam almeno una volta, fai l'accesso e poi riprova.")
    PROTON_DI_STEAM.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="neferos-xlm-") as prov:
        programma = Path(prov) / "xlm"
        _scarica_file(compito, XLM, programma)
        programma.chmod(0o755)
        compito.avanti(None, "Lo aggiungo a Steam")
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
    compito.avanti(None, "Cerco l'ultima versione")
    foglio, nome = voce.rif.split("|")
    # È il foglio che il programma stesso legge per aggiornarsi
    ultima = dict(re.findall(r"^(path|sha512): *['\"]?([^'\"\s]+)", _scarica(foglio).decode(), re.M))
    if len(ultima) != 2:
        raise Problema(f"Non riconosco l'ultima versione di {voce.nome}. Riprova domani.")
    programma, menu, _icone = _pezzi_appimage(voce)
    PROGRAMMI.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(PROGRAMMI).free < 2e9:
        raise Problema(f"Per {voce.nome} servono 2 GB liberi. Libera un po' di spazio e riprova.")
    with tempfile.TemporaryDirectory(prefix=".neferos-", dir=PROGRAMMI) as prov:
        file, dentro = Path(prov) / "programma", Path(prov) / "squashfs-root"
        trovata = _scarica_file(compito, urllib.parse.urljoin(foglio, ultima["path"]), file)
        compito.avanti(None, "Controllo il file")
        if bytes.fromhex(trovata) != base64.b64decode(ultima["sha512"]):
            raise Problema("Il file scaricato è rovinato. Riprova.")
        file.chmod(0o755)
        compito.avanti(None, "Lo aggiungo al menu")
        for parte in ("*.desktop", "usr/share/icons/hicolor/*"):
            codice, testo = _comando(compito, file, "--appimage-extract", parte, cartella=prov)
            if codice:
                raise OSError(testo or "Il file non si apre")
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


# --- Stato, installazione e avvio di una voce --------------------------------------------------


def presenti():
    """Gli id delle voci già installate."""
    flatpak, lutris = flatpak_installati(), lutris_installati()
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
    elif voce.tipo == "web":
        installa_web(compito, voce)
    elif voce.tipo == "steam":
        installa_xlcore(compito)
    elif voce.tipo == "appimage":
        installa_appimage(compito, voce)


def togli(compito, voce):
    if voce.browser:
        _voce_web(voce).unlink(missing_ok=True)
    if voce.tipo == "flatpak":
        togli_flatpak(compito, voce.rif)
    elif voce.tipo == "web":
        _voce_web(voce).unlink(missing_ok=True)
    elif voce.tipo == "steam":
        togli_proton(compito, voce.rif)
    elif voce.tipo == "appimage":
        togli_appimage(voce)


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
    else:
        _apri(voce.rif, None, gettone)


def icona_da_flathub(app):
    """Il percorso dell'icona del programma, prendendola da Flathub la prima volta. None se non si può."""
    for locale in (Path("/var/lib/flatpak/appstream/flathub/x86_64/active/icons/128x128") / f"{app}.png", CACHE / f"{app}.png"):
        if locale.exists():
            return locale
    try:
        dati = _scarica(f"{ICONE_FLATHUB}{app}.png", 10)
    except (OSError, ValueError):
        return None
    if not dati.startswith(b"\x89PNG"):
        return None
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / f"{app}.png").write_bytes(dati)
    return CACHE / f"{app}.png"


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


def decodifica_video(testo=None):
    """Se una scheda video decodifica H.264 o H.265 con Vulkan, come vuole il programma di GeForce NOW. None = non si sa."""
    if testo is None:
        try:
            esito = subprocess.run(["vulkaninfo"], capture_output=True, text=True, errors="replace", timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return None
        testo = esito.stdout
        if esito.returncode and "GPU0" not in testo:
            return None
    return bool(re.search(r"\bVK_KHR_video_decode_h26[45]\b", testo))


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


def gia_attive():
    """[(titolo, spiegazione, c'è davvero)]: si guarda il sistema acceso, non quello che dovrebbe essere."""
    kernel = Path("/proc/sys/kernel/osrelease").read_text().strip()
    pausa = Path("/usr/lib/systemd/system/uupd.service.d/50-neferos.conf").exists()
    ntsync = Path("/dev/ntsync").exists()
    di_bazzite = "ogc" in kernel or "bazzite" in kernel
    return [
        ("Kernel per i giochi", kernel if di_bazzite else f"Questo non è quello di Bazzite: {kernel}", di_bazzite),
        ("NTSYNC", "I giochi per Windows si sincronizzano nel kernel, con meno scatti." if ntsync else "In questo avvio non è attivo.", ntsync),
        ("Aggiornamenti in pausa mentre giochi", "Ripartono da soli quando chiudi il gioco." if pausa else "Manca la regola di NeferOS.", pausa),
    ]


# Le stesse righe che scrivono i comandi di Bazzite "global-dlss" e "global-fsr4": così i due
# non si pestano i piedi. Valgono per tutti i giochi dal prossimo accesso.
AMBIENTE = {"dlss": ("99-proton-dlss.conf", "PROTON_DLSS_UPGRADE"), "fsr4": ("99-proton-fsr4.conf", "PROTON_FSR4_UPGRADE")}


def ambiente_acceso(cosa):
    nome, variabile = AMBIENTE[cosa]
    file = CONFIG / "environment.d" / nome
    return file.exists() and re.search(rf"^\s*{variabile}\s*=\s*\"?(?!0)\S", file.read_text(), re.M) is not None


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
    raise OSError(f"lo scheduler non si è {'acceso' if acceso else 'spento'}")


def accendi_vcache(compito, acceso):
    codice, testo = _comando(compito, "pkexec", "/usr/libexec/neferos-vcache", "--accendi" if acceso else "--spegni")
    if codice in (126, 127):
        raise Problema("Serve il permesso di un amministratore, e non è arrivato.")
    if codice:
        raise OSError(testo[-400:])
    subprocess.run(["systemctl", "--user", "daemon-reload"], check=False)


# I controlli di "ujust check-anticheat", con la stessa domanda in italiano e dove si rimedia
ANTICHEAT = {
    "Supported hardware": ("Dispositivo supportato", ""),
    "Secure Boot enabled": ("Secure Boot acceso", "bios"),
    "Only well-known Machine Owner Keys": ("Solo chiavi di firma conosciute", ""),
    "TPM 2.0": ("TPM 2.0 acceso", "bios"),
    "Measured boot": ("Avvio registrato dal TPM", "bios"),
    "Signed kernel": ("Kernel firmato", ""),
    "Signed kernel modules": ("Driver firmati", ""),
    "IOMMU enabled, passthrough disabled": ("IOMMU acceso", "qui"),
    "Kernel lockdown integrity mode": ("Kernel protetto dalle modifiche", "qui"),
    "Kexec disabled": ("Cambio di kernel al volo bloccato", "qui"),
    "BPF LSM active": ("Controllo di sicurezza BPF attivo", ""),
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
            raise Problema("Il controllo chiede la password di un amministratore, e non è arrivata.")
        raise OSError((esito.stderr or esito.stdout).strip()[-400:] or "nessuna risposta")
    return righe
