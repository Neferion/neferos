"""Steam: quale Proton e quali opzioni di avvio ha ogni gioco, letti e scritti nei suoi file.

Steam tiene tutto in memoria e riscrive i file quando si chiude: quello che si cambia mentre è aperto va perso. Perciò si
legge quando si vuole, e si scrive solo a Steam chiuso. Cambiano soltanto le righe che servono, il resto del file resta
identico: lo controlla _nuovo_testo() prima di toccare quello vero. Una copia di com'era resta in COPIE.
"""

import contextlib
import fcntl
import os
import re
import stat
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

from guida import STEAM, di_steam
from lingua import dico

CONFIG = STEAM / "config/config.vdf"
UTENTI = STEAM / "config/loginusers.vdf"
STRUMENTI = STEAM / "compatibilitytools.d"
COPIE = STEAM.parent / "neferos/steam"
PROTON = ("InstallConfigStore", "Software", "Valve", "Steam", "CompatToolMapping")
GIOCHI = ("UserLocalConfigStore", "Software", "Valve", "Steam", "apps")


class Problema(Exception):
    """Un errore già scritto in parole semplici, da mostrare così com'è."""


MAI_ENTRATO = dico("Apri Steam ed entra con il tuo account, poi riprova.")
STRANO = dico("Il file delle impostazioni di Steam non è fatto come mi aspettavo. Non ho cambiato niente.")


# --- Il formato dei file: "nome" "valore", oppure "nome" { altre voci } ------------------------

PEZZO = re.compile(r'"([^"\\]*(?:\\.[^"\\]*)*)"|[{}]|//[^\n]*|[^\s{}"]+', re.S)
SPECIALI = {"n": "\n", "t": "\t", "r": "\r"}


class Voce:
    """Una voce, e il punto del file in cui sta: un valore va da «da» ad «a», un blocco si chiude in «da»."""

    __slots__ = ("nome", "valore", "voci", "inizio", "fine", "da", "a")

    def __init__(self, nome, inizio):
        self.nome, self.inizio, self.valore, self.voci = nome, inizio, None, None

    def __getitem__(self, nome):
        """Una voce dentro questo blocco, o None. Steam non distingue maiuscole e minuscole."""
        trovate = [v for v in self.voci or () if v.nome.lower() == nome.lower()]
        if len(trovate) > 1:
            raise ValueError(dico("{0} c'è due volte", nome))
        return trovate[0] if trovate else None


def _leggi_virgolette(testo):
    return re.sub(r"\\(.)", lambda m: SPECIALI.get(m[1], m[1]), testo, flags=re.S) if "\\" in testo else testo


def _fra_virgolette(testo):
    for vero, scritto in (("\\", "\\\\"), ('"', '\\"'), *((v, f"\\{s}") for s, v in SPECIALI.items())):
        testo = testo.replace(vero, scritto)
    return f'"{testo}"'


def analizza(testo):
    """Il blocco che contiene tutto. ValueError se il file è rovinato o tagliato a metà."""
    radice, nome, letto = Voce("", 0), None, 0
    radice.voci, radice.da = [], len(testo)
    aperti = [radice]
    for pezzo in PEZZO.finditer(testo):
        parola = pezzo[0]
        if testo[letto:pezzo.start()].strip():
            raise ValueError(dico("non capisco il punto {0}", letto))
        letto = pezzo.end()
        if parola.startswith("//"):
            continue
        if parola == "{":
            if not nome:
                raise ValueError(dico("un blocco senza nome al punto {0}", pezzo.start()))
            nome.voci = []
            aperti.append(nome)
            nome = None
        elif parola == "}":
            if nome or len(aperti) == 1:
                raise ValueError(dico("una graffa di troppo al punto {0}", pezzo.start()))
            chiuso = aperti.pop()
            chiuso.da, chiuso.fine = pezzo.start(), pezzo.end()
        else:
            parola = _leggi_virgolette(pezzo[1]) if pezzo[1] is not None else parola
            if not nome:
                nome = Voce(parola, pezzo.start())
                aperti[-1].voci.append(nome)
            else:
                nome.valore, nome.da, nome.a, nome.fine = parola, *pezzo.span(), pezzo.end()
                nome = None
    if nome or len(aperti) > 1 or testo[letto:].strip():
        raise ValueError(dico("finisce a metà"))
    return radice


