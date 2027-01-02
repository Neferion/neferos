"""Costruisce la guida ai giochi del Gaming Center: un file solo, con un consiglio per ogni gioco.

  python3 guida/costruisci.py guida.json.gz

Le fonti sono aperte, e si scaricano da GitHub ogni volta:
  bdefore/protondb-data                 le segnalazioni di ProtonDB, esportate ogni mese (ODbL)
  AreWeAntiCheatYet/AreWeAntiCheatYet   come si comporta ogni anti-cheat su Linux (MIT)
  ValveSoftware/Proton, e il suo wiki   le opzioni che il Proton di oggi legge davvero, e cosa ha sistemato Experimental
  Open-Wine-Components/umu-protonfixes  i giochi per cui GE-Proton ha una correzione su misura (BSD)
  a-mano.json, qui accanto              i giochi con un launcher loro, e quello che i numeri non raccontano

Dei testi, dei nomi e dei PC di chi ha scritto le segnalazioni non resta niente: solo conteggi.
"""

import collections
import datetime
import gzip
import io
import json
import math
import re
import shlex
import subprocess
import sys
import tarfile
import tempfile
import time
import unicodedata
from pathlib import Path

GIORNO = 86400
QUI = Path(__file__).resolve().parent
MESI = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}

# Le opzioni di avvio che la guida può consigliare. Nelle segnalazioni le scrivono degli sconosciuti, e finiscono in un
# comando: si riconoscono soltanto queste, e quello che si copia è scritto qui. Tutto il resto si ignora.
# espressione che la riconosce; come si scrive (vuoto: come l'hanno scritta, perché ogni gioco ha la sua forma);
# dove va; per quale marca di scheda (vuoto: tutte); cosa fa; quando serve
OPZIONI = (
    (r"-{1,2}(use-|force-)?(d3d|dx)11", "", "dopo", "", "DirectX 11", "È più collaudato del 12."),
    (r"-{1,2}(use-|force-)?vulkan", "", "dopo", "", "Vulkan", "Usa Vulkan per la grafica."),
    (r"-{1,2}(launcher-?skip|skip-?launcher|no-?launcher)", "", "dopo", "", "Salta il launcher", "Spesso è la parte che si blocca."),
    (r"-skipintro", "-skipintro", "dopo", "", "Salta i filmati iniziali", "Se è lì che resta fermo."),
    (r"/WineDetectionEnabled:False", "/WineDetectionEnabled:False", "dopo", "", "Ray tracing", "Questi giochi su Linux lo tengono spento."),
    (r"SteamDeck=1", "SteamDeck=1", "prima", "", "Come su uno Steam Deck", "Il gioco crede di essere lì, dove chi lo fa l'ha provato. Può nascondere qualche opzione grafica."),
    (r"PROTON_HIDE_NVIDIA_GPU=1", "PROTON_HIDE_NVIDIA_GPU=1", "prima", "nvidia", "Nascondi la scheda NVIDIA", "Perdi il DLSS, ma il gioco smette di chiudersi."),
    (r"PROTON_USE_WINED3D=1", "PROTON_USE_WINED3D=1", "prima", "", "Grafica di riserva", "Per i giochi vecchi che restano neri o si chiudono."),
    (r"PROTON_USE_WOW64=1", "PROTON_USE_WOW64=1", "prima", "", "Un altro modo per i giochi a 32 bit", "Se si chiude da solo."),
    (r"PULSE_LATENCY_MSEC=\d+", "PULSE_LATENCY_MSEC=60", "prima", "", "Audio più lento a rispondere", "Se gracchia."),
    (r"LD_PRELOAD=", 'LD_PRELOAD=""', "prima", "", "Senza la finestra di Steam sopra il gioco", "Se dopo un po' comincia a scattare."),
)
OPZIONI = tuple((re.compile(modello, re.I), *resto) for modello, *resto in OPZIONI)
GRAFICHE = {0, 1}  # una esclude l'altra

