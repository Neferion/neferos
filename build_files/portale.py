"""Controlli sul Portale NeferOS, da usare durante la build.

  voci       ogni voce è completa, quello che apre c'è, e la password arriva a chi la chiede. Di ogni voce dove si sceglie fra
             più cose si sa dire com'è adesso, anche quando la scelta vale dal prossimo riavvio. Le voci di Bazzite che
             mancano o sono nuove non bloccano niente: il Portale se ne accorge da solo, e qui si segnalano
  aggiornamenti  dalle righe che scrive uupd si capisce a che punto è un aggiornamento, com'è finito e perché. E chi cambia immagine
             accetta solo le nostre
  finestra   la finestra si apre, gira tutte le sezioni e cerca, senza errori (serve uno schermo, anche finto). Con il
             sistema in inglese controlla anche che non sia rimasto niente in italiano
  windows    lo stesso, ma come su un PC che ha anche Windows
  rete       i programmi sono ancora su Flathub, e i servizi hanno il loro logo
  dischi     nella pagina Questo PC ci sono i dischi veri e non le partizioni di servizio, comunque sia stato installato il PC
  icone      le icone sul desktop si mettono, si riconoscono e si tolgono, e quello che c'era resta com'era. Su GNOME quelle che
             disegna l'estensione sono le stesse: qui ci si ferma a quando ci sono tutte, e poi guarda prova-scrivania.sh
"""

import concurrent.futures
import json
import re
import shutil
import subprocess
import sys
import tempfile
import traceback
import urllib.error
import urllib.request
from pathlib import Path

CARTELLA = Path("/usr/share/neferos/portale")
CENTRO = Path("/usr/share/neferos/gaming-center")
sys.path[:0] = [str(CARTELLA), str(CENTRO)]
if (CENTRO / "gnome.py").exists():
    import gnome  # noqa: F401

import barra  # noqa: E402
import bazzite  # noqa: E402
import pc  # noqa: E402
import sistema  # noqa: E402
import voci  # noqa: E402


def c_e_l_icona(nome):
    return any((c / f"icone/{nome}.svg").exists() for c in (CARTELLA, CENTRO)) or any(Path("/usr/share/icons").glob(f"*/apps/*/{nome}.*"))


