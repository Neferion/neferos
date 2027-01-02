"""La guida ai giochi, senza interfaccia: la scarica, sa quali giochi ha Steam su questo PC e trasforma i conti in consigli.

Il file arriva intero, così nessuno viene a sapere quali giochi ci sono qui. Lo ricostruisce GitHub ogni giorno, da fonti
aperte: come è fatto e con quali regole sta in guida/costruisci.py, nel progetto. Questo modulo non usa la grafica né il
resto del Gaming Center, perché serve anche agli avvisi (vedi avvisi.py).
"""

import gzip
import json
import os
import re
import time
import unicodedata
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from lingua import dico, ordinale

INDIRIZZO = "https://raw.githubusercontent.com/Neferion/neferos/guida/guida.json.gz"
VOTO = "https://www.protondb.com/api/v1/reports/summaries/{}.json"
FORMATO = 1
CACHE = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "neferos-gaming-center"
FILE = CACHE / "guida.json.gz"
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
STEAM = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "Steam"

MESI = dico("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre").split()
PROTON = {"valve": dico("il Proton di Valve"), "ge": "GE-Proton", "exp": "Proton Experimental", "dw": "DW-Proton"}
DOVE = dico("In Steam: tasto destro sul gioco, Proprietà, Compatibilità.")
# Le opzioni di avvio della guida finiscono in un comando di Steam, e la guida arriva da Internet: passa solo una variabile con un valore
# semplice, o qualche parola per il gioco. Niente che una shell possa prendere per un altro comando
SICURA = {"prima": re.compile(r'[A-Za-z_][A-Za-z0-9_]*=(""|[\w.:,+-]*)', re.A), "dopo": re.compile(r"[-/+]?[\w.:=,+/-]+( [\w.:=,+/-]+)*", re.A)}
META = 50  # le opzioni che usa almeno questa percentuale di chi ci gioca si accendono da sole. Le altre si vedono, spente
# Quello che Valve ha sistemato, nelle parole con cui se ne accorge chi gioca
GUASTI = {"avvio": dico("l'avvio, che a volte non riusciva"), "chiusure": dico("delle chiusure improvvise"), "online": dico("l'online"), "video": dico("i filmati"),
          "audio": dico("l'audio"), "comandi": dico("controller, mouse o tastiera"), "scatti": dico("degli scatti"), "grafica": dico("dei difetti nella grafica")}
VOTI = {"platinum": dico("Platino"), "gold": dico("Oro"), "silver": dico("Argento"), "bronze": dico("Bronzo"), "borked": dico("Non funziona"), "native": dico("Fatto anche per Linux")}


# --- Il file -----------------------------------------------------------------------------------


def aggiorna(ore=6):
    """Scarica la guida se quella che c'è ha più di qualche ora. Senza rete resta quella di prima, e va bene così."""
    if FILE.exists() and time.time() - FILE.stat().st_mtime < ore * 3600:
        return
    segno = FILE.with_suffix(".etag")
    richiesta = urllib.request.Request(INDIRIZZO, headers={"User-Agent": "NeferOS-Gaming-Center"})
    if FILE.exists() and segno.exists():
        richiesta.add_header("If-None-Match", segno.read_text())
    try:
        with urllib.request.urlopen(richiesta, timeout=30) as risposta:
            dati = risposta.read()
            etichetta = risposta.headers.get("ETag") or ""
    except urllib.error.HTTPError as errore:
        if errore.code != 304:
            raise
        os.utime(FILE)  # è ancora l'ultima: se ne riparla fra qualche ora
        return
    if json.loads(gzip.decompress(dati)).get("formato") != FORMATO:
        return  # un NeferOS più vecchio della guida tiene quella che sa leggere
    CACHE.mkdir(parents=True, exist_ok=True)
    nuovo = FILE.with_suffix(".nuovo")
    nuovo.write_bytes(dati)
    nuovo.replace(FILE)
    segno.write_text(etichetta)


def leggi():
    """La guida pronta da usare, o None se su questo PC non è mai arrivata."""
    try:
        aggiorna()
    except (OSError, ValueError):
        pass
    try:
        return Guida(json.loads(gzip.decompress(FILE.read_bytes())))
    except (OSError, ValueError):
        return None


def semplice(testo):
    testo = unicodedata.normalize("NFKD", testo).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", testo.replace("'", "")).split())