def _riga_intera(testo, voce):
    """Da dove a dove togliere una voce, con il suo rientro e il suo a capo."""
    inizio, fine = testo.rfind("\n", 0, voce.inizio) + 1, testo.find("\n", voce.fine) + 1 or len(testo)
    if testo[inizio:voce.inizio].strip() or testo[voce.fine:fine].strip():
        return voce.inizio, voce.fine
    return inizio, fine


def come_steam(albero, rientro=""):
    """Voci scritte come le scrive lui: un rientro per ogni livello, due fra il nome e il valore."""
    testo = ""
    for nome, dentro in albero.items():
        testo += f"{rientro}{_fra_virgolette(nome)}"
        testo += f"\n{rientro}{{\n{come_steam(dentro, rientro + '\t')}{rientro}}}\n" if isinstance(dentro, dict) else f"\t\t{_fra_virgolette(dentro)}\n"
    return testo


def modifica(testo, cambi):
    """Il testo con altri valori. cambi è {percorso: valore}, e None toglie la voce con tutto quello che ha dentro."""
    radice, tagli, da_aggiungere = analizza(testo), [], {}
    for percorso, valore in cambi.items():
        voce = radice
        for livello, nome in enumerate(percorso):
            if (dentro := voce[nome]) is None:
                break
            voce = dentro
        else:
            if valore is None:
                tagli.append((*_riga_intera(testo, voce), ""))
            elif voce.valore is None:
                raise ValueError(dico("{0} non è un valore", percorso[-1]))
            else:
                tagli.append((voce.da, voce.a, _fra_virgolette(valore)))
            continue
        if valore is None:
            continue
        if voce.voci is None or voce is radice:
            raise ValueError(dico("manca {0}", percorso[livello]))
        albero = da_aggiungere.setdefault(voce.da, (livello, {}))[1]
        for nome in percorso[livello:-1]:
            albero = albero.setdefault(nome, {})
        albero[percorso[-1]] = valore
    for graffa, (livello, albero) in da_aggiungere.items():
        riga = testo.rfind("\n", 0, graffa) + 1
        nuove = come_steam(albero, "\t" * livello)
        tagli.append((graffa, graffa, f"\n{nuove}") if testo[riga:graffa].strip() else (riga, riga, nuove))
    for da, a, nuovo in sorted(tagli, reverse=True):
        testo = testo[:da] + nuovo + testo[a:]
    return testo


def _valori(testo):
    """{percorso in minuscolo: [valori]} di tutto il file: di solito uno solo, ma se una voce è doppia si deve vedere."""
    valori, da_vedere = {}, [((), analizza(testo))]
    while da_vedere:
        percorso, blocco = da_vedere.pop()
        for voce in blocco.voci:
            qui = (*percorso, voce.nome.lower())
            if voce.voci is not None:
                da_vedere.append((qui, voce))
            else:
                valori.setdefault(qui, []).append(voce.valore)
    return valori


def _nuovo_testo(testo, cambi):
    """Come modifica(), ma si fida solo dopo aver riletto: quello che volevo c'è, e tutto il resto è rimasto uguale."""
    nuovo = modifica(testo, cambi)
    attesi = {tuple(n.lower() for n in percorso): valore for percorso, valore in cambi.items()}
    lunghezze = {len(p) for p in attesi}

    def altri(valori):
        return {p: v for p, v in valori.items() if not any(p[:n] in attesi for n in lunghezze)}

    dopo = _valori(nuovo)
    rimasti = {p[:n] for p in dopo for n in lunghezze}
    ci_sono = all(dopo.get(p) == [v] if v is not None else p not in rimasti for p, v in attesi.items())
    if not ci_sono or altri(_valori(testo)) != altri(dopo):
        raise ValueError(dico("il file nuovo non torna"))
    return nuovo


# --- Quello che c'è scritto adesso -------------------------------------------------------------