VERSIONI = {"official": "valve", "older": "vecchio", "experimental": "exp", "ge": "ge", "native": "linux"}
# Chi non trova il suo Proton nell'elenco lo scrive a mano. Nell'ordine: DW e CachyOS si chiamano anche "proton 11"
SCRITTE = ((r"\bdw\b|dw-?proton|dawn", "dw"), (r"cachy|\bem\b|proton-?em|tkg|wine", "altro"), (r"\bge\b|\bge-?proton|proton-?ge|glorious", "ge"),
           (r"experimental|bleeding", "exp"), (r"hotfix|^\W*(proton\W*)?(9|10|11)\b", "valve"))

# Chi ha giocato solo grazie a un crack, o spegnendo l'anti-cheat, non dice che il gioco gira: quelle segnalazioni non contano
TRUCCHI = (re.compile(r"bypass|anti-?cheat|linuwux|reskate|rustclient|disable_easy", re.I),
           re.compile(r"linuwux|reskate|hypervisor|denuvowo|rin\.ru|\bcracked\b|\b(a|the|using|with) crack\b|(anti-?cheat|\beac\b) bypass|"
                      r"\b(bypass|disabl|remov)\w*\b[^.\n]{0,30}(anti-?cheat|\beac\b|battleye|denuvo)", re.I))


# --- Le fonti ----------------------------------------------------------------------------------


def git(cartella, *comando, uscita=None):
    return subprocess.run(["git", "-C", cartella, *comando], check=True, stdout=uscita or subprocess.PIPE).stdout


def deposito(nome, dove, storia=False):
    """Un progetto di GitHub senza i suoi file: arrivano uno per uno, quando si chiedono."""
    cartella = Path(dove) / nome.replace("/", "_")
    subprocess.run(["git", "clone", "--quiet", "--filter=blob:none", "--no-checkout", *([] if storia else ["--depth", "1"]),
                    f"https://github.com/{nome}", cartella], check=True)
    return cartella


def prendi(cartella, percorso, arrivo=None):
    """Un file del progetto: il testo, oppure sul disco se è grande."""
    if not arrivo:
        return git(cartella, "show", f"HEAD:{percorso}").decode()
    with open(arrivo, "wb") as file:
        git(cartella, "show", f"HEAD:{percorso}", uscita=file)
    return arrivo


def ultima_esportazione(nomi):
    """Fra reports_nov1_2026.tar.gz e gli altri, quello più recente."""
    datati = []
    for nome in nomi:
        if trovato := re.fullmatch(r"reports_([a-z]{3})[a-z]*(\d{1,2})_(\d{4})\.tar\.gz", nome):
            mese, giorno, anno = trovato.groups()
            datati.append(((int(anno), MESI[mese], int(giorno)), nome))
    return max(datati)[1]


def segnalazioni(archivio):
    """Le segnalazioni, una alla volta: il file intero, aperto, pesa mezzo giga. Certi mesi è scritto andando a capo, altri tutto su una riga."""
    leggi = json.JSONDecoder().raw_decode
    with tarfile.open(archivio) as pacco, io.TextIOWrapper(pacco.extractfile(next(m for m in pacco if m.name.endswith(".json"))), "utf-8") as file:
        testo, qui = file.read(1 << 22), 1  # il primo carattere è la parentesi dell'elenco
        while True:
            while testo[qui:qui + 1].isspace() or testo[qui:qui + 1] == ",":
                qui += 1
            if testo[qui:qui + 1] == "]":
                return
            try:
                una, qui = leggi(testo, qui)
            except ValueError:  # l'ultima è a metà: si legge ancora un po'
                if not (altro := file.read(1 << 22)):
                    raise
                testo, qui = testo[qui:] + altro, 0
            else:
                yield una


def date_delle_correzioni(cartella):
    """{numero su Steam: quando GE-Proton ha cambiato l'ultima volta la correzione di quel gioco}"""
    esistono = {n.removesuffix(".py") for n in git(cartella, "ls-tree", "--name-only", "HEAD:gamefixes-steam").decode().split()}
    date, giorno = {}, ""
    for riga in git(cartella, "log", "--format=@%as", "--name-only", "--", "gamefixes-steam").decode().splitlines():
        if riga.startswith("@"):
            giorno = riga[1:]
        elif (numero := Path(riga).stem).isdigit() and numero in esistono:
            date.setdefault(numero, giorno)
    return date


# --- Le novità di Proton Experimental ----------------------------------------------------------
# Valve scrive cosa ha sistemato gioco per gioco, spesso il giorno dopo. È la parte più fresca della guida:
# le segnalazioni escono una volta al mese.