def controlla_voci():
    problemi, azioni = [], bazzite.leggi()
    nostre = [v for *_x, gruppi in voci.SEZIONI for g in gruppi if isinstance(g, voci.Gruppo) for v in g.voci if isinstance(v, voci.Nostra)]
    nomi = [v.id for v in (*voci.di_bazzite(), *nostre)]
    problemi += [f"due voci si chiamano {n}" for n in {n for n in nomi if nomi.count(n) > 1}]
    problemi += [f"{v.id}: manca il nome o la descrizione" for v in voci.di_bazzite() if not (v.nome and v.testo)]
    programmi = list(voci.programmi())
    problemi += [f"{v.id}: manca qualcosa" for v in programmi if not (v.nome and v.testo and v.rif and v.tipo in ("flatpak", "web"))]
    problemi += [f"{v.id}: manca l'icona {v.icona}" for v in programmi if v.icona and not c_e_l_icona(v.icona)]
    problemi += [f"manca il simbolo {s}" for _n, _t, s, *_x in voci.SEZIONI if not c_e_l_icona(s)]
    for cosa, coppia in pc.APRI.items():
        if not Path(f"/usr/share/applications/{coppia[pc.GNOME]}.desktop").exists():
            problemi.append(f"{cosa}: {coppia[pc.GNOME]}.desktop non è nell'immagine")
    problemi += [f"non si apre: {dove}" for _t, _x, dove in voci.DA_WINDOWS if dove and dove not in pc.APRI and dove not in ("exe", "schede", *voci.PAGINE)]
    problemi += [f"la pagina {p} non c'è" for p in voci.PAGINE.values() if p not in [nome for nome, *_x in voci.SEZIONI]]
    problemi += [] if shutil.which("gnome-control-center" if pc.GNOME else "systemsettings") else ["Com'è fatto: manca il programma"]
    problemi += [f"manca l'anteprima del tema {stile} {modo}" for stile in pc.STILI for modo in pc.temi() if not pc.anteprima(stile, modo).exists()]
    problemi += [f"barra {quale}: manca il disegno {stile}" for quale in barra.NOMI for stile in pc.STILI for scuro in (True, False) if not barra.disegno(quale, stile, scuro).exists()]
    problemi += [f"sfondo {n}: manca l'anteprima" for n, anteprima, _c in pc.sfondi() if not anteprima.exists()]
    if len(azioni) < 40:
        problemi.append(f"delle voci di Bazzite se ne leggono solo {len(azioni)}: il suo Portale è cambiato")
    problemi += [f"{nome}: Bazzite non ha più la scelta {scelta}, che correggiamo" for nome, scelta in bazzite.CORREZIONI if nome in azioni and scelta not in azioni[nome].opzioni]
    # Se un giorno Bazzite scrive il suo elenco in un altro modo, quello che non si capisce manca, e il resto funziona
    with tempfile.TemporaryDirectory() as cartella:
        file, vero = Path(cartella, "elenco.yaml"), bazzite.yaml.safe_load(bazzite.FILE.read_text(encoding="utf-8"))
        for diverso in ("", "altro: []", "screens: 3", "screens: [{actions: 3}]", "screens: [[1]]", "a: [", "- 1"):
            file.write_text(diverso)
            if bazzite.leggi(file) or bazzite.titoli(file):
                problemi.append(f"elenco di Bazzite rovinato, «{diverso}»: ne legge qualcosa")
        vero["screens"][0]["actions"] = [{"titolo": "senza nome"}, 7, {"id": "x", "title": "X", "options": [{"id": "y"}]}, *vero["screens"][0]["actions"]]
        file.write_text(bazzite.yaml.safe_dump(vero))
        if bazzite.leggi(file).keys() != azioni.keys():
            problemi.append(f"tre voci scritte in un altro modo ne tolgono altre: {azioni.keys() ^ bazzite.leggi(file).keys()}")
    # Queste cose si vedono e basta
    manca = {v.id for v in voci.di_bazzite()} - set(azioni)
    if manca:
        print(f"Di Bazzite qui non ci sono: {', '.join(sorted(manca))}")
    for nuova in bazzite.novita(azioni):
        print(f"::warning::Portale: Bazzite ha una voce nuova da tradurre, {nuova.nome}")
    # La password: chi la chiede bussa allo sportello, e la risposta deve arrivare così com'è
    chieste = []
    bazzite.Sportello.chiedi = lambda sbagliata: chieste.append(sbagliata) or "perché no? €"
    with bazzite.Sportello() as sportello:
        prova = 'for i in 1 2; do "$SUDO_ASKPASS" "Password:"; done'
        for _volta in range(2):
            uscita = subprocess.run(["bash", "-c", prova], env=sportello.ambiente(), capture_output=True, text=True, timeout=20)
            if uscita.stdout != "perché no? €\n" * 2:
                problemi.append(f"la password arriva così: {uscita.stdout!r} {uscita.stderr}")
    if chieste != [False, True, False, True]:
        problemi.append(f"password sbagliata o nuova richiesta: {chieste}")
    problemi += controlla_stati(azioni)
    print(f"{len(azioni)} voci di Bazzite, {len(nostre)} nostre, {len(programmi)} programmi e servizi")
    return problemi


def controlla_stati(azioni):
    """Dove si sceglie fra più cose il pulsante dice qual è quella di adesso. Quelle che Bazzite ha aggiunto dopo si segnalano e basta."""
    problemi, nuove = [], {v.id for v in bazzite.novita(azioni)}
    for nome, azione in azioni.items():
        if azione.tipo != "scelta":
            continue
        mute = [modo for modo in azione.modi if not azione.dice(modo)]
        if mute or not azione.si_legge:
            detto = f"{nome}: non si sa dire com'è adesso{': ' if mute else ''}{', '.join(mute)}"
            print(f"::warning::Portale: {detto}") if nome in nuove else problemi.append(detto)
    # Un interruttore che vale dal prossimo riavvio, con un rpm-ostree finto. Il primo comando prepara davvero una versione, il
    # secondo la toglie, il terzo rinuncia senza dirlo
    pronta, accesa = [""], ["disable"]
    voce = voci.Bazzite("prova", "Prova", "Prova", riavvio=True)
    azione = bazzite.Azione(voce, opzioni={"enable": ("", "enable"), "disable": ("", "disable")}, stato="sì")
    veri = {n: getattr(bazzite, n) for n in ("stato", "_pronta", "esegui", "ATTESE")}
    with tempfile.TemporaryDirectory() as prov:
        bazzite.ATTESE, bazzite.stato, bazzite._pronta = Path(prov, "attese.json"), lambda _a: accesa[0], lambda: pronta[0]
        for prepara, scelta, dopo in (("nuova", "enable", "enable"), ("", "disable", "")):
            bazzite.esegui = lambda _c, _comando, p=prepara: pronta.__setitem__(0, p) or ""
            bazzite.fai(None, azione, scelta)
            if bazzite.dal_riavvio(azione) != dopo:
                problemi.append(f"dopo «{scelta}» dal riavvio vale {bazzite.dal_riavvio(azione)!r}")
        bazzite.esegui = lambda *_: ""
        try:
            bazzite.fai(None, azione, "enable")
            problemi.append("un comando che non fa niente sembra riuscito")
        except OSError:
            pass
        accesa[0] = "enable"  # e uno che cambia subito
        bazzite.fai(None, azione, "enable")
        if bazzite.dal_riavvio(azione):
            problemi.append("quello che vale già adesso non deve aspettare il riavvio")
    for nome, vero in veri.items():
        setattr(bazzite, nome, vero)
    return problemi


