"""Le voci del Portale di Bazzite: si leggono dal suo file a ogni apertura, e si fanno girare con i suoi stessi comandi.

I comandi quasi mai fanno domande, se si dice già cosa scegliere. Quindi girano qui dietro, e l'eventuale password la chiede
la finestra (vedi Sportello). Quelli che hanno bisogno di parlare con la persona si aprono in un terminale, con neferos-lavoro.
"""

import contextlib
import json
import os
import re
import signal
import socket
import subprocess
import tempfile
import threading
from dataclasses import dataclass, field
from pathlib import Path

import yaml

import sistema
from lingua import dico
from voci import FATTE_DA_NOI, SOLITE, STATI, Bazzite, di_bazzite

FILE = Path("/usr/share/yafti/yafti.yml")
RICETTE = Path("/usr/share/ublue-os/just")
BREW = Path("/home/linuxbrew/.linuxbrew")
TOLTO = {"uninstall", "not-installed", "disable", "remove", "off"}  # gli stati che vogliono dire "non c'è" o "è spento"
COPPIE = (("enable", "disable"), ("add", "remove"), ("create", "remove"))  # le scelte che diventano un interruttore

# Quello che i comandi aggiungono per chi li guarda in un terminale: una finestrella prima, e "premi Invio" dopo
FINESTRELLA = re.compile(r"^yad\b.*?(?:--button=\S*\"[^\"]*\"\S*|--button=\"[^\"]*\")\s*&&\s*", re.S)
PREMI_INVIO = re.compile(r";\s*status=\$\?;\s*echo;.*$", re.S)
NEL_VUOTO = re.compile(r"\s*>&\s*/dev/null\s*$")


@dataclass
class Azione:
    """Una voce pronta da usare: i testi sono i nostri, i comandi di Bazzite."""
    voce: Bazzite
    comando: str = ""                              # per le voci che fanno una cosa sola
    opzioni: dict = field(default_factory=dict)    # nome della scelta: (cosa c'è scritto, comando)
    stato: str = ""                                # il comando che dice com'è adesso

    @property
    def id(self):
        return self.voce.id

    @property
    def tipo(self):
        nomi = set(self.opzioni)
        if self.leva and self.si_legge and not self.voce.terminale:
            return "leva"
        if "install" in nomi and self.stato and "install" not in self.voce.stati:
            return "programma"
        return "scelta" if nomi else "programma" if self.cask else "comando"

    @property
    def si_legge(self):
        """Se di questa voce si può sapere com'è adesso."""
        return bool(self.stato or self.cask or self.id in LI_GUARDIAMO_NOI)

    @property
    def modi(self):
        """Le scelte che dicono com'è: ce n'è una alla volta, e nel menu quella di adesso ha il segno."""
        return [nome for nome in self.opzioni if self.si_legge and nome not in self.voce.fa]

    def dice(self, valore):
        """Com'è adesso, con le parole da mostrare: sul pulsante, e nel menu accanto al segno. "" se non si sa."""
        return self.voce.stati.get(valore) or STATI.get(valore) or (self.opzioni[valore][0] if valore in self.modi else "")

    @property
    def leva(self):
        """La scelta che accende e quella che spegne, se ci sono."""
        return next((c for c in COPPIE if set(c) <= set(self.opzioni)), None)

    @property
    def cask(self):
        """Il nome del programma, se lo installa Homebrew."""
        trovato = re.search(r"brew install --cask (\S+)", self.comando)
        return trovato[1] if trovato else ""


def _pulisci(comando):
    comando = FINESTRELLA.sub("", comando.strip())
    return NEL_VUOTO.sub("", PREMI_INVIO.sub("", comando)).strip()


def _ricette():
    """I nomi dei comandi "ujust" che ci sono davvero: quelli per Steam Deck, qui, mancano."""
    nomi = set()
    for file in RICETTE.glob("*.just"):
        nomi.update(re.findall(r"^(?:alias\s+)?@?([A-Za-z][\w-]*)(?=[\s:])", file.read_text(encoding="utf-8", errors="replace"), re.M))
    return nomi


