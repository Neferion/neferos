#!/usr/bin/env python3
"""Costruisce il sito di NeferOS, https://neferos.org, in italiano e in inglese.

    python3 sito/costruisci.py USCITA [--guida guida.json.gz]

Nei modelli ogni frase è scritta nelle due lingue, una accanto all'altra: [[Scarica||Download]]. cornice.html è quello che le pagine hanno in comune,
casa.html la prima pagina, guida.html la guida: il suo testo sta in docs/, lo stesso che si legge su GitHub (vedi guida.py), e anche le foto.
I giochi arrivano dalla guida ai giochi, quella che scaricano anche i PC: senza --guida la prende dal ramo «guida».
Servono pillow, markdown-it-py e i caratteri, che npm mette in sito/node_modules (vedi package.json).
"""
import argparse
import gzip
import hashlib
import html
import json
import os
import re
import shutil
import time
import unicodedata
import urllib.request
from collections import Counter
from pathlib import Path

from PIL import Image

import guida as pagine_guida

QUI = Path(__file__).resolve().parent
PROGETTO = QUI.parent
GUIDA = "https://raw.githubusercontent.com/Neferion/neferos/guida/guida.json.gz"
CASA_ISO = os.environ.get("ISO_CASA", "https://iso.neferos.org")
ISO = [f"neferos{desktop}{scheda}" for desktop in ("", "-gnome") for scheda in ("-nvidia", "-nvidia-legacy", "")]
STATI = ("bene", "mano", "capricci", "no", "blocco", "solo", "online", "nuovo", "poche")
COME = {"ge": 1, "exp": 2, "dw": 3, "vecchio": 4, "linux": 5}
# Gli stessi che non saltano fuori nemmeno nel Gaming Center
PER_ADULTI = re.compile(r"\b(sex\w*|hentai|porn\w*|nsfw|milfs?|futa\w*|nude|boobs?|erotic\w*)\b")
ESEMPI = ("1091500", "306130", "1172470")
MESI = {"it": "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split(),
        "en": "January February March April May June July August September October November December".split()}

leggi = argparse.ArgumentParser()
leggi.add_argument("uscita", type=Path)
leggi.add_argument("--guida", type=Path)
scelte = leggi.parse_args()
USCITA = scelte.uscita


def semplice(testo):
    testo = unicodedata.normalize("NFKD", testo).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", testo.replace("'", "")).split())


def foto(da, a, largo=None, riquadro=None, qualita=82):
    """Una foto in webp, larga al massimo quanto serve. Restituisce le misure, che nella pagina evitano i salti."""
    im = Image.open(da).convert("RGB")
    im = im.crop(riquadro) if riquadro else im
    if largo and im.width > largo:
        im = im.resize((largo, round(im.height * largo / im.width)), Image.LANCZOS)
    a = USCITA / "img" / f"{a}.webp"
    a.parent.mkdir(parents=True, exist_ok=True)
    im.save(a, quality=qualita, method=6)
    return im.size


def riga(voce):
    """Un gioco in poche cifre: nome, com'è, a quanti funziona, quanti l'hanno provato, che cosa gli serve."""
    stato, numeri, quale = voce["e"], voce.get("g") or [0, 0], voce.get("p", "")
    come = COME.get(quale, 0)
    if not come and stato == "mano" and (voce.get("k") or "nota" in voce or not numeri[1] or any(p >= 50 for _n, _s, p in voce.get("o", ()))):
        come = 6
    return [voce["t"], STATI.index(stato), *numeri, come]