def controlla_aggiornamenti():
    import json

    import aggiorna

    def riga(messaggio, **altro):
        return json.dumps({"time": "2026-12-31T18:00:00Z", "level": "INFO", "msg": messaggio, **altro})

    def racconta(*righe):
        racconto = aggiorna.Racconto()
        for testo in ("Starting uupd-manual.service...", *righe):
            racconto.leggi(testo)
        return racconto

    problemi = []

    def deve(cosa, vero):
        if not vero:
            problemi.append(cosa)

    byte = json.dumps({"type": "ProgressBytes", "task": "pulling", "bytes": 500, "bytesTotal": 2000, "bytesCached": 9000, "steps": 1, "stepsTotal": 4})
    scarica = (riga("Updating", module="system", status="starting", description="Bootc"), riga("Updating", module="system", status="running", description="Downloading"),
               riga("Command output", module="system", status="running", output=byte))
    r = racconta(*scarica)
    deve("mentre scarica", (r.pezzo, r.fase, r.arrivati, r.tutti, r.finito) == ("system", "scarica", 500, 2000, None))
    prepara = (*scarica, riga("Updating", module="system", status="running", description="Deploying"))
    deve("mentre prepara", racconta(*prepara).fase == "prepara")
    programmi = (*prepara, riga("System module has completed.", module="system", status="finished", exit_code=0), riga("Updating", module="flatpak", status="starting", description="System Apps"))
    r = racconta(*programmi)
    deve("mentre aggiorna i programmi", r.pezzo == "flatpak" and r.fatti == {"system"} and not r.guasti)
    r = racconta(*programmi, riga("Flatpak module has completed.", module="flatpak", status="finished", exit_code=0), riga("Updates Completed Successfully"))
    deve("quando è andata bene", r.finito is True and r.fatti == {"system", "flatpak"})
    r = racconta(*scarica, riga("System module has failed.", module="system", status="finished", exit_code=1),
                 riga("module_fail", module="system", context="System Update", status="failed", exit_code=1, output="fetching blob: blob unknown to registry"), riga("Updates finished with errors!"))
    deve("quando va male", r.finito is False and "blob unknown" in r.guasti.get("system", "") and not r.fatti and aggiorna.INCIAMPO.search(r.guasti["system"]))
    deve("le righe che non sono sue", not any(racconta().leggi(x) for x in ("", "null", "[]", "12", '{"msg": "Updating"}', '{"msg": "Command output", "output": null}', '{"msg": "Command output", "output": "[1]"}')))
    deve("le misure", (aggiorna.quanto(1.94e9), aggiorna.quanto(3.4e8), aggiorna.quanto(8.1e8, 1.94e9)) in (("1,9 GB", "340 MB", "0,8"), ("1.9 GB", "340 MB", "0.8")))
    for immagine in ("ghcr.io/ublue-os/bazzite:stable", "ghcr.io/neferion/neferos:latest --apply", "neferos:testing", "ghcr.io/neferion/neferos-altra:testing"):
        esito = subprocess.run([aggiorna.AIUTANTE, "passa", immagine], capture_output=True, text=True, timeout=30)
        deve(f"non deve passare a {immagine}", esito.returncode and "NeferOS" in esito.stderr)
    nomi = {"bazzite": "", "bazzite-gnome": "", "bazzite-nvidia-open": "-nvidia", "bazzite-gnome-nvidia-open": "-nvidia", "bazzite-nvidia": "-nvidia-legacy", "bazzite-gnome-nvidia": "-nvidia-legacy"}
    deve("riconoscere l'edizione accesa", all(pc.edizione_accesa(nome) == driver for nome, driver in nomi.items()))
    con_i_driver = {"-nvidia", "-nvidia-legacy"} if Path("/usr/bin/nvidia-smi").exists() else {""}
    deve("sapere quali driver ci sono qui dentro", pc.edizione_accesa() in con_i_driver)
    problemi += giri_a_meta(aggiorna, scarica, riga)
    # Se un giorno uupd cambia parole la pagina funziona lo stesso, ma non sa più dire a che punto è
    uupd = Path("/usr/bin/uupd").read_bytes()
    for parola in ("Command output", "module_fail", "Updates Completed Successfully", "Updates finished with errors!", "Downloading", "Importing", "Deploying"):
        if parola.encode() not in uupd:
            print(f"::warning::Portale: uupd non dice più «{parola}», la pagina Aggiornamenti va rivista")
    return problemi


