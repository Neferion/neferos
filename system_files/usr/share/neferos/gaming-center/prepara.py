"""Prepara i giochi di Steam: gli dà il Proton e le opzioni di avvio della guida, e sa rimettere tutto com'era.

Quello che la persona ha scelto in Steam non si tocca, a meno che sia lei a premere il pulsante su quel gioco. Di ogni
cosa cambiata resta scritto in FATTI com'era prima.
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path

import guida
import steam
from lingua import dico

GE = "GE-Proton-NeferOS"  # il GE-Proton che installiamo noi: si aggiorna senza cambiare nome, così i giochi restano sull'ultimo
FATTI = steam.STEAM.parent / "neferos/giochi-preparati.json"
FAMIGLIE = {"ge": r"ge-?proton|proton-?ge", "dw": r"dw-?proton"}  # come si chiamano quelli aggiunti a mano, anche da altri programmi
DA_SOLO = guida.CONFIG / "neferos/prepara-da-solo"  # c'è quando l'interruttore è acceso


@dataclass(frozen=True)
class Lavoro:
    """Cosa cambiare in un gioco."""

    nome: str
    proton: str | None = None  # come lo chiama Steam; "" torna a quello che sceglie da sé, None lascia quello che c'è
    metti: tuple = ()          # opzioni di avvio da aggiungere, come (dove, scritta)
    togli: tuple = ()
    prova: bool = False        # un tentativo della persona: da qui in poi il consiglio della guida non conta


# --- I nomi dei Proton -------------------------------------------------------------------------


def di_valve(versione):
    """Come Steam chiama le versioni di Valve: 9.0 è proton_9, 5.13 è proton_513."""
    grande, piccola = versione.split(".")
    return f"proton_{grande}{piccola if piccola != '0' else ''}"


def per_le_persone(nome):
    """Come lo si trova scritto nell'elenco di Steam."""
    if nome == GE:
        return "GE-Proton"
    if numero := re.fullmatch(r"proton_(\d+)", nome):
        cifre = numero[1]
        # Da 3.7 a 6.3 la seconda cifra è quella dopo il punto. Dalla 7 in poi ce n'è una all'anno, e sono tutte «punto zero»
        return f"Proton {cifre[0]}.{cifre[1:]}" if len(cifre) > 1 and cifre[0] in "3456" else f"Proton {cifre}.0"
    return {"proton_experimental": "Proton Experimental", "proton_hotfix": "Proton Hotfix"}.get(nome, nome)


def consigliato(c, letta):
    """Il Proton da mettere: "" se va bene quello che Steam sceglie da sé, None se è uno che qui non c'è e non so installare."""
    quale = c.proton[0] if c.proton else ""
    if quale == "ge":
        return GE
    if quale == "exp":
        return "proton_experimental"
    if quale == "vecchio":
        return di_valve(c.versione)
    if quale == "dw":
        return next((nome for nome in steam.strumenti() if re.search(FAMIGLIE["dw"], nome, re.I)), None)
    if c.forza:
        return di_valve(letta.dati["stabile"]) if "stabile" in letta.dati else "proton_experimental"
    return ""


def _va_bene(nome, c, letta):
    """Se quello che il gioco ha già è quello consigliato, anche in un'altra versione."""
    if famiglia := FAMIGLIE.get(c.proton[0]):
        return re.search(famiglia, nome, re.I) is not None and nome in steam.strumenti()
    return bool(nome) if c.forza else nome == consigliato(c, letta)


def proton_da_mettere(numero, c, letta, adesso, fatti):
    """Come Lavoro.proton: None quando è già a posto."""
    ora = adesso.proton.get(numero, "")
    nostro = fatti.get(numero, {})
    di_mano_nostra = "proton" in nostro and nostro["proton"][1] == ora
    if di_mano_nostra and nostro.get("prova"):
        return None
    if voluto := consigliato(c, letta):
        # Chi non ha una scelta sua usa quella che vale per tutti i giochi, che la persona può aver cambiato
        return None if _va_bene(ora or ("" if c.forza else adesso.proton.get("0", "")), c, letta) else voluto
    # Se il consiglio è cambiato e oggi basta il Proton di Steam, si toglie solo quello che avevamo messo noi
    return "" if voluto == "" and di_mano_nostra and ora else None


# --- Le opzioni di avvio -----------------------------------------------------------------------