GUASTI = (
    ("avvio", r"not launch|fail\w* to (start|launch)|not start|hang\w* on (start|launch)|on (launch|start)|unplayable|not being playable|to be playable|authentication|black screen"),
    ("chiusure", r"crash|hang|freez|locking up|stuck|loop"),
    ("online", r"multiplayer|joining|join|party|ranked|server|matchmaking|voice chat"),
    ("video", r"cutscene|video|movie|intro"),
    ("audio", r"audio|sound|microphone|speech"),
    ("comandi", r"controller|gamepad|mouse|keyboard|input|dualsense|haptic"),
    ("scatti", r"stutter|performance|memory leak|hitch|slow|fps|long load"),
    ("grafica", r"render|graphic|flicker|text|font|visual|corrupt|color|hud|fullscreen|window|hdr|dlss|ray ?tracing|resolution"),
)
ALTROVE = re.compile(r"steam frame|arm64|\bfex\b|steam decks?\b", re.I)  # riguarda altri dispositivi


def parole(testo):
    return [p for p in re.split(r"[^\w]+", re.sub(r"[™®©'’]", "", testo)) if p]


def novita(testo, titoli):
    """(data, {numero: [guasti sistemati]}) da quello che Experimental ha e la versione normale non ancora."""
    data, corpo = re.search(r"^## Available in Proton Experimental \(as of ([\d-]+)\):?\s*\n(.*?)^## ", testo, re.M | re.S).groups()
    per_nome = collections.defaultdict(list)
    for numero, (titolo, quante) in titoli.items():
        chiave = tuple(p.lower() for p in parole(titolo))
        # I titoli di una parola sola, come Rust o Control, dentro una frase inglese sono anche parole qualsiasi
        if len(chiave) > 1 or (chiave and len(chiave[0]) > 5 and quante >= 20):
            per_nome[chiave].append((quante, numero))
    lunghezza = max(map(len, per_nome))
    trovati = collections.defaultdict(set)

    def cerca(frase, guasti):
        pezzi = parole(frase)
        bassi, i = [p.lower() for p in pezzi], 0
        while i < len(pezzi):
            for quanti in range(min(lunghezza, len(pezzi) - i), 0, -1):
                chiave = tuple(bassi[i:i + quanti])
                if chiave in per_nome and (pezzi[i][0].isupper() or pezzi[i][0].isdigit()):
                    trovati[max(per_nome[chiave])[1]].update(guasti)
                    i += quanti - 1
                    break
            i += 1

    for riga in corpo.replace("*", "").splitlines():
        riga = riga.strip(" -")
        if ALTROVE.search(riga):
            continue
        if giocabili := re.match(r"Now playable:(.+)", riga):
            cerca(giocabili[1], ["gioca"])
        elif guasti := [nome for nome, modello in GUASTI if re.search(modello, riga, re.I)]:
            cerca(re.sub(r"^\w+ ", "", riga), guasti[:1])
    ordine = ["gioca", *(nome for nome, _m in GUASTI)]
    return data, {numero: sorted(guasti, key=ordine.index) for numero, guasti in trovati.items()}


# --- I conti -----------------------------------------------------------------------------------


def marca(sistema):
    scheda = f"{sistema.get('gpu')} {sistema.get('gpuDriver')}"
    if re.search(r"nvidia|geforce|\b[rg]tx\b", scheda, re.I):
        return "nvidia"
    return "amd" if re.search(r"amd|radeon|vangogh|navi", scheda, re.I) else ""


def versione(r):
    """Con quale Proton l'ha provato."""
    if r.get("variant") != "notListed":
        return VERSIONI.get(r.get("variant"), "altro")
    scritta = (r.get("notes") or {}).get("variant") or ""
    return next((nome for modello, nome in SCRITTE if re.search(modello, scritta, re.I)), "altro")


def con_un_trucco(r):
    nelle_opzioni, nel_testo = TRUCCHI
    return nelle_opzioni.search(f"{r.get('launchOptions')} {r.get('customProtonVersion')}") or \
        nel_testo.search("\n".join(map(str, [*(r.get("notes") or {}).values(), r.get("concludingNotes")])))