def giri_a_meta(aggiorna, scarica, riga):
    """Un giro di uupd che finisce senza dire com'è andato, e uno che non può nemmeno cominciare. Registro e systemd qui sono finti."""
    import os
    import time

    from gi.repository import GLib

    problemi, cartella, percorso = [], Path(tempfile.mkdtemp()), os.environ["PATH"]
    segno, aggiorna.CONTROLLATO = aggiorna.CONTROLLATO, cartella / "controllato"

    def ascolto():
        nuovo = object.__new__(aggiorna.Ascolto)
        vars(nuovo).update(racconto=aggiorna.Racconto(), in_corso="", andato=None, a_mano=True, stati={}, riprove=aggiorna.RIPROVE, attesa=0, voluto=True, rete=None, chiama=False, finiti=[], cambia=lambda: None)
        nuovo.finito = lambda: nuovo.finiti.append(nuovo.andato)
        return nuovo

    def aspetta(uno):
        fine = time.monotonic() + 15
        while not uno.finiti and time.monotonic() < fine:
            GLib.MainContext.default().iteration(False)
            time.sleep(0.02)

    def giro(che_cosa, atteso, righe, in_fondo=False):
        (cartella / "journalctl").write_text("#!/bin/sh\ncat <<'FINE'\n" + "\n".join(righe) + "\nFINE\nexec sleep 30\n")
        (cartella / "journalctl").chmod(0o755)
        aggiorna.CONTROLLATO.touch()
        os.utime(aggiorna.CONTROLLATO, (1000, 1000))
        uno = ascolto()
        uno.in_corso = aggiorna.A_MANO
        uno._segui([0] * 16)
        time.sleep(0.5)
        if in_fondo:
            aggiorna.CONTROLLATO.touch()
        uno.in_corso = ""
        aspetta(uno)
        if uno.finiti != [atteso] or uno.occupato:
            problemi.append(f"un giro {che_cosa}: com'è andato {uno.finiti} invece di {atteso}, ancora occupato {uno.occupato}")

    os.environ["PATH"] = f"{cartella}:{percorso}"
    giro("interrotto mentre scarica", False, scarica)
    giro("interrotto dopo un guasto", False, (*scarica, riga("module_fail", module="system", status="failed", exit_code=1, output="connection reset")))
    giro("che la persona non può leggere, arrivato in fondo", True, (), in_fondo=True)
    giro("che la persona non può leggere, interrotto", False, ())
    giro("andato bene", True, (*scarica, riga("Updates Completed Successfully")), in_fondo=True)
    os.environ["PATH"] = percorso

    senza = ascolto()
    senza.voluto = False
    senza._collega = lambda: (_ for _ in ()).throw(OSError("systemd non risponde"))
    senza.comincia()
    aspetta(senza)
    if senza.finiti != [False] or senza.occupato or "systemd non risponde" not in senza.racconto.guasti.get("system", ""):
        problemi.append(f"senza systemd «Cerca adesso» non lo dice: {senza.finiti}, ancora occupato {senza.occupato}")
    aggiorna.CONTROLLATO = segno
    shutil.rmtree(cartella)
    return problemi


def controlla_finestra():
    problemi = []

    def imprevisto(tipo, errore, dove):
        """Un errore dentro la finestra non la chiude, e la prova resterebbe ad aspettare."""
        problemi.append("".join(traceback.format_exception(tipo, errore, dove)))
        app.quit()

    sys.excepthook = imprevisto
    import lingua
    import portale
    from gi.repository import GLib
    from inglese import rimasto_in_italiano

    dimenticate = set()

    def sulla_barra():
        """Al primo accesso si chiede che barra si vuole. GNOME ne ha una sola, e non lo chiede."""
        app.finestra.chiedi_la_barra()
        if not lingua.ITALIANO:
            dimenticate.update(rimasto_in_italiano(app.finestra.get_visible_dialog()))
        app.finestra.get_visible_dialog().close()

    app = portale.App()
    passi, domande = ["inizio", *(s[0] for s in voci.SEZIONI)], [app.riavvia_in_windows] if pc.c_e_windows() else []
    if not pc.GNOME:
        domande.append(sulla_barra)
    cerca = {"office": 2, "ssh": 1, "audio": 1, "netflix": 1, "zzzz": 0}

    def quante():
        finestra, scatola = app.finestra, app.finestra.trovate.get_first_child()
        return len([r for righe in finestra.righe.values() for r in righe if scatola and r.is_ancestor(scatola)]) + len(list(finestra.trovati))

    def avanti():
        finestra = app.finestra
        if not finestra:
            problemi.append("la finestra non si è aperta")
        elif passi:
            nome = passi.pop(0)
            finestra.vai(nome)
            if finestra.pagine.get_visible_child_name() != nome:
                problemi.append(f"la sezione {nome} non si apre")
            if not lingua.ITALIANO:
                dimenticate.update(rimasto_in_italiano(finestra))
            return True
        elif cerca:
            testo, minimo = next(iter(cerca.items()))
            if finestra.cerca.get_text() != testo:
                finestra.cerca.set_text(testo)
                return True
            del cerca[testo]
            if quante() < minimo or not minimo and quante():
                problemi.append(f"cercando «{testo}» trova {quante()} voci")
            return True
        elif finestra.cerca.get_text():
            finestra.cerca.set_text("")
            return True
        elif pc.accensione() and [r.get_selected() for r in finestra.accensioni if r.get_visible()] != [0, 2, 1]:
            problemi.append(f"il menu di accensione si mostra così: {[(r.cosa, r.get_visible(), r.get_selected()) for r in finestra.accensioni]}")
        elif domande:
            domande.pop()()
            return True
        elif pc.c_e_windows() and not finestra.get_visible_dialog():
            problemi.append("«Riavvia in Windows» non apre niente")
        elif len(finestra.barre) != (not pc.GNOME):
            problemi.append(f"la scelta della barra c'è {len(finestra.barre)} volte")
        app.quit()
        return False

    GLib.timeout_add(700, avanti)
    app.run([])
    return problemi + [f"è rimasto in italiano: {scritta}" for scritta in sorted(dimenticate)]


