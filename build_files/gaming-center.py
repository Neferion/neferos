"""Controlli sul Gaming Center, da usare durante la build.

  catalogo   ogni voce è completa e la sua icona esiste
  steam      Proton e opzioni di avvio si scrivono nei file di Steam senza cambiare altro, e si torna indietro. Mentre
             un gioco si scarica avvisa solo se c'è qualcosa da fare o da sapere
  finestra   la finestra si apre, si gira tutte le sezioni, cerca, apre le schede dei giochi e li prepara, senza errori
             (serve uno schermo, anche finto). La guida è quella piccola in guida-prova.json, così non dipende dalla rete.
             Con il sistema in inglese controlla anche che non sia rimasto niente in italiano
  rete       i programmi del catalogo si trovano ancora dove li cerca, GE-Proton, XLM, Claude e ChatGPT compresi, e la
             guida ai giochi pubblicata si legge tutta
"""

import concurrent.futures
import gzip
import json
import os
import re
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
        if voce.tipo not in ("sistema", "flatpak", "lutris", "web", "steam", "appimage", "pacchetto", "ffxiv", "portale", "pagina"):
            problemi.append(f"{voce.id}: tipo sconosciuto {voce.tipo}")
        if not (voce.nome and voce.testo and voce.rif):
            problemi.append(f"{voce.id}: manca il nome, la descrizione o il riferimento")
        if voce.tipo in ("lutris", "appimage") and voce.rif.count("|") != 1:
            problemi.append(f"{voce.id}: in rif servono due parti, vedi l'inizio del catalogo")
        if voce.tipo == "sistema" and not Path(f"/usr/share/applications/{voce.rif}.desktop").exists():
            problemi.append(f"{voce.id}: {voce.rif}.desktop non è nell'immagine")
        if voce.avvio and voce.tipo != "portale" and not Path(f"/usr/share/applications/{voce.avvio}.desktop").exists():
            problemi.append(f"{voce.id}: {voce.avvio}.desktop non è nell'immagine")
        if voce.remoto != "flathub" and voce.remoto not in catalogo.DEPOSITI:
            problemi.append(f"{voce.id}: deposito sconosciuto {voce.remoto}")
        if voce.icona.startswith("gc-"):
            trovata = (CARTELLA / f"icone/{voce.icona}.svg").exists()
        else:
            # I temi di KDE hanno apps/scalable, gli altri scalable/apps
            trovata = not voce.icona or any(any(Path("/usr/share/icons").glob(f"*/{dove}/{voce.icona}.*")) for dove in ("apps/*", "*/apps"))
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
    # I depositi dei produttori si aggiungono come con il comando di flatpak, che controlla anche la firma dell'elenco dei programmi
    import sistema

    with tempfile.TemporaryDirectory() as prov:
        impianto = sistema.Flatpak.Installation.new_for_path(sistema.Gio.File.new_for_path(prov), True, None)
        for deposito in ("flathub", *catalogo.DEPOSITI) * 2:
            sistema._aggiungi_deposito(impianto, deposito, Path("/etc/flatpak/remotes.d/flathub.flatpakrepo").read_bytes(), sistema.in_silenzio())
        if Path(prov, "repo/config").read_text(encoding="utf-8").split().count("gpg-verify-summary=true") != 1 + len(catalogo.DEPOSITI):
            problemi.append("i depositi dei produttori si aggiungono senza controllare tutte le firme")
    problemi += controlla_letture()
    for _nome, _titolo, simbolo, _testo, _gruppi in catalogo.SEZIONI:
        if not (CARTELLA / f"icone/{simbolo}.svg").exists():
            problemi.append(f"manca il simbolo {simbolo}")
    print(f"{len(voci)} voci")
    return problemi