class Guida:
    def __init__(self, dati):
        self.dati = dati
        # Quelli fuori da Steam non hanno segnalazioni da contare, ma sono giochi online come Fortnite: valgono come uno conosciuto
        self.nomi = [(semplice(voce["t"]), voce.get("u", 0 if dove == "steam" else 30), chiave) for dove in ("altri", "steam") for chiave, voce in dati[dove].items()]

    def voce(self, chiave, nome=""):
        """Quello che si sa di un gioco: la chiave è il numero su Steam, o il nome semplificato per gli altri."""
        return self.dati["steam"].get(chiave) or self.dati["altri"].get(chiave) or {"t": nome, "e": "poche", "p": "valve" if chiave.isdigit() else ""}

    def cerca(self, testo, quanti=9):
        """Le chiavi dei giochi che corrispondono, dai più giocati. Chi comincia così vale di più, ma non abbastanza da mettere
        un gioco che conoscono in tre davanti a quello che cercano tutti: con "cyber" il primo è Cyberpunk 2077."""
        testo = semplice(testo)
        testo = self.dati["alias"].get(testo) or " ".join(self.dati["alias"].get(p, p) for p in testo.split())
        parole = testo.split()
        if not parole or len(testo) < 2:
            return []
        trovati = []
        for nome, quante, chiave in self.nomi:
            if all(p in nome for p in parole) and not PER_ADULTI.search(nome):
                intero, dentro = f" {nome} ", all(f" {p}" in f" {nome}" for p in parole)
                peso = 8 if intero.startswith(f" {testo} ") else 4 if nome.startswith(testo) else 2 if f" {testo} " in intero else 1 if dentro else 0.05
                trovati.append((nome != testo, -(quante + 1) * peso, nome, chiave))
        # Su Steam lo stesso titolo può avere più numeri, per le prove e le edizioni: basta quello con cui giocano tutti
        per_nome = {}
        for *_ordine, nome, chiave in sorted(trovati):
            per_nome.setdefault(nome, chiave)
        return list(per_nome.values())[:quanti]


# Su Steam si vedono solo se uno li ha attivati: qui non devono saltar fuori cercando altro. Quelli installati si vedono
PER_ADULTI = re.compile(r"\b(sex\w*|hentai|porn\w*|nsfw|milfs?|futa\w*|nude|boobs?|erotic\w*)\b")


# --- Quello che c'è su questo PC ---------------------------------------------------------------


def librerie():
    """Le cartelle steamapps di Steam, su tutti i dischi."""
    trovate = [STEAM / "steamapps"]
    try:
        testo = (trovate[0] / "libraryfolders.vdf").read_text(errors="replace")
    except OSError:
        return trovate
    for percorso in re.findall(r'"path"\s+"((?:[^"\\]|\\.)*)"', testo):
        cartella = Path(percorso.replace("\\\\", "\\")) / "steamapps"
        if cartella.is_dir() and not any(cartella.samefile(c) for c in trovate if c.exists()):
            trovate.append(cartella)
    return trovate


@dataclass(frozen=True)
class Installato:
    nome: str
    arriva: bool    # si sta ancora scaricando
    giocato: bool   # è già stato aperto almeno una volta
    quando: float   # quando Steam ha toccato la sua scheda
    spazio: int     # quanti byte occupa
    ultima: int     # l'ultima partita, 0 se non si sa


def di_steam():
    """{numero: Installato} dei giochi di Steam, anche di quelli ancora in arrivo. Le schede di Steam si leggono soltanto."""
    giochi = {}
    for cartella in librerie():
        for file in cartella.glob("appmanifest_*.acf"):
            try:
                campi = dict(re.findall(r'^\s*"(appid|name|StateFlags|LastPlayed|SizeOnDisk)"\s+"(.*)"\s*$', file.read_text(errors="replace"), re.M))
                quando = file.stat().st_mtime
            except OSError:
                continue
            nome = " ".join(re.sub(r"[™®©]", " ", campi.get("name", "")).replace(" :", ":").split())
            if campi.get("appid", "").isdigit() and nome and not re.match(r"Proton\b|Steam Linux Runtime|Steamworks Common", nome):
                stato = campi.get("StateFlags", "4")
                giocato = campi.get("LastPlayed", "0") != "0" or (cartella / f"compatdata/{campi['appid']}/pfx").exists()
                spazio, ultima = (int(campi.get(campo, "")) if campi.get(campo, "").isdigit() else 0 for campo in ("SizeOnDisk", "LastPlayed"))
                giochi[campi["appid"]] = Installato(nome, not (stato.isdigit() and int(stato) & 4), giocato, quando, spazio, ultima)
    return giochi