@dataclass
class Scelte:
    """Le scelte fatte in Steam. Mentre è aperto i file possono essere un po' indietro."""

    proton: dict = field(default_factory=dict)   # {numero: nome con cui Steam conosce quel Proton}; "0" vale per chi non ne ha uno suo
    opzioni: dict = field(default_factory=dict)  # {numero: riga}
    account: str = ""                            # di chi sono le opzioni: "" se nessuno è mai entrato
    minuti: dict = field(default_factory=dict)   # {numero: quanto ci ha giocato}


def _testo(file):
    # Un nome scritto male da qualche gioco non deve cambiare: i byte strani tornano nel file tali e quali
    return file.read_bytes().decode("utf-8", "surrogateescape")


def _dentro(file, percorso):
    """Le voci di un blocco di un file; nessuna se il file o il blocco non ci sono, o se il file è rovinato."""
    try:
        voce = analizza(_testo(file))
        for nome in percorso:
            voce = voce[nome]
        return voce.voci or []
    except (OSError, ValueError, TypeError, AttributeError):
        return []


def _opzioni_di(account):
    return STEAM / f"userdata/{account}/config/localconfig.vdf"


def _account():
    """Il numero di chi usa Steam su questo PC, quello della cartella userdata. Se sono in più, l'ultimo che è entrato."""
    trovati = []
    for utente in _dentro(UTENTI, ("users",)):
        with contextlib.suppress(ValueError, TypeError):
            # Nell'elenco c'è il numero lungo, nelle cartelle quello corto
            account = str(int(utente.nome) - 76561197960265728)
            campi = {v.nome.lower(): v.valore for v in utente.voci}
            if _opzioni_di(account).exists():
                trovati.append((campi.get("mostrecent") == "1", int(campi.get("timestamp") or 0), account))
    return max(trovati)[2] if trovati else solo_account()


def solo_account():
    """Il suo numero, se su questo PC in Steam è entrata una persona sola."""
    tutti = list(STEAM.glob("userdata/[1-9]*/config/localconfig.vdf"))
    return tutti[0].parent.parent.name if len(tutti) == 1 else ""


def _campo(voci, nome):
    """{numero del gioco: valore di quel campo}, per i giochi che ce l'hanno."""
    trovati = {}
    for gioco in voci:
        with contextlib.suppress(ValueError):
            if (campo := gioco[nome]) and campo.valore:
                trovati[gioco.nome] = campo.valore
    return trovati


def scelte():
    account = _account()
    giochi = _dentro(_opzioni_di(account), GIOCHI) if account else []
    minuti = {numero: int(quanti) for numero, quanti in _campo(giochi, "Playtime").items() if quanti.isdigit()}
    return Scelte(_campo(_dentro(CONFIG, PROTON), "name"), _campo(giochi, "LaunchOptions"), account, minuti)


def strumenti():
    """{nome con cui Steam lo conosce: cartella} dei Proton aggiunti a mano."""
    trovati = {}
    for foglio in STRUMENTI.glob("*/compatibilitytool.vdf"):
        for strumento in _dentro(foglio, ("compatibilitytools", "compat_tools")):
            trovati[strumento.nome] = foglio.parent
    return trovati


# --- Scrivere ----------------------------------------------------------------------------------


@contextlib.contextmanager
def da_solo():
    """Uno alla volta: la finestra e il servizio che prepara i giochi possono volerlo fare insieme."""
    COPIE.mkdir(parents=True, exist_ok=True, mode=0o700)
    with open(COPIE / ".blocco", "w") as blocco:
        fcntl.flock(blocco, fcntl.LOCK_EX)
        yield


def scrivi(proton, opzioni):
    """{numero: nome} e {numero: riga}. None toglie la scelta, e il gioco torna a quella di Steam. Va chiamata a Steam chiuso."""
    adesso = scelte()
    if opzioni and not adesso.account:
        raise Problema(MAI_ENTRATO)
    di_proton = {}
    for numero, nome in proton.items():
        if nome is None:
            di_proton[(*PROTON, numero)] = None
        else:
            di_proton[(*PROTON, numero, "name")] = nome
            if numero not in adesso.proton:
                di_proton |= {(*PROTON, numero, "config"): "", (*PROTON, numero, "priority"): "250"}
    di_avvio = {(*GIOCHI, numero, "LaunchOptions"): riga for numero, riga in opzioni.items()}
    # Prima si preparano tutti e due i testi: se uno non va, non cambia nemmeno l'altro
    pronti = [(file.resolve(), *_prepara(file, cambi)) for file, cambi in ((CONFIG, di_proton), (_opzioni_di(adesso.account), di_avvio)) if cambi]
    try:
        # Poi si scrivono tutti e due accanto a quelli veri, e solo alla fine ne prendono il posto: se manca lo spazio, non cambia niente
        for file, prima, dopo in pronti:
            _scrivi_accanto(file, prima, dopo)
        if aperto():
            raise Problema(dico("Steam si è riaperto proprio adesso. Riprova."))
        for file, _prima, _dopo in pronti:
            _accanto(file).replace(file)
    finally:
        for file, _prima, _dopo in pronti:
            _accanto(file).unlink(missing_ok=True)