def giochi():
    dati = scelte.guida.read_bytes() if scelte.guida else urllib.request.urlopen(GUIDA, timeout=60).read()
    guida = json.loads(gzip.decompress(dati))
    per_nome = {}
    for voce, quante in [(v, 30) for v in guida["altri"].values()] + [(v, v.get("u", 0)) for v in guida["steam"].values()]:
        nome = semplice(voce["t"])
        if nome and not PER_ADULTI.search(nome) and quante > per_nome.get(nome, (None, -1))[1]:
            per_nome[nome] = voce, quante
    tutti = [riga(voce) + [quante] for voce, quante in sorted(per_nome.values(), key=lambda c: -c[1])]
    (USCITA / "giochi.json").write_text("[\n" + ",\n".join(json.dumps(g, ensure_ascii=False, separators=(",", ":")) for g in tutti) + "\n]\n")
    mille = sorted(guida["steam"].values(), key=lambda v: -v.get("u", 0))[:1000]
    conti = Counter(v["e"] for v in mille)
    # Prima quelli che partono, poi quelli da sistemare, poi gli altri: a colpo d'occhio si vede la proporzione
    ordine = {"bene": 0, "mano": 1, "nuovo": 1}
    mille.sort(key=lambda v: ordine.get(v["e"], 2))
    (USCITA / "mille.json").write_text("[\n" + ",\n".join(json.dumps(riga(v)[:2], ensure_ascii=False, separators=(",", ":")) for v in mille) + "\n]\n")
    bene, mano, fermi = conti["bene"], conti["mano"] + conti["nuovo"], conti["blocco"] + conti["solo"] + conti["online"]
    return {"bene": bene, "mano": mano, "girano": bene + mano, "resto": 1000 - bene - mano, "fermi": fermi, "capricci": 1000 - bene - mano - fermi, "quanti": len(tutti),
            "data": guida["fatta"], "alias": json.dumps(guida["alias"], separators=(",", ":")), "esempi": json.dumps([riga(guida["steam"][n]) for n in ESEMPI], ensure_ascii=False)}


PER_CHI = {f"neferos{d}{s}": f"{nome}, {scheda}" for d, nome in (("", "KDE"), ("-gnome", "GNOME")) for s, scheda in (
    ("-nvidia", "[[per Nvidia RTX e GTX 16xx||for Nvidia RTX and GTX 16xx]]"), ("-nvidia-legacy", "[[per Nvidia GTX 900 e GTX 10xx||for Nvidia GTX 900 and GTX 10xx]]"),
    ("", "[[per AMD, Intel e macchine virtuali||for AMD, Intel and virtual machines]]"))}


def data_scritta(data, lingua):
    anno, mese, giorno = data.split("-")
    nome_mese = MESI[lingua][int(mese) - 1]
    return f"{'1°' if int(giorno) == 1 else int(giorno)} {nome_mese} {anno}" if lingua == "it" else f"{nome_mese} {int(giorno)}, {anno}"


def scheda_iso(nome):
    """La scheda che iso/online.sh lascia accanto a ogni ISO. Se non risponde si riprova, poi ci si ferma: resta online il sito di prima."""
    chiedi = urllib.request.Request(f"{CASA_ISO}/{nome}.json", headers={"User-Agent": "Mozilla/5.0 (il sito di NeferOS)"})
    for prova in range(5):
        try:
            scheda = json.loads(urllib.request.urlopen(chiedi, timeout=20).read())
            return {"giga": round(scheda["byte"] / 1e9, 1), "da": f"{CASA_ISO}/{scheda['file']}", "giorno": scheda["giorno"], "sha256": scheda["sha256"], "versione": scheda["versione"]}
        except (OSError, ValueError) as errore:
            print(f"{nome}: {errore}")
            time.sleep(5 * (prova + 1))
    raise SystemExit(f"{nome}: la sua scheda non si legge")


def firmati(testo):
    """Accanto ai nostri file di stile e di programma mette la loro impronta: chi ha in memoria quelli di prima non li mescola con la pagina nuova."""
    return re.sub(r'"/([\w-]+\.(?:css|js))"', lambda p: f'"/{p[1]}?{hashlib.sha256((QUI / p[1]).read_bytes()).hexdigest()[:8]}"', testo)


def in_lingua(testo, lingua):
    return re.sub(r"\[\[(.*?)\|\|(.*?)\]\]", lambda p: p[1 if lingua == "it" else 2], testo, flags=re.S)