def controlla_riavvio():
    """Alla fine di un aggiornamento: la domanda se la finestra è davanti, una notifica se la persona è altrove o ha chiuso, niente se non serve
    riavviare. Aggiornamento, notifiche e riavvio sono finti: quelli veri li prova giro/prove/pagina.py."""
    import time

    import aggiorna
    import portale
    from gi.repository import GLib
    from lingua import dico

    problemi, riavvii, com_e = [], [], {"davanti": True, "pronta": "4 gennaio 2027"}

    class Finta:
        numero, gettone, risposte = 0, "", {}

        def __init__(self, *_):
            com_e["notifica"] = self

        def manda(self, _titolo, _testo, risposte, _chiusa, urgente):
            self.numero, self.risposte = 1, risposte

        def ritira(self):
            self.numero = 0

        def rispondi(self, quale):
            self.ritira()
            self.risposte[quale][1]()

    def niente(_ascolto):
        raise OSError("qui systemd non c'è")

    portale.Notifica, portale.Portale.is_active, aggiorna.Ascolto._collega = Finta, lambda _f: com_e["davanti"], niente
    pc.versione = lambda testo=None: {"immagine": "ghcr.io/neferion/neferos", "canale": "testing", "data": "1 gennaio 2027", "pronta": com_e["pronta"], "in_arrivo": "", "prima": ""}
    pc.riavvia = lambda: riavvii.append(True)
    app = portale.App()

    def finisce(davanti=True, a_mano=True, pronta="4 gennaio 2027", guasti=None):
        com_e.update(davanti=davanti, pronta=pronta)
        pagina = app.finestra.aggiornamenti
        pagina.ascolto.a_mano, pagina.ascolto.voluto, pagina.ascolto.andato = a_mano, False, not guasti
        pagina.ascolto.racconto.guasti = guasti or {}
        pagina._finito()

    def dice(andato, controllo, frase, pronta=""):
        """Che cosa c'è scritto in grande, secondo com'è andato l'ultimo giro e quando è stato l'ultimo controllo riuscito."""
        def metti():
            com_e["pronta"] = pronta
            app.finestra.versione = pc.versione()
            pagina = app.finestra.aggiornamenti
            pagina.ascolto.voluto, pagina.ascolto.andato, pagina.ascolto.racconto.guasti, pagina.controllo = False, andato, {}, controllo and time.time() - controllo
            pagina.mostra()

        def guarda():
            if (ora := app.finestra.aggiornamenti.titolo.get_label()) != dico(frase):
                problemi.append(f"ultimo giro {andato}, ultimo controllo {controllo} secondi fa: c'è scritto «{ora}» invece di «{dico(frase)}»")

        return metti, guarda

    def chiusa_a_meta():
        app.finestra.aggiornamenti.ascolto.a_mano = app.finestra.aggiornamenti.ascolto.voluto = True
        app.finestra.close()

    def torna():
        com_e["davanti"] = True
        app.finestra._di_nuovo_davanti()

    def deve(che_cosa, domanda=False, pulsanti=(), visibile=True):
        aperta, notifica = app.finestra.get_visible_dialog(), com_e["notifica"]
        ora = bool(aperta), sorted(notifica.risposte) if notifica.numero else [], app.finestra.get_visible()
        if ora != (domanda, sorted(pulsanti), visibile):
            problemi.append(f"{che_cosa}: domanda, notifica e finestra sono {ora}")
        if aperta:
            aperta.close()

    tutti = ("default", "riavvia", "poi")
    passi = [
        (lambda: app.finestra.vai("aggiornamenti"), lambda: deve("appena aperta")),
        (finisce, lambda: deve("finestra davanti", domanda=True)),
        (lambda: finisce(pronta=""), lambda: deve("niente di nuovo")),
        dice(True, None, "NeferOS è aggiornato"),
        dice(None, 3600, "NeferOS è aggiornato"),
        dice(None, 10 * 24 * 3600, "Controlla se ci sono aggiornamenti"),
        dice(None, None, "Controlla se ci sono aggiornamenti"),
        dice(False, 3600, "L'aggiornamento si è interrotto"),
        dice(False, 3600, "La versione nuova è pronta", pronta="4 gennaio 2027"),
        (lambda: finisce(a_mano=False), lambda: deve("automatico, ma lo sta guardando", domanda=True)),
        (lambda: finisce(davanti=False, a_mano=False), lambda: deve("automatico, e la persona è altrove")),
        (lambda: finisce(guasti={"system": "rete"}), lambda: deve("andata male, e lo vede")),
        (lambda: finisce(davanti=False, guasti={"system": "rete"}), lambda: deve("andata male, e la persona è altrove")),
        (lambda: finisce(davanti=False, guasti={"flatpak": "rete"}), lambda: deve("solo un programma è andato male", pulsanti=tutti)),
        (torna, lambda: deve("torna sulla finestra", domanda=True)),
        (lambda: finisce(davanti=False), lambda: deve("la persona è altrove", pulsanti=tutti)),
        (lambda: com_e["notifica"].rispondi("poi"), lambda: deve("più tardi")),
        (torna, lambda: deve("dopo «più tardi» non lo chiede di nuovo")),
        (lambda: finisce(davanti=False), lambda: deve("la persona è altrove, di nuovo", pulsanti=tutti)),
        (lambda: com_e["notifica"].rispondi("riavvia"), lambda: deve("riavvia adesso")),
        (chiusa_a_meta, lambda: deve("chiusa a metà", visibile=False)),
        (lambda: finisce(davanti=False), lambda: deve("chiusa, e ha finito", pulsanti=tutti, visibile=False)),
        (lambda: com_e["notifica"].rispondi("poi"), lambda: problemi.append("dopo la risposta il programma nascosto resta acceso")),
    ]

    def avanti(controlla=None):
        if controlla:
            controlla()
        if passi and not problemi:
            fai, poi = passi.pop(0)
            fai()
            GLib.timeout_add(600, avanti, poi)
        else:
            app.quit()
        return False

    GLib.timeout_add(900, avanti)
    app.run([])
    if not problemi and (passi or riavvii != [True]):
        problemi.append(f"mancano {len(passi)} passi, riavvii {riavvii}")
    return problemi