def _prepara(file, cambi):
    try:
        prima = _testo(file)
        return prima, _nuovo_testo(prima, cambi)
    except FileNotFoundError:
        raise Problema(MAI_ENTRATO) from None
    except ValueError as errore:
        raise Problema(STRANO) from errore


def _accanto(file):
    return file.with_name(f".{file.name}.neferos")


def _scrivi_accanto(file, prima, dopo):
    """La copia di com'era e il file nuovo, che prenderà il posto di quello vero in un colpo solo: se va via la corrente, o c'è il vecchio o c'è il nuovo."""
    copia = COPIE / ("config.vdf" if file.name == "config.vdf" else f"localconfig-{file.parent.parent.name}.vdf")
    for arrivo, testo, permessi in ((copia, prima, 0o600), (_accanto(file), dopo, stat.S_IMODE(file.stat().st_mode))):
        with open(os.open(arrivo, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as uscita:
            uscita.write(testo.encode("utf-8", "surrogateescape"))
            os.fchmod(uscita.fileno(), permessi)
            os.fsync(uscita.fileno())


# --- Steam aperto o chiuso ---------------------------------------------------------------------


def _processi():
    """(programma, parole del comando) di quelli che questa persona può guardare."""
    for cartella in Path("/proc").glob("[0-9]*"):
        with contextlib.suppress(OSError):
            yield os.readlink(cartella / "exe").removesuffix(" (deleted)"), (cartella / "cmdline").read_bytes().decode(errors="replace").split("\0")


def aperto():
    """Vale anche mentre parte, si aggiorna o si sta chiudendo: finché ne resta un pezzo può ancora riscrivere i file."""
    casa = f"{STEAM.resolve()}/"
    avvio = {f"{casa}steam.sh", f"{STEAM}/steam.sh"}
    return any((programma.startswith(casa) and programma.endswith("/steam")) or not avvio.isdisjoint(parole[:3]) for programma, parole in _processi())


def gioco_acceso():
    """Il numero del gioco di Steam aperto in questo momento, o None."""
    for _programma, parole in _processi():
        if "SteamLaunch" in parole:
            return next((p.removeprefix("AppId=") for p in parole if p.startswith("AppId=")), "")
    gruppi = Path("/sys/fs/cgroup/user.slice").glob(f"user-{os.getuid()}.slice/user@{os.getuid()}.service/app.slice/app-steam-app*.scope")
    return next((g.name.removeprefix("app-steam-app").split("-")[0] for g in gruppi), None)


def in_uso(strumento):
    """Se c'è un gioco aperto con quel Proton, dentro o fuori da Steam."""
    return any(f"/{strumento}/" in parola for programma, parole in _processi() for parola in (programma, *parole))


def chiudi(pazienza=90):
    """Lo chiude come fa la voce Esci del suo menu, e aspetta che abbia finito di scrivere. Restituisce se era aperto."""
    if not aperto():
        return False
    if (numero := gioco_acceso()) is not None:
        gioco = di_steam().get(numero)
        raise Problema((dico("Stai giocando a {0}.", gioco.nome) if gioco else dico("C'è un gioco aperto.")) + dico(" Finisci con calma, poi riprova."))
    subprocess.Popen(["steam", "-shutdown"], start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fine = time.monotonic() + pazienza
    while time.monotonic() < fine:
        time.sleep(0.5)
        if not aperto():
            return True
    raise Problema(dico("Steam non si è chiuso. Chiudilo tu dal suo menu, poi riprova."))