def pagina(lingua, via, altra, dentro, valori, stile="", programmi=("sito.js",), dati=(), salta=""):
    """Una pagina intera: «dentro» nella cornice, con le frasi della sua lingua e i valori al loro posto."""
    casa = "" if lingua == "it" else "en/"
    tutte = {nome: voce | {"giorno": data_scritta(voce["giorno"], lingua)} for nome, voce in valori["iso"].items()}
    giga = lambda voce: str(voce["giga"]).replace(".", "," if lingua == "it" else ".") + " GB"
    migliaia = f"{valori['quanti'] // 1000 * 1000:,}"
    valori = valori | {
        "lingua": lingua, "qui": via, "altra": altra, "it": via if lingua == "it" else altra, "en": altra if lingua == "it" else via,
        "casa": "" if via == casa else f"/{casa}", "guida": f"/{next(iter(pagine_guida.PAGINE[lingua].values()))}",
        "giorno": data_scritta(valori["data"], lingua), "migliaia": migliaia.replace(",", ".") if lingua == "it" else migliaia,
        "iso": json.dumps(tutte, separators=(",", ":")), "prima-iso": tutte[ISO[0]]["da"], "prima-giga": giga(tutte[ISO[0]]),
        "elenco-iso": "".join(f'<li><a href="{voce["da"]}">{nome}</a>, {giga(voce)}</li>' for nome, voce in tutte.items()), "giorno-iso": tutte[ISO[0]]["giorno"],
        "righe-iso": "".join(f'    <li><p><a href="{voce["da"]}">{voce["da"].rsplit("/", 1)[1]}</a><span>{PER_CHI[nome]}</span></p><code>{voce["sha256"].upper()}</code><b>{giga(voce)}</b></li>\n'
                             for nome, voce in tutte.items()),
        "versione": tutte[ISO[0]]["versione"], "scarica": f"/{pagine_guida.NOVITA[lingua][1]}", "piani": f"/{pagine_guida.PIANI[lingua][1]}",
        "stile": "".join(f'<link rel="stylesheet" href="/{s}">\n' for s in ([stile] if stile else [])), "salta": salta,
        "programmi": "".join(f'<script type="application/json" id="{d}">{{{{{d}}}}}</script>\n' for d in dati) + "".join(f'<script src="/{p}"></script>\n' for p in programmi)}
    testo = (QUI / "cornice.html").read_text().replace("{{dentro}}", dentro).replace("{{programmi}}", valori.pop("programmi"))
    testo = testo.replace("{{impronta}}", (QUI / "pezzi/impronta.html").read_text())
    testo = re.sub(r"\{\{([\w-]+)\}\}", lambda p: in_lingua(str(valori[p[1]]), lingua), in_lingua(testo, lingua))
    dove = USCITA / via / "index.html"
    dove.parent.mkdir(parents=True, exist_ok=True)
    dove.write_text(firmati(testo))