def _come_riconoscerla(dove, scritta):
    """Prima del gioco stanno le variabili, e lì conta il nome: due valori diversi per la stessa non hanno senso."""
    if dove == "prima" and "=" in scritta:
        return re.compile(rf"(?<!\S){re.escape(scritta.split('=')[0])}=(?:\"[^\"]*\"|'[^']*'|[^\s\"'])*(?!\S) ?")
    return re.compile(rf"(?<!\S){re.escape(scritta)}(?!\S) ?")


def _in_due(riga):
    prima, segno, dopo = riga.partition("%command%")
    return (prima, dopo) if segno else ("", riga)  # senza %command% Steam passa tutta la riga al gioco


def accesa(riga, dove, scritta):
    return _come_riconoscerla(dove, scritta).search(_in_due(riga)[dove == "dopo"]) is not None


def unisci(riga, metti=(), togli=()):
    """La riga di avvio con quelle opzioni in più o in meno. Quello che ci ha scritto la persona resta com'è."""
    metti = [m for m in metti if not accesa(riga, *m)]
    togli = [t for t in togli if accesa(riga, *t)]
    if not metti and not togli:
        return riga
    prima, dopo = _in_due(riga)
    for dove, scritta in togli:
        modello = _come_riconoscerla(dove, scritta)
        prima, dopo = (modello.sub("", prima), dopo) if dove == "prima" else (prima, modello.sub("", dopo))
    pezzi = [*(s for d, s in metti if d == "prima"), prima.strip()], [dopo.strip(), *(s for d, s in metti if d == "dopo")]
    if not any(pezzi[0]) and not any(pezzi[1]):
        return ""
    return " ".join(p for p in (*pezzi[0], "%command%", *pezzi[1]) if p)


# --- Quali giochi ne hanno bisogno -------------------------------------------------------------


def marca():
    """Della scheda video, senza interrogarla: le opzioni di avvio che dipendono dalla marca sono solo per NVIDIA."""
    return "nvidia" if Path("/proc/driver/nvidia/version").exists() else ""


def fatti():
    """{numero: {"proton": [com'era, cosa abbiamo messo], "opzioni": {account di Steam: lo stesso}}}. Con "no" se poi la persona è tornata indietro.

    Il Proton di un gioco è uno per tutto il PC, le opzioni di avvio invece sono di ciascun account."""
    try:
        gia = json.loads(FATTI.read_text())
    except (OSError, ValueError):
        return {}
    for voce in gia.values():
        if isinstance(voce.get("opzioni"), list):  # le prime versioni non scrivevano di chi erano: si sa solo se l'account è uno
            voce["opzioni"] = {solo: voce["opzioni"]} if (solo := steam.solo_account()) else {}
    return gia


def nostre(voce, account):
    """Le opzioni messe da noi per quell'account: [com'erano, cosa abbiamo messo], o None."""
    return voce.get("opzioni", {}).get(account)


def si_torna_indietro(voce, account):
    """Se c'è qualcosa da rimettere com'era."""
    return "proton" in voce or nostre(voce, account) is not None


def da_preparare(installati, letta, marca, adesso, gia, solo_nuovi=False):
    """({numero: Lavoro} dei giochi a cui manca qualcosa, {numeri di quelli che lo hanno già}).

    Fra i primi non c'è mai un gioco per cui la persona ha già scelto per conto suo."""
    lavori, a_posto = {}, set()
    for numero, gioco in installati.items():
        nostro = gia.get(numero, {})
        c = guida.consiglio(letta.voce(numero, gioco.nome), letta, marca)
        proton, opzioni = proton_da_mettere(numero, c, letta, adesso, gia), guida.necessarie(c)
        if (consigliato(c, letta) or opzioni) and proton is None and all(accesa(adesso.opzioni.get(numero, ""), *o) for o in opzioni):
            a_posto.add(numero)
        if "no" in nostro or (solo_nuovi and gioco.giocato):
            continue
        if proton and numero in adesso.proton and nostro.get("proton", ["", ""])[1] != adesso.proton[numero]:
            proton = None
        if proton and c.forza and not gioco.arriva:
            proton = None  # c'è già la versione per Linux e andrebbe scaricata quella per Windows: si propone solo nella sua scheda
        ha_le_sue = numero in adesso.opzioni or nostre(nostro, adesso.account) or not adesso.account
        metti = () if ha_le_sue else tuple(opzioni)
        if proton is not None or metti:
            lavori[numero] = Lavoro(gioco.nome, proton, metti)
    return lavori, a_posto