def subito(r):
    """Se è partito senza toccare niente: sì, no, oppure None quando la segnalazione non lo dice."""
    if r.get("triedOob") == "yes":
        return r.get("verdictOob") == "yes"
    if r["verdict"] == "no":
        return False
    di_serie = r.get("variant") in ("official", "native") and not r.get("launchOptions") and not r.get("customizationsUsed")
    return True if di_serie and r.get("tinkerOverride") != "yes" and r.get("triedOob") is None else None


def opzioni_usate(testo):
    """{numero d'ordine in OPZIONI: come scriverla} per quelle che riconosco nella riga di uno sconosciuto."""
    try:
        pezzi = shlex.split(testo)
    except ValueError:
        pezzi = testo.split()
    return {numero: scritta or pezzo for pezzo in pezzi for numero, (modello, scritta, *_resto) in enumerate(OPZIONI) if modello.fullmatch(pezzo)}


class Conto:
    """Quanti sì su quanti."""

    def __init__(self):
        self.si = self.tutti = 0

    def segna(self, esito):
        self.si += bool(esito)
        self.tutti += 1

    @property
    def quota(self):
        return self.si / self.tutti if self.tutti else 0

    def coppia(self):
        return [self.si, self.tutti]


def distacco(uno, altro):
    """Quanto è solido che «uno» vada meglio di «altro»: da 1,9 in su è difficile che sia un caso."""
    if not uno.tutti or not altro.tutti:
        return 0
    media = (uno.si + altro.si) / (uno.tutti + altro.tutti)
    errore = math.sqrt(max(media * (1 - media) * (1 / uno.tutti + 1 / altro.tutti), 1e-6))
    return (uno.quota - altro.quota) / errore


def scegli_finestra(voci, adesso):
    """Le segnalazioni che contano, dalle più recenti, e se negli ultimi due mesi è cambiato qualcosa: 1 in meglio, -1 in peggio."""
    voci.sort(key=lambda v: -v[0])
    for giorni in (365, 730):
        recenti = [v for v in voci if v[0] > adesso - giorni * GIORNO]
        if len(recenti) >= 8:
            break
    else:
        recenti = recenti or voci[:20]
    # Un aggiornamento o un anti-cheat nuovo cambiano tutto da un giorno all'altro: se le ultime dicono il contrario, valgono loro
    nuove, vecchie, limite = Conto(), Conto(), recenti[0][0] - 60 * GIORNO
    for quando, r, _marca in recenti:
        (nuove if quando > limite else vecchie).segna(r["verdict"] == "yes")
    if nuove.tutti >= 8 and vecchie.tutti >= 10 and abs(distacco(nuove, vecchie)) > 2.6 and abs(nuove.quota - vecchie.quota) >= 0.2:
        return [v for v in recenti if v[0] > limite], 1 if nuove.quota > vecchie.quota else -1
    return recenti[:150], 0


def scegli_proton(versioni):
    """(quale consigliare, se Steam da solo ne sceglierebbe uno peggiore).

    Di partenza quello che Steam sceglie da sé; un altro solo se i numeri dicono chiaramente che va meglio."""
    nativo, con_proton = versioni["linux"], Conto()
    for nome, conto in versioni.items():
        if nome != "linux":
            con_proton.si += conto.si
            con_proton.tutti += conto.tutti
    scelto, forzare = "valve", False
    if nativo.tutti >= 3:
        forzare = nativo.quota < 0.75 and distacco(con_proton, nativo) > 1.6
        scelto = "valve" if forzare else "linux"
    base = versioni[scelto]
    for nome in ("ge", "exp", "vecchio", "dw"):
        conto = versioni[nome]
        meglio = conto.tutti >= 5 and conto.quota - base.quota >= 0.12 and distacco(conto, base) > 1.9
        quasi_tutti = conto.tutti >= 8 and conto.tutti >= 0.6 * (con_proton.tutti + nativo.tutti)
        if conto.quota >= 0.5 and (meglio or quasi_tutti) and (scelto in ("valve", "linux") or conto.si > versioni[scelto].si):
            scelto = nome
    return scelto, forzare and scelto == "valve"