def copertina(numero):
    """L'immagine larga del gioco che Steam tiene già sul disco, se c'è."""
    dove = STEAM / "appcache/librarycache"
    for modello in (f"{numero}/library_header.jpg", f"{numero}/header.jpg", f"{numero}/*/library_header.jpg", f"{numero}/*/header*.jpg", f"{numero}_header.jpg"):
        if trovata := next(iter(sorted(dove.glob(modello))), None):
            return trovata
    return None


def voto_di_oggi(numero):
    """(voto, quante segnalazioni) che ProtonDB dà in questo momento, o None. Si chiede solo aprendo la scheda di un gioco."""
    richiesta = urllib.request.Request(VOTO.format(int(numero)), headers={"User-Agent": "NeferOS-Gaming-Center"})
    try:
        with urllib.request.urlopen(richiesta, timeout=8) as risposta:
            esito = json.loads(risposta.read())
        voto = VOTI.get(esito.get("tier")) or VOTI.get(esito.get("provisionalTier"))
        return (voto, int(esito.get("total") or 0)) if voto else None
    except (OSError, ValueError, TypeError, AttributeError):
        return None


# --- Dai conti alle parole ---------------------------------------------------------------------


@dataclass
class Consiglio:
    stato: str
    titolo: str
    testo: str
    proton: tuple = ()                            # quale, titolo, spiegazione; vuoto se non c'è da scegliere
    versione: str = ""                            # se è uno vecchio, quale
    forza: bool = False                           # c'è la versione per Linux, ma va meglio quella per Windows
    opzioni: list = field(default_factory=list)   # [(dove va, come si scrive, cosa fa, quando serve, percentuale di chi la usa)]
    sapere: list = field(default_factory=list)    # [(titolo, spiegazione, è una cosa a cui stare attenti)]
    se_no: str = "ge"                             # quale Proton provare se con questo non parte
    serve: bool = False                           # c'è davvero qualcosa da fare prima di giocarci

    @property
    def breve(self):
        """Il consiglio in tre parole, per gli elenchi."""
        if self.proton and (self.proton[0] not in ("valve", "linux") or self.forza) and self.stato in ("mano", "nuovo"):
            return self.proton[1]
        return dico("Gira quasi sempre") if self.stato == "mano" and not self.serve else BREVI[self.stato]


BREVI = {"bene": dico("Gira"), "mano": dico("Con un accorgimento"), "capricci": dico("Fa i capricci"), "no": dico("Di solito non gira"), "blocco": dico("Bloccato dall'anti-cheat"),
         "solo": dico("Da soli sì, online no"), "online": dico("Online non dovrebbe andare"), "nuovo": dico("Giocabile da poco"), "poche": dico("Se ne sa poco")}


def mese(testo):
    anno, numero = testo.split("-")[:2]
    return f"{MESI[int(numero) - 1]} {anno}"


def giorno(testo):
    anno, numero, giorno_ = testo.split("-")
    return f"{ordinale(int(giorno_))} {MESI[int(numero) - 1]}" + ("" if anno == time.strftime("%Y") else f" {anno}")


def su(coppia):
    return dico("{0} su {1}", *coppia)


def funziona(coppia):
    si, tutti = coppia
    if not si:
        return dico("Non funziona a nessuno dei {0} che l'hanno provato.", tutti)
    return dico("Funziona a {0} giocatore su {1}." if si == 1 else "Funziona a {0} giocatori su {1}.", si, tutti)


def quota(coppia):
    return coppia[0] / coppia[1] if coppia and coppia[1] else 0