def guida_intera(valori):
    """La guida, la pagina per scaricare e quella dei piani, dai file di docs/. Se un collegamento porta a un punto che non c'è, ci si ferma.
    Restituisce i piani in breve, per la prima pagina."""
    fatte, punti, novita, piani, in_breve = {}, {}, {}, {}, {}
    for lingua, elenco in pagine_guida.PAGINE.items():
        def foto_guida(da, lingua=lingua):
            nome = f"{lingua}/guida/{da.stem}"
            return (f"img/{nome}.webp", *foto(da, nome, 1520, qualita=84))
        for file, via in elenco.items():
            fatte[lingua, file] = p = pagine_guida.Pagina(lingua, file, foto_guida).costruisci()
            punti[via] = p.punti
        file, via = pagine_guida.NOVITA[lingua]
        novita[lingua] = p = pagine_guida.Pagina(lingua, file, foto_guida, scala=1).costruisci()
        punti[via] = p.punti
        file, via = pagine_guida.PIANI[lingua]
        piani[lingua] = p = pagine_guida.Pagina(lingua, file, foto_guida).costruisci()
        punti[via] = p.punti
    for p in [*fatte.values(), *novita.values(), *piani.values()]:
        rotti = [f"{via}#{punto}" for via, punto in p.collegamenti if punto and punto not in punti[via]]
        assert not rotti, f"{p.file}: collegamenti che non portano da nessuna parte: {rotti}"
    for via, punto in pagine_guida.DALLE_ISO:
        assert punto in punti[via], f"{via}#{punto} non c'è: lo apre il codice QR delle ISO già scaricate"
    for (lingua, file), p in fatte.items():
        altra = "en" if lingua == "it" else "it"
        via, gemella = pagine_guida.PAGINE[lingua][file], list(pagine_guida.PAGINE[altra].values())[list(pagine_guida.PAGINE[lingua]).index(file)]
        descrizione = html.escape(p.descrizione[:200].rsplit(". ", 1)[0].rstrip(".") + "." if len(p.descrizione) > 160 else p.descrizione)
        nome = p.titolo + ("[[, passo per passo||, step by step]]" if p.passi else "" if "NeferOS" in p.titolo else ", NeferOS")
        pagina(lingua, via, gemella, pagine_guida.corpo(p), valori | {"titolo": nome, "descrizione": descrizione, "in-breve": descrizione}, stile="guida.css",
               programmi=("iso.js", "guida.js") if p.passi else ("guida.js",), dati=("iso",) if p.passi else (),
               salta='<a class="salta" href="#contenuto">[[Vai al testo||Skip to the text]]</a>')
    versione = valori["iso"][ISO[0]]["versione"]
    for lingua, p in piani.items():
        # Già uscita vuol dire che si scarica: lo dicono le schede delle ISO, non chi scrive i piani
        versioni = [parte["titolo"] for parte in novita[lingua].parti[1:]]
        tappe = pagine_guida.tappe(p, versioni[versioni.index(versione):])
        in_breve[lingua] = pagine_guida.piani_in_breve(tappe)
        pagina(lingua, pagine_guida.PIANI[lingua][1], pagine_guida.PIANI["en" if lingua == "it" else "it"][1], pagine_guida.piani_interi(p, tappe), valori | {
            "titolo": "[[Piani futuri di NeferOS||NeferOS future plans]]",
            "descrizione": "[[Le date delle prossime versioni di NeferOS fino alla 1.0, e le due edizioni nuove: una per lavorare e programmare, una leggera con XFCE.||The dates of the next NeferOS versions up to 1.0, and the two new editions: one for work and coding, and a light one with XFCE.]]",
            "in-breve": "[[Che cosa arriva da qui alla 1.0, e subito dopo.||What comes between now and 1.0, and right after it.]]"}, stile="piani.css", programmi=(),
            salta='<a class="salta" href="#contenuto">[[Vai al testo||Skip to the text]]</a>')
    for lingua, p in novita.items():
        pagina(lingua, pagine_guida.NOVITA[lingua][1], pagine_guida.NOVITA["en" if lingua == "it" else "it"][1], (QUI / "scarica.html").read_text(), valori | {
            "titolo": f"[[Scarica NeferOS {versione}||Download NeferOS {versione}]]", "stato": "mezzo" if "RC" in versione else "pieno",
            "descrizione": f"[[NeferOS {versione} per KDE e GNOME, gratis e senza account: la ISO giusta per la tua scheda video, che cosa serve e che cosa c'è di nuovo.||NeferOS {versione} for KDE and GNOME, free and without an account: the right ISO for your graphics card, what you need and what's new.]]",
            "in-breve": f"[[NeferOS {versione}: scegli desktop e scheda video, e scaricala.||NeferOS {versione}: choose your desktop and graphics card, and download it.]]",
            "versioni": pagine_guida.uscite(p, versione), "novita-github": pagine_guida.GITHUB + p.file}, stile="scarica.css", programmi=("iso.js",), dati=("iso",),
            salta='<a class="salta" href="#contenuto">[[Vai al testo||Skip to the text]]</a>')
    return in_breve