def _righe(file):
    """Le voci del Portale di Bazzite. Nessuna se un giorno le scrive in un altro modo."""
    with contextlib.suppress(OSError, yaml.YAMLError, KeyError, TypeError, AttributeError):
        return [riga for schermata in yaml.safe_load(file.read_text(encoding="utf-8"))["screens"] for riga in schermata.get("actions", ())]
    return []


def titoli(file=FILE):
    """{nome: come la chiama Bazzite}."""
    return {riga.get("id"): riga.get("title") for riga in _righe(file) if isinstance(riga, dict)}


def leggi(file=FILE):
    """{nome: Azione} di tutte le voci di Bazzite che su questo PC si possono usare."""
    nostre, ricette, azioni = {v.id: v for v in di_bazzite()}, _ricette(), {}

    def c_e(comando):
        return all(r in ricette for r in re.findall(r"\bujust ([\w-]+)", comando))

    for riga in _righe(file):
        with contextlib.suppress(KeyError, TypeError, AttributeError):  # una scritta in un modo che non conosciamo non toglie le altre
            nome = riga.get("id") or riga["title"]
            if nome in FATTE_DA_NOI:
                continue
            voce = nostre.get(nome) or Bazzite(nome, riga["title"], riga.get("description", ""), dico("Avvia"), terminale=True)
            opzioni = {}
            for scelta in riga.get("options") or ():
                comando = _pulisci(scelta["script"])
                chiave = "uninstall" if comando.endswith(" uninstall") else scelta["id"]
                if c_e(comando):
                    opzioni[chiave] = (voce.opzioni.get(chiave) or SOLITE.get(chiave) or scelta["label"], comando)
            azione = Azione(voce, _pulisci(riga.get("script") or ""), opzioni, (riga.get("status_script") or "").strip())
            if azione.opzioni or azione.comando and c_e(azione.comando):
                azioni[nome] = azione
    return azioni


def novita(azioni):
    """Quelle che Bazzite ha aggiunto dopo di noi."""
    nostre = {v.id for v in di_bazzite()}
    return [a.voce for nome, a in azioni.items() if nome not in nostre]


class Sportello:
    """Dove sudo viene a chiedere la password. Senza un terminale la chiede al programma scritto in SUDO_ASKPASS: il nostro bussa
    qui, e la domanda la fa la finestra del Portale. La cartella la può aprire solo questa persona."""

    chiedi = None  # la mette il Portale: riceve True se la password di prima non andava, e restituisce la password o None

    def __enter__(self):
        self.cartella = tempfile.TemporaryDirectory(prefix="neferos-", dir=os.environ.get("XDG_RUNTIME_DIR"))
        self.porta = socket.socket(socket.AF_UNIX)
        self.porta.bind(f"{self.cartella.name}/porta")
        self.porta.listen()
        threading.Thread(target=self._giro, daemon=True).start()
        return self

    def __exit__(self, *_):
        self.porta.close()
        self.cartella.cleanup()

    def _giro(self):
        prima = None
        while True:
            try:
                filo, _chi = self.porta.accept()
            except OSError:
                return  # finito
            with filo:
                # Lo stesso sudo che torna vuol dire password sbagliata. Un altro è solo il passaggio successivo
                sudo = filo.recv(32)
                password = Sportello.chiedi and Sportello.chiedi(sudo == prima)
                prima = sudo
                if password:
                    with contextlib.suppress(OSError):
                        filo.sendall(password.encode() + b"\n")

    def ambiente(self):
        return {**os.environ, "SUDO_ASKPASS": "/usr/libexec/neferos-password", "NEFEROS_SPORTELLO": f"{self.cartella.name}/porta",
                "DISPLAY": os.environ.get("DISPLAY") or ":0"}  # sudo prova la strada della finestra solo se vede uno schermo