def consiglio(voce, guida, marca=""):
    """Cosa dire di un gioco. marca è quella della scheda video di questo PC: nvidia, amd, o niente se non si sa."""
    stato, numeri = voce["e"], voce.get("g")
    quale = voce.get("p", "") if stato not in ("blocco", "online") else ""
    c = Consiglio(stato, "", "", proton=_proton(voce, quale), versione=voce.get("pv", ""), forza=quale == "valve" and bool(voce.get("k")),
                  opzioni=_opzioni(voce, guida, marca) if quale else [], sapere=_sapere(voce, guida, marca))
    c.se_no = "exp" if quale == "ge" else "ge"
    c.serve = quale not in ("", "valve", "linux") or c.forza or bool(necessarie(c)) or "nota" in voce or not numeri
    conti = dico("{0} L'ultima segnalazione è di {1}.", funziona(numeri), mese(voce['q'])) if numeri else ""
    c.titolo = {
        "bene": dico("Gira senza toccare niente") if numeri else dico("Gira su Linux"),
        "mano": dico("Gira, con un accorgimento") if c.serve else dico("Gira, ma non sempre al primo colpo"),
        "capricci": dico("Fa i capricci"),
        "no": dico("Di solito non gira"),
        "blocco": dico("Su Linux non si può giocare"),
        "solo": dico("Da soli sì, online no"),
        "online": dico("L'online non dovrebbe andare"),
        "nuovo": dico("Giocabile da poco"),
        "poche": dico("Se ne sa poco") if numeri else dico("Nessuna notizia"),
    }[stato]
    anticheat = voce.get("a", ["", "", ""])
    if stato == "blocco":
        c.testo = dico("Il suo anti-cheat non accetta Linux, e nessuna impostazione lo cambia.") if anticheat[0] == "denied" else \
            dico("Il suo anti-cheat non funziona su Linux, e nessuna impostazione lo cambia.")
    elif stato == "solo":
        c.testo = dico("Il suo anti-cheat blocca l'online su Linux. {0}", conti)
    elif stato == "online":
        c.testo = dico("Il suo anti-cheat su Linux non funziona. Se ha una parte da giocare da soli, quella può andare.")
    elif stato == "nuovo":
        c.testo = dico("Valve l'ha sistemato in Proton Experimental, nella versione del {0}.", giorno(guida.dati['experimental']))
    elif stato == "poche":
        c.testo = (conti or dico("Nessuno ha raccontato com'è su Linux.")) + dico(" Provalo lo stesso: la maggior parte dei giochi parte da sola.")
    else:
        c.testo = conti
    if numeri and _mesi_fa(voce["q"]) > 24 and stato in ("capricci", "no"):
        c.testo += dico(" Da allora Proton è migliorato molto: prova.")
    c.testo = c.testo.strip()
    return c


def _mesi_fa(testo):
    anno, numero = map(int, testo.split("-")[:2])
    return (time.localtime().tm_year - anno) * 12 + time.localtime().tm_mon - numero


def _proton(voce, quale):
    if not quale:
        return ()
    versioni = voce.get("v", {})
    if quale == "linux":
        return quale, dico("La versione per Linux"), dico("C'è, e Steam usa quella da solo.")
    if quale == "valve":
        if voce.get("k"):
            return quale, dico("Usa Proton"), dico("Steam sceglierebbe la versione per Linux, che va peggio: funziona a {0}.", su(versioni['linux']))
        return quale, dico("Il Proton di Steam"), dico("Non devi scegliere niente, ci pensa lui.")
    testo = ""
    if versioni.get(quale) and versioni.get("valve") and quota(versioni[quale]) > quota(versioni["valve"]) + 0.1:
        testo = dico("Funziona a {0}, con quello di Valve a {1}.", su(versioni[quale]), su(versioni['valve']))
    if quale == "dw":
        testo = dico("{0} È fatto da appassionati per i giochi come questo, e si installa con ProtonPlus.", testo).strip()
    return quale, dico("Usa {0}", _nome(voce, quale)), testo


def _nome(voce, quale):
    return f"Proton {voce['pv']}" if quale == "vecchio" else PROTON[quale]


def sicura(dove, scritta):
    return dove in SICURA and SICURA[dove].fullmatch(scritta) is not None


def _opzioni(voce, guida, marca):
    elenco = []
    for numero, scritta, percento in voce.get("o", ()):
        dove, per_marca, titolo, testo = guida.dati["opzioni"][numero]
        if per_marca in ("", marca):
            elenco.append((dove, scritta, dico(titolo), dico(testo), percento))
    elenco += [(dove, scritta, dico(titolo), dico(testo), 0) for dove, scritta, titolo, testo in voce.get("mie", ())]
    return [opzione for opzione in elenco if sicura(*opzione[:2])]


