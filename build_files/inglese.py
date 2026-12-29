"""NeferOS in inglese: a nessuna frase deve mancare la sua.

  parole     le frasi scritte nel codice con dico() e quelle dei cataloghi, contro i file inglese.json: quelle che mancano,
             quelle che non servono più, quelle con i pezzi {0} {1} sbagliati. E nei comandi quelle scritte senza dico
  elenco     stampa quelle che mancano, gruppo per gruppo, da copiare in inglese.json

Con un secondo argomento guarda un'altra cartella al posto di /usr/share/neferos: per provarlo fuori dall'immagine.
Le finestre vere le controlla rimasto_in_italiano(), che usano gaming-center.py e portale.py quando girano in inglese.
"""

import ast
import json
import os
import re
import sys
from pathlib import Path

BASE = Path(sys.argv[2] if len(sys.argv) > 2 else "/usr/share/neferos")
# Le parole che in inglese non esistono: bastano a riconoscere una frase dimenticata
SPIE = re.compile(r"[àèéìòù]|\b(?:il|lo|gli|la|le|di|del|dello|della|dei|degli|delle|dal|dalla|con|che|non(?!-)|una|uno|nel|nella|alla|sul|sulla|questo|questa|quello|quella|tuo|tua|tuoi|tue|sono|puoi"
                  r"|giochi|programmi|impostazioni|installa|togli|apri|avvia|annulla|chiudi|aggiorna|scegli|spegni|accendi|riavvia|pronto|fatto)\b", re.I)


def frasi_di(nodo):
    """Le frasi che può valere il primo argomento di dico(): quella scritta lì, o tutte e due quelle di un "se"."""
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
        return [nodo.value]
    if isinstance(nodo, ast.IfExp):
        return frasi_di(nodo.body) + frasi_di(nodo.orelse)
    return []


def nel_codice():
    """{frase: il file in cui sta}"""
    trovate, problemi = {}, []
    for file in sorted(BASE.glob("*/*.py")):
        for nodo in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
            if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id == "dico":
                if isinstance(nodo.args[0], ast.JoinedStr):
                    problemi.append(f"{file.name}, riga {nodo.lineno}: in dico() quello che cambia va dopo la frase, non dentro")
                for frase in frasi_di(nodo.args[0]):
                    trovate.setdefault(frase, f"{file.parent.name}/{file.stem}")
                    buchi = {int(n) for n in re.findall(r"\{(\d)\}", frase)}
                    pezzi = nodo.args[1:]
                    if not any(isinstance(p, ast.Starred) for p in pezzi) and buchi != set(range(len(pezzi))):
                        problemi.append(f"{file.name}, riga {nodo.lineno}: pezzi e posti non tornano in «{frase}»")
    return trovate, problemi


def nei_cataloghi():
    """{frase: gruppo} di quello che i cataloghi traducono da soli, e i nomi e le parole da cercare, che possono restare uguali."""
    sys.path[:0] = [str(BASE / "portale"), str(BASE / "gaming-center")]
    import lingua

    chieste, dove = {}, ["catalogo"]

    def registra(frase, *_pezzi):
        if frase:
            chieste.setdefault(frase, dove[0])
        return frase

    lingua.dico = registra
    lingua.ITALIANO = False
    import catalogo

    dove[0] = "voci"
    import voci

    # Le frasi della guida arrivano con i suoi dati
    obbligate, libere = {}, {}
    for gruppi, chi in ((g for s in catalogo.SEZIONI for g in [s[4]]), "catalogo"), ((*(s[4] for s in voci.SEZIONI), voci.SVILUPPO), "voci"):
        for gruppo in (g for lista in gruppi for g in lista):
            obbligate |= {gruppo.titolo: chi, gruppo.testo: chi}
            for voce in gruppo.voci:
                obbligate |= dict.fromkeys((voce.testo, *(getattr(voce, "opzioni", None) or {}).values(), *(getattr(voce, "stati", None) or {}).values(), getattr(voce, "pulsante", ""), getattr(voce, "chiedi", "")), chi)
                libere |= {voce.nome: chi, voce.cerca: f"{chi}, parole da cercare"}
    bazaar = voci.BAZAAR
    obbligate |= dict.fromkeys((bazaar.testo, bazaar.pulsante, *(t for riga in voci.DA_WINDOWS for t in riga[:2]), *voci.SU_GNOME.values()), "voci")
    libere[bazaar.cerca] = "voci, parole da cercare"
    # Il finto dico() mette le parole da cercare due volte: qui servono com'erano
    libere = {frase: chi for frase, chi in libere.items() if frase in chieste}
    libere |= {frase: f"{chi}, parole da cercare" for frase, chi in chieste.items() if frase not in obbligate and frase not in libere and frase == frase.lower()}
    obbligate.pop("", None)
    libere.pop("", None)
    return obbligate, {f: c for f, c in libere.items() if f not in obbligate}


def della_guida():
    """Le frasi scritte nei dati della guida ai giochi: le note a mano, e le opzioni di avvio che può consigliare."""
    qui = Path(__file__).resolve().parent
    dove = next(d for d in (qui / "guida", qui.parent / "guida") if d.exists())  # nella costruzione dell'immagine, e nel progetto
    a_mano = json.loads((dove / "a-mano.json").read_text(encoding="utf-8"))
    trovate = [titolo for titolo, _chiavi in a_mano["evidenza"]]
    for voce in (*a_mano["steam"].values(), *a_mano["altri"]):
        trovate += [voce["nota"]] if "nota" in voce else []
        trovate += [t for opzione in voce.get("mie", ()) for t in opzione[2:]]
    for nodo in ast.parse((dove / "costruisci.py").read_text(encoding="utf-8")).body:
        if isinstance(nodo, ast.Assign) and getattr(nodo.targets[0], "id", "") == "OPZIONI" and isinstance(nodo.value, ast.Tuple):
            trovate += [testo.value for opzione in nodo.value.elts for testo in opzione.elts[4:]]
    return dict.fromkeys(trovate, "guida ai giochi, dati")


