"""Controlli sul Portale NeferOS, da usare durante la build.

  voci       ogni voce è completa, quello che apre c'è, e la password arriva a chi la chiede. Le voci di Bazzite che
             mancano o sono nuove non bloccano niente: il Portale se ne accorge da solo, e qui si segnalano
  finestra   la finestra si apre, gira tutte le sezioni e cerca, senza errori (serve uno schermo, anche finto). Con il
             sistema in inglese controlla anche che non sia rimasto niente in italiano
  windows    lo stesso, ma come su un PC che ha anche Windows
  rete       i programmi sono ancora su Flathub, e i servizi hanno il loro logo
"""

import concurrent.futures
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
    problemi += [f"non si apre: {dove}" for _t, _x, dove in voci.DA_WINDOWS if dove and dove not in pc.APRI and dove not in ("exe", "ufficio")]
    for tema in pc.temi():
        if not (CARTELLA / f"{'gnome' if pc.GNOME else 'kde'}-{tema}.jpg").exists():
            problemi.append(f"manca l'anteprima del tema {tema}")
    problemi += [f"sfondo {n}: manca l'anteprima" for n, anteprima, _c in pc.sfondi() if not anteprima.exists()]
    if len(azioni) < 40:
        problemi.append(f"delle voci di Bazzite se ne leggono solo {len(azioni)}: il suo Portale è cambiato")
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
    print(f"{len(azioni)} voci di Bazzite, {len(nostre)} nostre, {len(programmi)} programmi e servizi")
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

    app = portale.App()
    passi, domande = ["inizio", *(s[0] for s in voci.SEZIONI)], [app.riavvia_in_windows] if pc.c_e_windows() else []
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
        elif domande:
            domande.pop()()
            return True
        elif pc.c_e_windows() and not finestra.get_visible_dialog():
            problemi.append("«Riavvia in Windows» non apre niente")
        app.quit()
        return False

    GLib.timeout_add(700, avanti)
    app.run([])
    return problemi + [f"è rimasto in italiano: {scritta}" for scritta in sorted(dimenticate)]


def controlla_windows():
    def rotta():
        raise sistema.Problema("È una prova")

    # Su KDE deve comparire la domanda, su GNOME, che chiede da sé, il racconto di quello che non è andato
    pc.c_e_windows, pc.riavvia_in_windows = lambda: True, rotta
    return controlla_finestra()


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


problemi = {"voci": controlla_voci, "finestra": controlla_finestra, "windows": controlla_windows, "rete": controlla_rete}[sys.argv[1]]()
print("\n".join(problemi))
sys.exit(bool(problemi))