def consiglio(voci, adesso):
    """Da tutte le segnalazioni di un gioco a quello che serve sapere per giocarci."""
    recenti, cambiato = scegli_finestra(voci, adesso)
    gira, da_solo, online = Conto(), Conto(), Conto()
    versioni, marche = collections.defaultdict(Conto), collections.defaultdict(Conto)
    opzioni, scritte, vecchie = collections.Counter(), collections.defaultdict(collections.Counter), collections.Counter()
    for _quando, r, scheda in recenti:
        esito = r["verdict"] == "yes"
        gira.segna(esito)
        versioni[versione(r)].segna(esito)
        if scheda:
            marche[scheda].segna(esito)
        if (parte := subito(r)) is not None:
            da_solo.segna(parte)
        if voto := r.get("onlineMultiplayerAppraisal"):
            online.segna(voto in ("excellent", "good", "acceptable"))
        if esito:
            for numero, scritta in opzioni_usate(r.get("launchOptions") or "").items():
                opzioni[numero] += 1
                scritte[numero][scritta] += 1
            if r.get("variant") == "older" and (numero := re.match(r"\d+\.\d+", r.get("protonVersion") or "")):
                vecchie[numero[0]] += 1

    scelto, forzare = scegli_proton(versioni)
    if scelto == "vecchio" and not vecchie:
        scelto = "valve"
    utili, grafica = [], False
    for numero, quante in opzioni.most_common():
        interessati = marche[OPZIONI[numero][3]].si if OPZIONI[numero][3] else gira.si
        if quante >= 4 and quante >= 0.08 * interessati and not (grafica and numero in GRAFICHE):
            utili.append([numero, scritte[numero].most_common(1)[0][0], min(100, round(100 * quante / max(interessati, 1)))])
            grafica = grafica or numero in GRAFICHE
    esito = {
        "g": gira.coppia(),
        "s": da_solo.coppia(),
        "p": scelto,
        "v": {nome: conto.coppia() for nome, conto in versioni.items() if conto.tutti},
        "u": sum(1 for v in voci if v[0] > adesso - 730 * GIORNO),
        "q": datetime.date.fromtimestamp(voci[0][0]).strftime("%Y-%m"),
        "e": giudizio(gira, da_solo, versioni[scelto], scelto),
    }
    if forzare:
        esito["k"] = 1
    if scelto == "vecchio":
        esito["pv"] = vecchie.most_common(1)[0][0]
    if utili:
        esito["o"] = utili[:3]
    if online.tutti >= 4:
        esito["l"] = online.coppia()
    if cambiato:
        esito["c"] = cambiato
    if marche["nvidia"].tutti >= 8 and marche["amd"].tutti >= 8 and abs(distacco(marche["nvidia"], marche["amd"])) > 2 \
            and abs(marche["nvidia"].quota - marche["amd"].quota) >= 0.15:
        esito["m"] = {nome: marche[nome].coppia() for nome in ("nvidia", "amd")}
    return esito


def giudizio(gira, da_solo, scelta, nome):
    """bene, mano (con qualche accorgimento), capricci, no, oppure poche (se ne sa troppo poco)."""
    if gira.tutti < 3:
        return "poche"
    altro_proton = nome not in ("valve", "linux")
    quota = round(scelta.quota if altro_proton or scelta.tutti >= 10 else gira.quota, 2)
    if quota >= 0.85 and da_solo.quota >= 0.65 and not altro_proton:
        return "bene"
    return "mano" if quota >= 0.7 else "capricci" if quota >= 0.45 else "no"


def con_anticheat(voce):
    """Quando l'anti-cheat conta più delle segnalazioni: blocco (non si gioca) o solo (l'online no, il resto sì)."""
    stato = voce["a"][0]
    si, tutti = voce.get("g", (0, 0))
    bene, votati = voce.get("l", (0, 0))
    if stato not in ("denied", "broken") or (votati and bene / votati > 0.55):
        return voce.get("e")
    if tutti >= 3:
        return "blocco" if si / tutti < 0.45 else "solo" if votati else voce["e"]
    # "Broken" vuol dire anche che nessuno ha riprovato: PunkBuster è spento da anni, e quei giochi da soli vanno
    return "blocco" if stato == "denied" else "online"


# --- Tutto insieme -----------------------------------------------------------------------------