shutil.rmtree(USCITA, ignore_errors=True)
USCITA.mkdir(parents=True)
valori = giochi() | {"iso": {nome: scheda_iso(nome) for nome in ISO}}
sfondi = QUI / "originali"
foto(sfondi / "eclisse.jpg", "eclisse", 1800, qualita=80)
for nome in ("notte", "giorno", "tramonto"):
    foto(sfondi / f"dune-{nome}.jpg", f"dune-{nome}", 2400, qualita=78)
for lingua, cartella in (("it", PROGETTO / "docs"), ("en", PROGETTO / "docs/en")):
    for nome in ("desktop", "desktop-giorno", "gaming-center", "guida-scheda", "avvisi", "portale"):
        misure = foto(cartella / f"{nome}.jpg", f"{lingua}/{nome}", qualita=86)
        valori |= {f"{nome}-w": misure[0], f"{nome}-h": misure[1]}
    # Del menu all'accensione basta la parte con le voci: l'eclisse è già in cima alla pagina
    foto(cartella / "accensione.jpg", f"{lingua}/accensione", riquadro=(470, 180, 1150, 560), qualita=88)
caratteri = QUI / "node_modules/@fontsource-variable"
(USCITA / "caratteri").mkdir()
shutil.copy(caratteri / "geologica/files/geologica-latin-full-normal.woff2", USCITA / "caratteri/geologica.woff2")
shutil.copy(caratteri / "inter/files/inter-latin-wght-normal.woff2", USCITA / "caratteri/inter.woff2")
for nome in ("geologica", "inter"):  # la loro licenza, la OFL, chiede di viaggiare insieme ai caratteri
    shutil.copy(caratteri / nome / "LICENSE", USCITA / f"caratteri/{nome}-LICENSE.txt")
for nome in ("stile.css", "guida.css", "scarica.css", "piani.css", "sito.js", "iso.js", "guida.js"):
    shutil.copy(QUI / nome, USCITA)
shutil.copy(PROGETTO / "system_files/usr/share/pixmaps/neferos-logo.svg", USCITA / "logo.svg")
CASA = {"titolo": "[[NeferOS, un Linux per giocare||NeferOS, a Linux for playing]]",
        "in-breve": "[[Siediti e gioca. Un sistema operativo gratuito per il PC, che ti dice prima se un gioco parte.||Sit down and play. A free operating system for your PC, which tells you beforehand whether a game runs.]]",
        "descrizione": "[[Un sistema operativo gratuito per il PC, basato su Linux. Driver e Steam ci sono già, e prima ancora di scaricare un gioco sai se parte.||A free operating system for your PC, based on Linux. Drivers and Steam are already there, and you know whether a game runs before you even download it.]]"}
piani = guida_intera(valori)
for lingua, via, altra in (("it", "", "en/"), ("en", "en/", "")):
    pagina(lingua, via, altra, (QUI / "casa.html").read_text(), valori | CASA | {"tappe": piani[lingua]}, programmi=("sito.js",), dati=("alias", "esempi"),
           salta='<a class="salta" href="#gioco">[[Vai alla ricerca dei giochi||Skip to the game search]]</a>')
for lingua in ("it", "en"):
    shutil.copy(sfondi / f"anteprima-{lingua}.jpg", USCITA / "img" / lingua / "anteprima.jpg")
    shutil.copy(sfondi / f"telefono-{lingua}.svg", USCITA / "img")
foto(sfondi / "eclisse.jpg", "eclisse-piccola", 560, riquadro=(330, 330, 1830, 1830))
shutil.copy(QUI / "404.html", USCITA)
(USCITA / "CNAME").write_text("neferos.org\n")
(USCITA / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://neferos.org/sitemap.xml\n")
vie = ["", "en/", *(via for _, via in pagine_guida.NOVITA.values()), *(via for _, via in pagine_guida.PIANI.values()), *(via for elenco in pagine_guida.PAGINE.values() for via in elenco.values())]
(USCITA / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                    + "".join(f"  <url><loc>https://neferos.org/{via}</loc></url>\n" for via in vie) + "</urlset>\n")
print({k: v for k, v in valori.items() if k in ("bene", "mano", "resto", "fermi", "quanti", "data")}, len(vie), "pagine")