def _guscio(comando):
    return ["bash", "--noprofile", "--norc", "-lc", comando]


def _terminale_ricco():
    """Il comando di Bazzite aggiunge una riga al file della shell di chi lo lancia."""
    shell = Path(os.environ.get("SHELL") or "/bin/bash").name
    file = {"fish": sistema.CONFIG / "fish/config.fish", "zsh": Path(os.environ.get("ZDOTDIR") or Path.home()) / ".zshrc"}.get(shell, Path.home() / ".bashrc")
    try:
        return "enable" if "source /usr/share/bazzite-cli/bling." in file.read_text(encoding="utf-8", errors="replace") else "disable"
    except OSError:
        return "disable"


ASTERISCHI = sistema.CONFIG / "neferos/asterischi"


def _asterischi():
    """Dove sta scritto lo può leggere solo root: vale l'ultima scelta fatta da qui. All'inizio sono nascosti."""
    try:
        return ASTERISCHI.read_text().strip()
    except OSError:
        return "off"


# Quelle di cui Bazzite non dice com'è adesso
LI_GUARDIAMO_NOI = {
    "global-dlss": lambda: "enable" if sistema.ambiente_acceso("dlss") else "disable",
    "bazzite-cli": _terminale_ricco,
    "password-asterisks": _asterischi,
    "waydroid": lambda: "pronto" if os.path.exists("/var/lib/waydroid/waydroid.cfg") else "vuoto",
}

# Certe voci preparano la versione che parte al prossimo riavvio, e fino ad allora Bazzite risponde com'è quella accesa. Quello che la
# persona ha già scelto si segna qui, insieme all'accensione in cui l'ha fatto: dopo il riavvio non vale più
ATTESE = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "neferos/dal-riavvio.json"


def _accensione():
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()


def _attese():
    try:
        segnate = json.loads(ATTESE.read_text())
        return segnate["scelte"] if segnate["accensione"] == _accensione() else {}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def dal_riavvio(azione):
    """La scelta già fatta, che però vale dal prossimo riavvio. "" se non ce n'è."""
    return _attese().get(azione.id, "") if azione.voce.riavvio else ""


def _segna(azione, scelta):
    scelte = {**_attese(), azione.id: scelta}
    ATTESE.parent.mkdir(parents=True, exist_ok=True)
    ATTESE.write_text(json.dumps({"accensione": _accensione(), "scelte": {nome: valore for nome, valore in scelte.items() if valore}}))


def _pronta():
    """L'impronta della versione che parte al prossimo riavvio, o "" se è quella accesa."""
    try:
        prima = json.loads(subprocess.run(["rpm-ostree", "status", "--json"], capture_output=True, text=True, timeout=30).stdout)["deployments"][0]
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, IndexError):
        return ""
    return "" if prima.get("booted") else str(prima.get("id"))


def stato(azione):
    """Com'è adesso: il nome di una delle opzioni, oppure "" se non si sa."""
    if azione.cask:
        return "install" if (BREW / "Caskroom" / azione.cask).exists() else "uninstall"
    if azione.id in LI_GUARDIAMO_NOI:
        return LI_GUARDIAMO_NOI[azione.id]()
    if not azione.stato:
        return ""
    try:
        esito = subprocess.run(_guscio(azione.stato), capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL, start_new_session=True)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return next((r.strip() for r in esito.stdout.splitlines() if r.strip()), "") if esito.returncode == 0 else ""


def installato(valore):
    return bool(valore) and valore not in TOLTO