def pulito(titolo):
    return " ".join(re.sub(r"[™®©]", " ", titolo).replace(" :", ":").split())


def semplice(testo):
    """Il titolo ridotto all'osso, per riconoscere lo stesso gioco scritto in due modi."""
    testo = unicodedata.normalize("NFKD", testo).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", testo.replace("'", "")).split())


def leggi_anticheat(elenco, guida):
    """Aggiunge a ogni gioco il suo anti-cheat, e restituisce i giochi che su Steam non ci sono."""
    altri, per_titolo = {}, {}
    for numero, voce in guida.items():
        nome = semplice(voce["t"])
        if voce["u"] >= guida.get(per_titolo.get(nome), {"u": 0})["u"]:
            per_titolo[nome] = numero
    for gioco in elenco:
        # Le stesse voci esistono anche per i tornei di terzi, come FACEIT, e per i server di altre nazioni
        if re.search(r"\((FACEIT|ESEA|ESL|CHN|CN|KR|JP|JPN|KOR|TW|Esportal|ChallengerMode|GamersClub|ESGPLAY|pDxPlay)\)", gioco["name"], re.I):
            continue
        titolo = pulito(gioco["name"])
        dati = {"a": [gioco["status"].lower(), ", ".join(gioco["anticheats"]), gioco["slug"]]}
        numero = str((gioco.get("storeIds") or {}).get("steam") or per_titolo.get(semplice(titolo), ""))
        if "speculative" in str(gioco.get("notes")).lower():
            # Scritto prima che uscisse, tirando a indovinare: vale solo se poi chi l'ha provato dice lo stesso
            si, tutti = guida.get(numero, {}).get("g", (0, 0))
            if tutti < 3 or si / tutti >= 0.45:
                continue
        if numero.isdigit():
            guida.setdefault(numero, {"t": titolo}).update(dati)
        else:
            altri[semplice(titolo)] = {"t": titolo, **dati}
    return altri


def costruisci(archivio, anticheat, proton, storia, correzioni, a_mano, adesso):
    giochi, titoli = collections.defaultdict(list), {}
    ultima = 0
    for s in segnalazioni(archivio):
        numero, r = str(s["app"]["steam"]["appId"]), s["responses"]
        if not numero.isdigit() or r.get("verdict") not in ("yes", "no"):
            continue
        ultima = max(ultima, s["timestamp"])
        titoli[numero] = pulito(s["app"].get("title") or "") or titoli.get(numero, "")
        if r["verdict"] == "yes" and con_un_trucco(r):
            continue
        # Da qui in poi i testi non servono, e tenerli tutti in memoria pesa
        r = {k: v for k, v in r.items() if k not in ("notes", "concludingNotes")} | {"notes": {"variant": (r.get("notes") or {}).get("variant")}}
        giochi[numero].append((s["timestamp"], r, marca(s["systemInfo"])))
    guida = {numero: {"t": titoli[numero], **consiglio(voci, min(adesso, ultima))} for numero, voci in giochi.items() if titoli[numero]}

    # Un'opzione che il Proton di oggi non legge più è un consiglio di ieri
    morte = {n for n, (_m, scritta, *_resto) in enumerate(OPZIONI) if scritta.startswith("PROTON_") and f'"{scritta.split("=")[0]}"' not in proton}
    for voce in guida.values():
        if morte and "o" in voce:
            voce["o"] = [o for o in voce["o"] if o[0] not in morte]

    altri = leggi_anticheat(anticheat, guida)
    for numero, data in correzioni.items():
        if numero in guida:
            guida[numero]["f"] = data
    data, nuove = novita(storia, {n: (v["t"], v.get("u", 0)) for n, v in guida.items()})
    for numero, guasti in nuove.items():
        guida[numero]["n"] = guasti
    for numero, aggiunta in a_mano["steam"].items():
        voce = guida.setdefault(numero, {"t": aggiunta.get("t", "")})
        if come := aggiunta.pop("anticheat di", None):
            voce["a"] = (guida.get(come) or altri[semplice(come)])["a"]
        voce.update(aggiunta)
    for voce in (*guida.values(), *altri.values()):
        if "a" in voce and (peso := con_anticheat(voce)):
            voce["e"] = peso
        if "gioca" in voce.get("n", ()) and (voce.get("e") not in ("bene", "mano", "blocco") or voce["g"][1] < 8):
            voce["e"], voce["p"] = "nuovo", "exp"
        voce.setdefault("e", "bene" if voce.get("a", [""])[0] in ("supported", "running") else "poche")
    # Quelli che stanno anche su Steam sono già nell'altro elenco, con molti più dati
    conosciuti = {semplice(g["t"]) for g in guida.values() if "g" in g}
    altri = {nome: voce for nome, voce in altri.items() if nome not in conosciuti}
    for aggiunta in a_mano["altri"]:
        altri[semplice(aggiunta["t"])] = {**altri.get(semplice(aggiunta["t"]), {"e": "bene"}), **aggiunta}
    return {
        "formato": 1,
        "fatta": datetime.date.fromtimestamp(adesso).isoformat(),
        "segnalazioni": [sum(map(len, giochi.values())), datetime.date.fromtimestamp(ultima).isoformat()],
        "experimental": data,
        "stabile": re.search(r"^## Available in Proton (\d+\.\d+)", storia, re.M)[1],
        "opzioni": [resto for _modello, _scritta, *resto in OPZIONI],
        "evidenza": [[titolo, [g if g.isdigit() else semplice(g) for g in giochi]] for titolo, giochi in a_mano["evidenza"]],
        "alias": a_mano["alias"],
        "steam": guida,
        "altri": altri,
    }