def controlla_letture():
    """Quello che si legge dal PC e da Internet, quando non è come al solito."""
    import time
    from datetime import UTC, datetime

    import guida
    import sistema

    problemi = []

    def aspetto(cosa, trovato, giusto):
        if trovato != giusto:
            problemi.append(f"{cosa}: mi aspettavo {giusto}, e trovo {trovato}")

    # Le opzioni di avvio della guida diventano un comando: quelle che non sono semplici si fermano qui
    buone = [("prima", 'LD_PRELOAD=""'), ("prima", "PROTON_USE_WOW64=1"), ("dopo", "-provider Portal"), ("dopo", "/WineDetectionEnabled:False"), ("dopo", "--launcher-skip")]
    cattive = [("dopo", "; rm -rf ~"), ("dopo", "-a | sh"), ("dopo", "-a && sh"), ("dopo", "$(sh)"), ("dopo", "`sh`"), ("dopo", "-a\nsh"), ("dopo", '-a "b"'), ("dopo", "-a > b"),
               ("prima", "A=1 sh"), ("prima", "A=$(sh)"), ("prima", "A=1;sh"), ("prima", "sh"), ("prima", "LD_PRELOAD=/tmp/a.so"), ("altrove", "-a")]
    finta = type("Guida", (), {"dati": {"opzioni": {str(n): (dove, "", "", "") for n, (dove, _s) in enumerate(buone + cattive)}}})
    passate = guida._opzioni({"o": [(str(n), scritta, 99) for n, (_d, scritta) in enumerate(buone + cattive)], "mie": [("dopo", "$(sh)", "", "")]}, finta, "")
    aspetto("opzioni di avvio che passano", [opzione[:2] for opzione in passate], buone)

    # GE-Proton: l'ultimo che è fuori da almeno due giorni, e mai indietro
    def uscita(nome, giorni, **altro):
        pezzi = [{"name": f"{nome}{fine}", "browser_download_url": f"https://x/{nome}{fine}"} for fine in altro.pop("pezzi", (".tar.gz", ".sha512sum"))]
        return {"published_at": datetime.fromtimestamp(time.time() - giorni * 86400, UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "draft": False, "prerelease": False, "assets": pezzi} | altro

    vera, elenco = sistema._scarica, [uscita("GE-9", 0.2), uscita("GE-8", 1.9), uscita("GE-7", 5, prerelease=True), uscita("GE-6", 6, pezzi=(".tar.gz",)), uscita("GE-5", 7), uscita("GE-4", 30)]
    try:
        sistema._scarica = lambda _indirizzo: json.dumps(elenco)
        aspetto("GE-Proton da installare", sistema.ultimo_ge()[0], "GE-5")
        aspetto("GE-Proton, chi ha quello di oggi", sistema.ultimo_ge("GE-9")[0], "GE-9")
        aspetto("GE-Proton, chi ne ha uno vecchio", sistema.ultimo_ge("GE-4")[0], "GE-5")
        elenco[2:] = []
        aspetto("GE-Proton, se sono tutti nuovi", sistema.ultimo_ge()[0], "GE-9")
    finally:
        sistema._scarica = vera

    with tempfile.TemporaryDirectory() as casa:
        config, sistema.CONFIG = sistema.CONFIG, Path(casa)
        file = sistema.CONFIG / "environment.d" / sistema.AMBIENTE["dlss"][0]
        file.parent.mkdir()
        for riga, acceso in (("=1", True), ('="1"', True), ("=0", False), ('="0"', False), ("='0'", False), ("=", False), ('=""', False), ("=1\nPROTON_DLSS_UPGRADE=0", False), ("=310.2.1", True)):
            file.write_text(f"PROTON_DLSS_UPGRADE{riga}\n")
            aspetto(f"DLSS con «{riga}»", sistema.ambiente_acceso("dlss"), acceso)
        sistema.CONFIG = config
    prima = dict(os.environ)
    for valore, giusto in (("10G", 10), ("20", 20), ("512M", 0.5), ("tanta", None), (None, None)):
        os.environ.pop("MESA_SHADER_CACHE_MAX_SIZE", None)
        os.environ |= {"MESA_SHADER_CACHE_MAX_SIZE": valore} if valore else {}
        aspetto(f"shader con {valore}", sistema.tetto_shader(), giusto)
        print(*sistema.gia_attive()[2][1:])
    os.environ.clear()
    os.environ |= prima
    return problemi


def finto_steam():
    """Una cartella di Steam con due account e qualche gioco, com'è quando Steam è chiuso. Da chiamare in una HOME di prova."""
    import prepara
    import steam

    def scrivi(file, contenuto):
        file = steam.STEAM / file
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(steam.come_steam(contenuto))

    def dentro(percorso, contenuto):
        for nome in reversed(percorso):
            contenuto = {nome: contenuto}
        return contenuto

    scrivi("config/config.vdf", dentro(steam.PROTON, {"0": {"name": "proton_experimental", "config": "", "priority": "75"}}))
    scrivi("config/loginusers.vdf", {"users": {"76561197960265733": {"AccountName": "altro", "MostRecent": "0"},
                                               "76561197960287930": {"AccountName": "nefer", "MostRecent": "1"}}})
    for account in ("5", "22202"):
        scrivi(f"userdata/{account}/config/localconfig.vdf", dentro(steam.GIOCHI, {"1091500": {"LaunchOptions": 'mangohud "a b" %command%', "Playtime": "7540"}}))
    # Assetto Corsa vuole GE-Proton, Space Marine 2 Proton 9.0, The Witcher 3 un'opzione, Isaac la versione per Windows
    for numero, nome, stato in (("244210", "Assetto Corsa", "4"), ("2183900", "Space Marine 2", "4"), ("292030", "The Witcher 3", "4"),
                                ("250900", "Isaac", "1026"), ("1091500", "Cyberpunk 2077", "4"), ("1671200", "Honkai", "4"), ("1172470", "Apex", "4")):
        scrivi(f"steamapps/appmanifest_{numero}.acf", {"AppState": {"appid": numero, "name": nome, "StateFlags": stato, "SizeOnDisk": "85000000000", "LastPlayed": "1798000000" if numero == "1091500" else "0"}})
    scrivi(f"compatibilitytools.d/{prepara.GE}/compatibilitytool.vdf", {"compatibilitytools": {"compat_tools": {prepara.GE: {"install_path": "."}}}})
    (steam.STRUMENTI / prepara.GE / ".neferos").write_text("GE-Proton1-1")


PREPARATI = ({"0": "proton_experimental", "244210": "GE-Proton-NeferOS", "2183900": "proton_9", "250900": "proton_11"},
             {"1091500": 'mangohud "a b" %command%', "292030": "%command% --launcher-skip"})


def guida_di_prova():
    import guida

    guida.CACHE.mkdir(parents=True, exist_ok=True)
    guida.FILE.write_bytes(gzip.compress((Path(__file__).parent / "guida-prova.json").read_bytes()))
    return guida.leggi()


def controlla_steam():
    problemi = []
    with tempfile.TemporaryDirectory() as casa:
        os.environ |= {"HOME": casa, "XDG_DATA_HOME": f"{casa}/dati", "XDG_CONFIG_HOME": f"{casa}/config", "XDG_CACHE_HOME": f"{casa}/cache"}
        import avvisi
        import guida
        import prepara
        import steam

        def aspetto(cosa, trovato, giusto):
            if trovato != giusto:
                problemi.append(f"{cosa}: mi aspettavo {giusto}, e trovo {trovato}")

        def scelte():
            return steam.scelte().proton, steam.scelte().opzioni

        def avvisati():
            """{numero: l'avviso ha il pulsante Prepara}, se quei giochi arrivassero adesso. Senza la posta, che qui non c'è."""
            trovati, chi_avvisa = {}, avvisi.Avvisi.__new__(avvisi.Avvisi)
            chi_avvisa.guida = letta
            chi_avvisa._manda = lambda numero, *altro, durata: trovati.update({numero: "prepara" in altro})
            for numero, gioco in guida.di_steam().items():
                chi_avvisa._avvisa(numero, gioco)
            return trovati

        letta = guida_di_prova()
        finto_steam()
        file = [steam.CONFIG, steam._opzioni_di("22202"), steam._opzioni_di("5")]
        prima = [f.read_text() for f in file]
        lavori, _a_posto = prepara.da_preparare(guida.di_steam(), letta, "nvidia", steam.scelte(), {})
        aspetto("giochi da preparare", set(lavori), {"244210", "2183900", "292030", "250900"})
        # Honkai vuole un Proton che va installato a mano, Apex è bloccato
        senza_pulsante = {"1671200": False, "1172470": False}
        aspetto("avvisi di giochi nuovi", avvisati(), dict.fromkeys(lavori, True) | senza_pulsante)
        prepara.scrivi(lavori)
        aspetto("avvisi di giochi già preparati", avvisati(), senza_pulsante)
        aspetto("preparati", scelte(), PREPARATI)
        aspetto("restano da preparare", prepara.da_preparare(guida.di_steam(), letta, "nvidia", steam.scelte(), prepara.fatti())[0], {})
        prepara.scrivi({"1091500": prepara.Lavoro("Cyberpunk 2077", None, (("prima", "SteamDeck=1"), ("dopo", "-dx11")))})
        aspetto("opzioni aggiunte a quelle della persona", scelte()[1]["1091500"], 'SteamDeck=1 mangohud "a b" %command% -dx11')
        for numero in (*lavori, "1091500"):
            prepara.rimetti(numero)
        # Resta solo la casella vuota di The Witcher 3, che prima non c'era
        vuota = "\t\t\t\t\t" + '"292030"\n' + "\t\t\t\t\t{\n\t\t\t\t\t}\n"
        aspetto("i file sono tornati com'erano", [f.read_text().replace(vuota, "") for f in file], prima)

        # In famiglia: due account di Steam sullo stesso PC. Il Proton è uno per tutti, le opzioni di avvio sono di ciascuno
        def entra(account):
            steam.UTENTI.write_text(steam.come_steam({"users": {str(76561197960265728 + int(a)): {"MostRecent": str(int(a == account))} for a in ("5", "22202")}}))
            aspetto("chi usa Steam", steam.scelte().account, account)

        dx11 = prepara.Lavoro("Cyberpunk 2077", None, (("dopo", "-dx11"),))
        prepara.FATTI.unlink()
        prepara.scrivi({"1091500": dx11, "292030": lavori["292030"]})
        mia = scelte()[1]["1091500"]
        entra("5")
        sua = file[2].read_text()
        aspetto("l'altro account è ancora da preparare", "292030" in prepara.da_preparare(guida.di_steam(), letta, "nvidia", steam.scelte(), prepara.fatti())[0], True)
        # Ha scelto da sé la stessa riga che al primo abbiamo scritto noi
        file[2].write_text(sua.replace(steam._fra_virgolette('mangohud "a b" %command%'), steam._fra_virgolette(mia)))
        aspetto("la stessa riga", scelte()[1]["1091500"], mia)
        prepara.rimetti("1091500")
        aspetto("quello che ha scelto un altro account resta", scelte()[1]["1091500"], mia)
        prepara.scrivi({"1091500": prepara.Lavoro("Cyberpunk 2077", None, (("prima", "PROTON_LOG=1"),))})
        entra("22202")
        prepara.rimetti("1091500")
        aspetto("al primo account torna la sua riga", scelte()[1]["1091500"], 'mangohud "a b" %command%')
        entra("5")
        aspetto("e all'altro resta quello che abbiamo messo", scelte()[1]["1091500"], f"PROTON_LOG=1 {mia}")
        prepara.rimetti("1091500")
        aspetto("finché non torna indietro anche lui", scelte()[1]["1091500"], mia)

        # Le prime versioni non scrivevano di chi erano le opzioni: si sa solo se su questo PC c'è un account solo
        vecchi = json.dumps({"292030": {"opzioni": ["", "%command% --launcher-skip"]}})
        prepara.FATTI.write_text(vecchi)
        aspetto("vecchio formato, due account", prepara.nostre(prepara.fatti()["292030"], "22202"), None)
        file[2].unlink()
        entra("22202")
        aspetto("vecchio formato, un account", prepara.nostre(prepara.fatti()["292030"], "22202"), ["", "%command% --launcher-skip"])
        prepara.rimetti("292030")
        aspetto("vecchio formato, si torna indietro", scelte()[1].get("292030"), None)

        # Il disco si riempie mentre scrive: o cambia tutto, o niente, anche quello che ci ricordiamo noi
        fotografia = [f.read_text() for f in (file[0], file[1], prepara.FATTI)]
        insieme = {"244210": prepara.Lavoro("Assetto Corsa", prepara.GE, (("dopo", "-dx11"),))}
        vero, quante = os.fsync, []
        for guasto in range(1, 5):
            def pieno(numero):
                quante.append(numero)
                if len(quante) == guasto:
                    raise OSError(28, "No space left on device")
                vero(numero)
            quante.clear()
            os.fsync = pieno
            try:
                prepara.scrivi(insieme)
                problemi.append(f"disco pieno alla scrittura {guasto}: non se n'è accorto")
            except OSError:
                pass
            finally:
                os.fsync = vero
            aspetto(f"disco pieno alla scrittura {guasto}", [f.read_text() for f in (file[0], file[1], prepara.FATTI)], fotografia)
            aspetto("niente file lasciati a metà", [str(f) for f in steam.STEAM.rglob(".*.neferos")], [])
        for rovinato in (prima[0][:-9], prima[0].replace('"name"', '"name', 1), prima[0].replace("}", "", 1)):
            file[0].write_text(rovinato)
            try:
                prepara.scrivi(lavori)
                problemi.append("ha scritto in un file rovinato")
            except steam.Problema:
                aspetto("un file rovinato non si tocca", file[0].read_text(), rovinato)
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
    import lingua
    import steam
    from gi.repository import GLib
    from inglese import rimasto_in_italiano

    dimenticate = set()
    prova = guida_di_prova()
    finto_steam()
    guida.voto_di_oggi = lambda _numero: ("Oro", 1234)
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
            if [f.get_child().voce.id for f in app.finestra.trovati] != ["battlenet", "curseforge", "wowupcf", "wowup"]:
                problemi.append("cercando World of Warcraft non escono Battle.net e i suoi addon")
            if [f.get_child().chiave for f in app.finestra.trovati_giochi] != ["world of warcraft"]:
                problemi.append("cercando World of Warcraft non esce la sua guida")
            while schede:
                app.finestra.mostra_gioco(schede.pop())
                for _dove, _scritta, interruttore in app.finestra.aperta.accese:
                    interruttore.set_active(not interruttore.get_active())
                if not lingua.ITALIANO:
                    dimenticate.update(rimasto_in_italiano(app.finestra.aperta))
            app.finestra.prepara(app.finestra.da_preparare)
            return True
        elif app.finestra.al_lavoro_su(*app.finestra.di_steam) or app.finestra.da_preparare:
            return True  # se non finisce mai se ne accorge chi mi ha chiamato, che ha un tempo massimo
        else:
            if (steam.scelte().proton, steam.scelte().opzioni) != PREPARATI:
                problemi.append(f"il pulsante Prepara ha scritto {steam.scelte()}")
            if not lingua.ITALIANO:
                dimenticate.update(rimasto_in_italiano(app.finestra))
        app.quit()
        return False

    GLib.timeout_add(700, avanti)
    app.run([])
    return problemi + [f"è rimasto in italiano: {scritta}" for scritta in sorted(dimenticate)]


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
        elif voce.tipo in ("web", "pagina"):
            indirizzi[voce.id] = voce.rif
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
    """I pacchetti si cercano come fa il programma, con firme e impronte, senza scaricarli. I loghi si scaricano."""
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
            problemi.append(f"{voce.nome}: logo non trovato")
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
        problemi += [f"guida: {voce['t']} ha un'opzione che non passa, {scritta}" for dove in ("steam", "altri") for voce in letta.dati[dove].values()
                     for posto, scritta in [(letta.dati["opzioni"][o[0]][0], o[1]) for o in voce.get("o", ())] + [m[:2] for m in voce.get("mie", ())] if not guida.sicura(posto, scritta)]
        print(f"guida del {letta.dati['fatta']}: {len(letta.nomi)} giochi")
    else:
        print("guida ai giochi: non scaricata")
    for indirizzo, _impronta in (ffxiv.GPOSINGWAY, ffxiv.COMPILATORE, ffxiv.RESHADE):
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

    import ffxiv

    def esiste(indirizzo):
        richiesta = urllib.request.Request(indirizzo, method="HEAD", headers={"User-Agent": "NeferOS"})
        with urllib.request.urlopen(richiesta, timeout=30) as risposta:
            return risposta.url

    problemi = []
    # Questi sono fermi a una versione, con la sua impronta: quando ne esce una nuova si prova, e si aggiorna a mano
    fermi = {"XLM": sistema.XLM[0], "i filtri di Final Fantasy XIV": ffxiv.GPOSINGWAY[0]}
    for nome in ("GE-Proton", *fermi):
        try:
            if nome in fermi:
                esiste(fermi[nome])
                progetto, versione = re.fullmatch(r"(.*)/releases/download/([^/]+)/.*", fermi[nome]).groups()
                if (ultima := esiste(f"{progetto}/releases/latest").rsplit("/", 1)[-1]) != versione:
                    problemi.append(f"{nome}: è uscita la versione {ultima}, e noi siamo alla {versione}")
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


problemi = {"catalogo": controlla_catalogo, "steam": controlla_steam, "finestra": controlla_finestra, "rete": controlla_rete}[sys.argv[1]]()
print("\n".join(problemi))
sys.exit(bool(problemi))