def controlla_windows():
    def rotta():
        raise sistema.Problema("È una prova")

    # Su KDE deve comparire la domanda, su GNOME, che chiede da sé, il racconto di quello che non è andato
    pc.c_e_windows, pc.riavvia_in_windows = lambda: True, rotta
    pc.accensione = lambda: {"chiede": True, "secondi": 10, "chi": "ultimo", "windows": "AAAA-BBBB", "bitlocker": True}
    return controlla_finestra()


def controlla_dischi():
    import computer

    def parte(nome, fs, grande, *dove, etichetta=None, tipo="part", genere=None, figli=(), **altro):
        return {"path": f"/dev/{nome}", "label": etichetta, "fstype": fs, "size": int(grande), "mountpoints": list(dove) or [None], "type": tipo, "parttype": genere,
                "rm": False, "hotplug": False, "tran": None, **({"children": list(figli)} if figli else {}), **altro}

    efi, servizio, ripristino = "c12a7328-f81f-11d2-ba4b-00a0c93ec93b", "e3c9e316-0b5c-4db8-817d-f92df00215ae", "de94bba4-06d1-4d40-a16a-bfd50179d6ac"
    windows = parte("nvme1n1", None, 2e12, tipo="disk", tran="nvme", figli=[
        parte("nvme1n1p1", "vfat", 1e8, genere=efi), parte("nvme1n1p2", None, 1.6e7, genere=servizio),
        parte("nvme1n1p3", "ntfs", 2e12), parte("nvme1n1p4", "ntfs", 8e8, genere=ripristino), parte("nvme1n1p5", "ntfs", 6e8)])
    prove = {
        "dalla nostra ISO": [parte("nvme0n1", None, 1e12, tipo="disk", tran="nvme", figli=[
            parte("nvme0n1p1", "vfat", 6e8, "/boot/efi", genere=efi), parte("nvme0n1p2", "ext4", 2e9, "/boot"),
            parte("nvme0n1p3", "btrfs", 1e12, "/var/home", "/var", "/sysroot", "/etc", etichetta="fedora")])],
        "in una partizione sola": [parte("vda", None, 1e11, tipo="disk", figli=[
            parte("vda2", "vfat", 5e8, "/boot/efi", genere=efi), parte("vda3", "btrfs", 1e11, "/var", "/sysroot", "/boot", "/etc", etichetta="root")])],
        "cifrato": [parte("sda", None, 1e12, tipo="disk", tran="sata", figli=[
            parte("sda2", "ext4", 2e9, "/boot"), parte("sda3", "crypto_LUKS", 1e12, figli=[parte("mapper/luks", "btrfs", 1e12, "/sysroot", "/var", tipo="crypt")])])],
    }
    problemi = []
    for come, elenco in prove.items():
        altri = [parte("sda", None, 6.2e10, tipo="disk", tran="usb", rm=True, hotplug=True, figli=[parte("sda1", "exfat", 6.2e10, etichetta="CHIAVETTA")]),
                 windows, parte("sdb", None, 4e12, tipo="disk", tran="sata", figli=[parte("sdb1", "ext4", 4e12, etichetta="Giochi")]),
                 parte("sdd", None, 1e12, tipo="disk", tran="sata", figli=[parte("sdd1", None, 1.6e7, genere=servizio), parte("sdd2", "ntfs", 1e12)]),
                 parte("zram0", "swap", 8e9, "[SWAP]", tipo="disk"), parte("loop0", "squashfs", 1e8, tipo="loop")]
        visti = [(d.nome, d.disegno) for d in computer.dischi([*altri, *elenco])]
        attesi = [("NeferOS", "drive-harddisk-root"), ("Windows", "drive-harddisk"), ("Giochi", "drive-harddisk"),
                  (computer.dico("Disco da {0}", computer.misura(1e12)), "drive-harddisk"), ("CHIAVETTA", "drive-removable-media")]
        if visti != attesi:
            problemi.append(f"{come}: {visti} invece di {attesi}")
    return problemi