# --- Farlo -------------------------------------------------------------------------------------


def _ricorda(voce, cosa, era, messo):
    # Se è la seconda volta di fila, per tornare indietro conta com'era prima della prima
    partenza = voce[cosa][0] if cosa in voce and voce[cosa][1] == era else era
    voce.pop(cosa, None)
    if messo != partenza:
        voce[cosa] = [partenza, messo]


def _salva(gia):
    FATTI.parent.mkdir(parents=True, exist_ok=True)
    nuovo = FATTI.with_suffix(".nuovo")
    pieni = {numero: {cosa: valore for cosa, valore in voce.items() if valore} for numero, voce in gia.items()}
    nuovo.write_text(json.dumps({numero: voce for numero, voce in pieni.items() if voce}, indent=1))
    nuovo.replace(FATTI)


def _scrivi(proton, opzioni, gia):
    """In Steam e in FATTI. Prima si ricorda e poi si cambia: se va via la corrente di mezzo, in Steam c'è ancora quello che c'era, e una cosa
    ricordata che non torna con quella vera non conta. Al contrario, quello messo da noi sembrerebbe una scelta della persona."""
    prima = fatti()
    _salva(gia)
    try:
        steam.scrivi(proton, opzioni)
    except BaseException:
        _salva(prima)
        raise


def scrivi(lavori):
    """Li scrive in Steam, che deve essere chiuso: le scelte si rileggono adesso, perché uscendo può averne salvate altre."""
    with steam.da_solo():
        adesso, gia, proton, opzioni = steam.scelte(), fatti(), {}, {}
        for numero, lavoro in lavori.items():
            era, riga = adesso.proton.get(numero, ""), adesso.opzioni.get(numero, "")
            if lavoro.proton is not None and lavoro.proton != era:
                proton[numero] = lavoro.proton or None
            if (nuova := unisci(riga, lavoro.metti, lavoro.togli)) != riga:
                opzioni[numero] = nuova or None
        for numero, lavoro in lavori.items():
            voce = gia.setdefault(numero, {})
            voce.pop("no", None)
            voce.pop("prova", None)
            if numero in proton:
                _ricorda(voce, "proton", adesso.proton.get(numero, ""), proton[numero] or "")
            if numero in opzioni:
                _ricorda(voce.setdefault("opzioni", {}), adesso.account, adesso.opzioni.get(numero, ""), opzioni[numero] or "")
            if lavoro.prova and "proton" in voce:
                voce["prova"] = True
        _scrivi(proton, opzioni, gia)


def rimetti(numero):
    """Toglie quello che avevamo messo noi. Se nel frattempo la persona ha scelto altro, quello resta."""
    with steam.da_solo():
        adesso, gia = steam.scelte(), fatti()
        voce = gia.get(numero, {})
        proton, opzioni = ({numero: nostro[0] or None} if nostro and ora.get(numero, "") == nostro[1] else {}
                           for nostro, ora in ((voce.get("proton"), adesso.proton), (nostre(voce, adesso.account), adesso.opzioni)))
        # Le opzioni degli altri account restano, e anche il modo di toglierle
        gia[numero] = {"no": True, "opzioni": {di_chi: cosa for di_chi, cosa in voce.get("opzioni", {}).items() if di_chi != adesso.account}}
        _scrivi(proton, opzioni, gia)


def a_steam_chiuso(compito, lavoro, riapri):
    """Se è aperto lo chiude, fa il lavoro e lo riapre, anche quando qualcosa va storto."""
    compito.avanti(None, dico("Chiudo Steam") if steam.aperto() else dico("Imposto"))
    era_aperto = steam.chiudi()
    try:
        compito.controlla()  # l'ultimo momento per ripensarci
        lavoro()
    finally:
        if era_aperto:
            riapri()


def procura(compito, lavori):
    """Il GE-Proton che quei lavori vogliono, se non c'è ancora."""
    import sistema

    if any(lavoro.proton == GE for lavoro in lavori.values()) and not sistema.versione_ge():
        sistema.installa_ge(compito)


def prepara(compito, lavori, riapri):
    """Il pulsante Prepara. Quello che c'è da scaricare arriva prima, così Steam resta chiuso solo qualche secondo."""
    procura(compito, lavori)
    a_steam_chiuso(compito, lambda: scrivi(lavori), riapri)