def controlla(guida):
    """Se una fonte cambia forma i conti vengono strani: meglio tenere la guida di ieri. Questi giochi hanno risposte note."""
    problemi = []
    if len(guida["steam"]) < 25000 or guida["segnalazioni"][0] < 300000:
        problemi.append(f"troppo pochi giochi: {len(guida['steam'])}, con {guida['segnalazioni'][0]} segnalazioni")
    for numero, giusti in (("1245620", "bene mano"), ("413150", "bene mano"), ("1172470", "blocco"), ("271590", "solo")):
        if guida["steam"].get(numero, {}).get("e") not in giusti.split():
            problemi.append(f"{numero}: mi aspettavo {giusti}, e viene {guida['steam'].get(numero, {}).get('e')}")
    for titolo, giochi in guida["evidenza"]:
        problemi += [f"{titolo}: {g} non c'è" for g in giochi if g not in guida["steam"] and g not in guida["altri"]]
    if not any("n" in v for v in guida["steam"].values()):
        problemi.append("nessuna novità da Proton Experimental: Valve ha cambiato come scrive l'elenco")
    return problemi


def main(uscita):
    with tempfile.TemporaryDirectory() as prov:
        cartella = deposito("bdefore/protondb-data", prov)
        nome = ultima_esportazione(git(cartella, "ls-tree", "--name-only", "HEAD:reports").decode().split())
        archivio = prendi(cartella, f"reports/{nome}", Path(prov) / nome)
        guida = costruisci(
            archivio,
            json.loads(prendi(deposito("AreWeAntiCheatYet/AreWeAntiCheatYet", prov), "games.json")),
            prendi(deposito("ValveSoftware/Proton", prov), "proton"),
            prendi(deposito("ValveSoftware/Proton.wiki", prov), "Changelog.md"),
            date_delle_correzioni(deposito("Open-Wine-Components/umu-protonfixes", prov, storia=True)),
            json.loads((QUI / "a-mano.json").read_text()), time.time())
    testo = json.dumps(guida, ensure_ascii=False, separators=(",", ":")).encode()
    with open(uscita, "wb") as file, gzip.GzipFile(filename="", mode="wb", fileobj=file, mtime=0) as compresso:
        compresso.write(testo)
    print(f"{nome}: {guida['segnalazioni'][0]} segnalazioni fino al {guida['segnalazioni'][1]}")
    print(f"{len(guida['steam'])} giochi di Steam, {len(guida['altri'])} altri, {sum('n' in v for v in guida['steam'].values())} con novità "
          f"in Proton Experimental del {guida['experimental']}")
    print(f"{len(testo) / 1e6:.1f} MB, compressa {Path(uscita).stat().st_size / 1e6:.2f} MB")
    problemi = controlla(guida)
    print("\n".join(problemi))
    return bool(problemi)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