def controlla_icone():
    import scrivania

    tutte, sul_desktop = scrivania.tutte(), scrivania._sul_desktop()
    problemi = [f"{i.id}: manca il disegno {i.disegno}" for i in (*tutte, scrivania.la_scrivania())
                if not any(c.rglob(f"{i.disegno}.*") for c in (Path("/usr/share/icons/WhiteSur"), Path("/usr/share/icons/hicolor")))]
    if len(tutte) != 11:
        problemi.append(f"le icone fra cui scegliere sono {len(tutte)}")
    sul_desktop.mkdir(parents=True, exist_ok=True)
    (sul_desktop / "Gioco.desktop").write_text("[Desktop Entry]\nType=Application\nExec=true\nName=Gioco\n", encoding="utf-8")
    for icona in tutte:
        scrivania.metti(icona.id, True)
        scrivania.metti(icona.id, True)
    if scrivania.scelte() != {i.id for i in tutte}:
        problemi.append(f"messe tutte, ci sono solo {scrivania.scelte()}")
    if pc.GNOME:
        print("\n".join(f"{i.id}|{i.sotto or i.nome}|{i.disegno}" for i in tutte))
        sys.exit("\n".join(problemi) or 0)
    for file in scrivania._nostre().values():
        esito = subprocess.run(["desktop-file-validate", file], capture_output=True, text=True)
        # EmptyIcon, il disegno del cestino vuoto, la conosce solo KDE
        problemi += [r for r in esito.stdout.splitlines() if ": error: " in r and '"EmptyIcon"' not in r]
    # Una a cui la persona ha cambiato nome resta la stessa, e si toglie lo stesso
    scrivania._nostre()["rete"].rename(sul_desktop / "La mia rete.desktop")
    for icona in tutte:
        scrivania.metti(icona.id, False)
    if [f.name for f in sul_desktop.iterdir()] != ["Gioco.desktop"]:
        problemi.append(f"tolte tutte, sul desktop resta {[f.name for f in sul_desktop.iterdir()]}")
    return problemi


def togli_le_icone():
    import scrivania

    for icona in scrivania.tutte():
        scrivania.metti(icona.id, False)
    return []