def nei_comandi():
    """Nei comandi le due lingue stanno una accanto all'altra, dico "italiano" "english": qui si cercano le frasi scritte senza."""
    radice, dimenticate = BASE.parents[2], []
    for file in sorted((*radice.glob("usr/libexec/neferos-*"), *radice.glob("usr/bin/neferos-*"), *radice.glob("usr/share/ublue-os/just/*neferos*"))):
        testo = file.read_text(encoding="utf-8").replace("\\\n", " ")  # una riga che continua sotto è una riga sola
        for riga in testo.splitlines():
            if re.search(r"^[^#]*(?:\becho\b|\bprintf\b|\bread\b|--(?:text|title|sorry|yesno)\b)", riga) and "dico" not in riga and SPIE.search(riga):
                dimenticate.append(f"{file.name}: manca l'inglese in «{riga.strip()[:120]}»")
    return dimenticate


def dizionario():
    parole, problemi = {}, []
    for file in sorted(BASE.glob("*/inglese.json")):
        def senza_doppioni(coppie):
            doppie = [k for k, _v in coppie if [c for c, _ in coppie].count(k) > 1]
            problemi.extend(f"{file.parent.name}/inglese.json: due volte «{d}»" for d in dict.fromkeys(doppie))
            return dict(coppie)

        for gruppo in json.loads(file.read_text(encoding="utf-8"), object_pairs_hook=senza_doppioni).values():
            problemi += [f"{file.parent.name}/inglese.json: «{k}» c'è già in un altro gruppo o file" for k in gruppo if k in parole]
            parole |= gruppo
    return parole, problemi


def controlla_parole(elenca=False):
    codice, problemi = nel_codice()
    cataloghi, libere = nei_cataloghi()
    servono = della_guida() | cataloghi | codice
    parole, altri = dizionario()
    problemi += altri + nei_comandi()
    mancano = {f: c for f, c in servono.items() if f not in parole and not uguale(f)}
    if elenca:
        gruppi = {}
        for frase, chi in {**mancano, **{f: c for f, c in libere.items() if f not in parole}}.items():
            gruppi.setdefault(chi, {})[frase] = ""
        print(json.dumps(gruppi, ensure_ascii=False, indent=1))
        return []
    problemi += [f"manca l'inglese di «{f}» ({c})" for f, c in mancano.items()]
    problemi += [f"sembra italiano: il nome «{f}» ({c})" for f, c in libere.items() if f not in parole and "parole da cercare" not in c and SPIE.search(f)]
    problemi += [f"non serve più: «{f}»" for f in parole if f not in servono and f not in libere]
    for italiano, inglese in parole.items():
        if sorted(re.findall(r"\{\d\}", italiano)) != sorted(set(re.findall(r"\{\d\}", inglese))) and set(re.findall(r"\{\d\}", italiano)) != set(re.findall(r"\{\d\}", inglese)):
            problemi.append(f"i pezzi non tornano: «{italiano}» e «{inglese}»")
        if not inglese.strip():
            problemi.append(f"vuota: «{italiano}»")
    print(f"{len(parole)} frasi in inglese")
    return problemi


def uguale(frase):
    """Nomi e sigle che si dicono allo stesso modo: DLSS, Bluetooth, 1 GB."""
    return frase in UGUALI


UGUALI = {"MMO", "Online", "Vulkan", "DirectX 11", "Ray tracing", "World of Warcraft", "Final Fantasy XIV", "AION 2", "VPN", "Internet", "Steam", "Controller", "Audio", "Desktop",
          "Microsoft Store", "Microsoft Office", "PlayStation.", "PlayStation 2.", "PlayStation 3.", "PSP.", "Wii U."}


def rimasto_in_italiano(radice):
    """Le scritte di una finestra, menu compresi, che in inglese sembrano ancora italiane."""
    from gi.repository import Gtk

    trovate, da_guardare = set(), [radice]
    while da_guardare:
        pezzo = da_guardare.pop()
        scritte = [pezzo.get_tooltip_text()]
        for nome in ("label", "title", "subtitle", "description", "placeholder-text", "heading", "body"):
            if pezzo.find_property(nome) and isinstance(valore := pezzo.get_property(nome), str):
                scritte.append(valore)
        trovate |= {s for s in scritte if s and SPIE.search(re.sub(r"[«»]", "", s))}
        if isinstance(pezzo, Gtk.MenuButton) and (menu := pezzo.get_menu_model()):
            for i in range(menu.get_n_items()):
                voce = menu.get_item_attribute_value(i, "label", None)
                if voce and SPIE.search(voce.get_string()):
                    trovate.add(voce.get_string())
        figlio = pezzo.get_first_child()
        while figlio:
            da_guardare.append(figlio)
            figlio = figlio.get_next_sibling()
    return trovate


if __name__ == "__main__":
    os.environ.setdefault("LANGUAGE", "en")
    problemi = controlla_parole(sys.argv[1:2] == ["elenco"])
    print("\n".join(problemi))
    sys.exit(bool(problemi))