def _sapere(voce, guida, marca):
    righe = []
    if voce.get("c"):
        righe.append((dico("Da poco va peggio") if voce["c"] < 0 else dico("Da poco va meglio"), dico("I consigli guardano solo gli ultimi due mesi."), voce["c"] < 0))
    if (online := voce.get("l")) and voce["e"] != "blocco":
        bene = quota(online)
        righe.append((dico("Online"), dico("Va bene a {0}." if bene > 0.8 else "Con qualche problema: va bene a {0}." if bene > 0.55 else "Spesso non va: va bene a {0}.", su(online)), bene <= 0.55))
    stato, nomi, _pagina = voce.get("a", ("", "", ""))
    if testo := {
        "supported": dico("Chi fa il gioco ha acceso il supporto per Linux."),
        "running": dico("Oggi funziona, ma chi fa il gioco non lo garantisce."),
        "planned": dico("Il supporto per Linux è stato annunciato, e non è ancora arrivato."),
        "denied": dico("Chi fa il gioco non ha voluto Linux: l'online può non andare."),
        "broken": dico("Risulta che su Linux non funzioni: l'online può non andare."),
    }.get(stato):
        male = stato in ("planned", "denied", "broken")
        # Il blocco è già nel titolo. E se l'online va, o ne parla la nota, l'elenco degli anti-cheat è rimasto indietro
        if voce["e"] not in ("blocco", "online") and not (male and (quota(voce.get("l")) > 0.8 or "nota" in voce)):
            righe.append((f"Anti-cheat: {nomi}", testo, male))
    if marche := voce.get("m"):
        peggio = min(marche, key=lambda m: quota(marche[m]))
        nomi = {"nvidia": "NVIDIA", "amd": "AMD"}
        righe.append((dico("Con le schede {0} va peggio", nomi[peggio]), f"NVIDIA {su(marche['nvidia'])}, AMD {su(marche['amd'])}.", marca == peggio))
    if (novita := [GUASTI[n] for n in voce.get("n", ()) if n in GUASTI]) and voce["e"] not in ("blocco", "nuovo"):
        righe.append((dico("Appena sistemato in Proton Experimental"), dico("Nella versione del {0} Valve ha corretto {1}. Se ti capita, scegli quello.", giorno(guida.dati['experimental']), dico(' e ').join(novita[:2])), False))
    if voce.get("f") and voce["e"] not in ("blocco", "online"):
        recente = dico(", ritoccata il {0}", giorno(voce['f'])) if _mesi_fa(voce["f"]) < 4 else ""
        righe.append((dico("GE-Proton lo conosce"), dico("Ha una correzione fatta apposta per questo gioco{0}.", recente), False))
    return righe


def necessarie(c):
    """Le opzioni di avvio che servono quasi a tutti, come (dove, scritta). Se il gioco parte già da solo, nessuna."""
    return [(dove, scritta) for dove, scritta, _titolo, _testo, percento in c.opzioni if percento >= META and c.stato != "bene"]


def avviso(voce, guida, marca=""):
    """(titolo, testo) per chi ha appena cominciato a scaricarlo, o None se non c'è niente da sapere prima."""
    c = consiglio(voce, guida, marca)
    nome = voce["t"]
    if c.stato == "blocco":
        return dico("{0} su Linux non si può giocare", nome), dico("Lo blocca il suo anti-cheat, e nessuna impostazione lo cambia. Puoi fermare il download.")
    if c.stato == "no":
        return dico("{0} di solito non gira", nome), dico("{0} Guarda la guida prima di scaricarlo tutto.", funziona(voce['g']))
    if c.stato == "solo":
        return dico("{0}: online bloccato", nome), dico("Da soli si gioca. L'online no, per il suo anti-cheat.")
    if c.stato == "capricci":
        return dico("{0} fa i capricci", nome), dico("{0} Nella guida c'è cosa provare.", funziona(voce['g']))
    if c.forza:
        return dico("{0}: prima di giocare", nome), dico("Va meglio la versione per Windows. Conviene sceglierla adesso, prima che si scarichi tutto.")
    if c.stato in ("mano", "nuovo") and c.proton and c.proton[0] not in ("valve", "linux"):
        return dico("{0}: prima di giocare", nome), dico("Gli serve {0} al posto del Proton di Steam.", _nome(voce, c.proton[0]))
    if c.stato == "mano" and necessarie(c):
        return dico("{0}: prima di giocare", nome), dico("Gli serve un'opzione di avvio.")
    return None