def controlla_barra():
    """Dalla barra di NeferOS a quella come su Windows e ritorno, con un Plasma finto: qui il desktop non c'e'. Quello vero lo prova giro/prove/barra.py."""
    import scrivania

    def pannello(dove, *pezzi):
        return {"location": dove, "height": 2, "config": {"/": {"formfactor": "2"}}, "applets": [{"plugin": p, "config": {"/General": dict(c)}} for p, c in pezzi]}

    menu, app = ("org.kde.plasma.kickoff", {"icon": "neferos-symbolic"}), ("org.kde.plasma.icontasks", {"launchers": "applications:a.desktop,applications:b.desktop"})
    suoi = [pannello("top", menu, ("org.kde.plasma.systemmonitor", {"title": "Carico, in percento"})), pannello("bottom", app)]
    di_windows = [pannello("bottom", menu, app)]
    adesso, scritti, problemi = {"pannelli": suoi}, [], []

    def plasma(metodo, *script):
        if metodo == "dumpCurrentLayoutJS":
            return list(f"var plasma = getApiVersion(1);\n\nvar layout = {json.dumps({'panels': adesso['pannelli'], 'desktops': []}, indent=4)}\n;\n\nplasma.loadSerializedLayout(layout);\n".encode())
        if script == (barra.GUARDA,):
            return json.dumps([[p["location"], [w["plugin"] for w in p["applets"]]] for p in adesso["pannelli"]])
        scritti.append(script[0])
        adesso["pannelli"] = di_windows if adesso["pannelli"] is suoi else suoi
        return ""

    barra._plasma, barra._chiama, scrivania.Gio = plasma, lambda *_: None, type("Muto", (), {"bus_get_sync": staticmethod(lambda _b: type("B", (), {"call_sync": lambda *_: None})()), "BusType": barra.Gio.BusType, "DBusCallFlags": barra.Gio.DBusCallFlags})
    kwin = sistema.CONFIG / "kwinrc"
    kwin.parent.mkdir(parents=True, exist_ok=True)
    kwin.write_text("[Compositing]\nButtonsOnLeft=no\n\n[org.kde.kdecoration2]\nButtonsOnRight=IX\n", encoding="utf-8")
    barra.metti("windows")
    barra.metti("windows")  # c'e' gia': non deve fare niente
    if len(scritti) != 1 or 'barra.location = "bottom"' not in scritti[0] or "org.kde.konsole.desktop" not in scritti[0]:
        problemi.append(f"la barra come su Windows non e' quella giusta: {scritti}")
    if barra._pulsanti_scelti() != barra.PULSANTI or scrivania.scelte() != set(barra.SUL_DESKTOP):
        problemi.append(f"pulsanti {barra._pulsanti_scelti()}, icone {scrivania.scelte()}")
    bordo = "theme=__aurorae__svg__NeferOS-notte-windows"
    if bordo not in kwin.read_text(encoding="utf-8"):
        problemi.append("con la barra come su Windows i pulsanti delle finestre non cambiano forma")
    scrivania.metti("rete", True)
    barra.metti("neferos")
    if barra._pulsanti_scelti() != {"ButtonsOnLeft": None, "ButtonsOnRight": "IX"} or scrivania.scelte() != {"rete"} or bordo in kwin.read_text(encoding="utf-8") or "[$d]" in kwin.read_text(encoding="utf-8"):
        problemi.append(f"al ritorno pulsanti {barra._pulsanti_scelti()}, icone {scrivania.scelte()}, {kwin.read_text(encoding='utf-8')}")
    rimessi = json.loads(re.search(r"loadSerializedLayout\((\{.*\})\);", scritti[-1])[1])["panels"]
    if rimessi[1]["applets"][0]["config"]["/General"]["launchers"] != ["applications:a.desktop", "applications:b.desktop"] or rimessi[0]["applets"][1]["config"]["/General"]["title"] != "Carico, in percento":
        problemi.append(f"i pannelli messi da parte non tornano com'erano: {rimessi}")
    if "// --- Barra in alto ---" not in barra.costruisci("neferos") or "wallpaperPlugin" in barra.costruisci("neferos"):
        problemi.append("la barra di partenza non si riconosce piu' nella disposizione del tema")
    return problemi


def controlla_rete():
    def guarda(voce):
        indirizzo = f"https://flathub.org/api/v2/appstream/{voce.rif}"
        try:
            urllib.request.urlopen(urllib.request.Request(indirizzo, headers={"User-Agent": "NeferOS"}), timeout=30).close()
        except urllib.error.HTTPError as errore:
            return f"{voce.nome}: non è più su Flathub, {voce.rif}" if errore.code == 404 else None
        except OSError:
            return None  # la rete della build ha avuto un problema
        return None

    def logo(voce):
        return None if sistema.logo_ufficiale(voce) else f"{voce.nome}: logo non trovato"

    with concurrent.futures.ThreadPoolExecutor(8) as squadra, tempfile.TemporaryDirectory() as prov:
        sistema.CACHE = Path(prov)
        trovati = [*squadra.map(guarda, [v for v in voci.programmi() if v.tipo == "flatpak"]), *squadra.map(logo, [v for v in voci.programmi() if v.logo])]
    return [p for p in trovati if p]


PROVE = {"voci": controlla_voci, "aggiornamenti": controlla_aggiornamenti, "finestra": controlla_finestra, "windows": controlla_windows, "rete": controlla_rete, "dischi": controlla_dischi, "icone": controlla_icone,
         "barra": controlla_barra, "icone-via": togli_le_icone, "riavvio": controlla_riavvio}
problemi = PROVE[sys.argv[1]]()
print("\n".join(problemi))
sys.exit(bool(problemi))