def esegui(compito, comando):
    """Fa girare un comando e aspetta quanto serve, password compresa. Restituisce quello che ha scritto."""
    compito.avanti(None, dico("Lavoro"))
    with tempfile.TemporaryFile() as uscita, Sportello() as sportello:
        processo = subprocess.Popen(_guscio(comando), stdin=subprocess.DEVNULL, stdout=uscita, stderr=subprocess.STDOUT, env=sportello.ambiente(), start_new_session=True)
        while processo.poll() is None:
            if compito.annulla.is_cancelled():
                os.killpg(processo.pid, signal.SIGTERM)
                processo.wait()
                raise sistema.Annullato
            try:
                processo.wait(0.2)
            except subprocess.TimeoutExpired:
                pass
        uscita.seek(0)
        testo = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\(B|\r", "", uscita.read().decode(errors="replace")).strip()
    if processo.returncode:
        if processo.returncode in (126, 127) and "authoriz" in testo or re.search(r"password (is|was) required|no password was provided|incorrect password|dismissed|not authorized", testo, re.I):
            raise sistema.Problema(dico("Serve la password di un amministratore, e non è arrivata."))
        raise OSError(testo[-600:] or dico("codice {0}", processo.returncode))
    return testo


# Certe ricette cercano il desktop in ~/Desktop, che in italiano si chiama ~/Scrivania. Quella che ci scarica un programma lo trova lì
# finché lavora. Le icone di Steam le toglie il servizio di ogni accesso, che con la nostra aggiunta guarda nella cartella vera
CORREZIONI = {
    ("waydroid", "helper"): lambda ricetta: '[ -e ~/Desktop ] || { ln -s "$(xdg-user-dir DESKTOP)" ~/Desktop && trap "rm ~/Desktop" EXIT; }\n' + ricetta,
    ("steam-icons", "remove"): lambda _ricetta: "systemctl --user start steam-icons-cleanup.service",
}


def comando(azione, scelta=""):
    """Quello che si lancia per una scelta, o per una voce che fa una cosa sola."""
    ricetta = azione.opzioni[scelta][1] if scelta and not azione.cask else azione.comando
    return CORREZIONI.get((azione.id, scelta), lambda com_e: com_e)(ricetta)


def fai(compito, azione, scelta=""):
    """Esegue una voce, e poi guarda se è cambiato davvero qualcosa: certi comandi rinunciano senza dirlo."""
    if azione.cask:
        ricetta = azione.comando if scelta == "install" else f'eval "$({BREW}/bin/brew shellenv)" && brew uninstall --cask {azione.cask}'
        if not (BREW / "bin/brew").exists():
            raise sistema.Problema(dico("Homebrew non è ancora pronto su questo PC. Si prepara da solo al primo avvio: riprova fra qualche minuto."))
    else:
        ricetta = comando(azione, scelta)
    prima, aspettava = (_pronta(), dal_riavvio(azione)) if azione.voce.riavvio else ("", "")
    testo = esegui(compito, ricetta)
    if azione.id == "password-asterisks":
        ASTERISCHI.parent.mkdir(parents=True, exist_ok=True)
        ASTERISCHI.write_text(scelta)
    if scelta not in azione.modi:
        return
    adesso = stato(azione)
    fatto = not adesso or (installato(adesso) != (scelta in TOLTO) if scelta in {"install", "uninstall", *sum(COPPIE, ())} else adesso == scelta)
    if azione.voce.riavvio:
        preparata = _pronta() != prima
        if fatto and aspettava and not preparata:
            # Il comando guarda solo la versione accesa, e quella pronta per il riavvio non l'ha toccata
            raise sistema.Problema(dico("La scelta precedente vale dal prossimo riavvio. Riavvia, poi potrai cambiarla."))
        if fatto or preparata:
            _segna(azione, "" if fatto else scelta)
            return
    if not fatto:
        raise OSError(testo[-600:] or dico("nessuna risposta"))


def in_terminale(titolo, comando):
    """Apre il terminale del desktop. Restituisce il processo: quando finisce, la persona ha chiuso."""
    return subprocess.Popen(["xdg-terminal-exec", "--app-id=org.neferos.Portale", f"--title={titolo}", "--", "/usr/libexec/neferos-lavoro", titolo, comando],
                            start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
