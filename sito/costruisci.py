#!/usr/bin/env python3
"""Costruisce il sito di NeferOS: due pagine, italiana e inglese, dallo stesso modello.

    python3 sito/costruisci.py USCITA [--guida guida.json.gz] [--anteprima]

Nel modello (pagina.html) ogni frase è scritta nelle due lingue, una accanto all'altra: [[Scarica||Download]]. Le foto sono quelle della guida,
in docs/ e docs/en/. I giochi arrivano dalla guida ai giochi, quella che scaricano anche i PC: senza --guida la prende dal ramo «guida».
Servono pillow e i caratteri, che npm mette in sito/node_modules (vedi package.json).
"""
import argparse
import gzip
import json
import os
import re
import shutil
import unicodedata
import urllib.request
from collections import Counter
from pathlib import Path

from PIL import Image

QUI = Path(__file__).resolve().parent
PROGETTO = QUI.parent
GUIDA = "https://raw.githubusercontent.com/Neferion/neferos/guida/guida.json.gz"
CASA_ISO = os.environ.get("ISO_CASA", "https://iso.neferos.org")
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
leggi.add_argument("--anteprima", action="store_true", help="per farla vedere prima di pubblicarla")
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


def data_scritta(data, lingua):
    anno, mese, giorno = data.split("-")
    nome_mese = MESI[lingua][int(mese) - 1]
    return f"{int(giorno)} {nome_mese} {anno}" if lingua == "it" else f"{nome_mese} {int(giorno)}, {anno}"


def iso():
    """Le ISO da scaricare: dal loro posto fisso, dove iso/online.sh lascia una scheda per ognuna, o dalla pagina di GitHub se lì non ci sono ancora."""
    tutte = {}
    for nome, (giga, esecuzione) in json.loads((QUI / "iso.json").read_text()).items():
        try:
            chiedi = urllib.request.Request(f"{CASA_ISO}/{nome}.json", headers={"User-Agent": "Mozilla/5.0 (il sito di NeferOS)"})
            scheda = json.loads(urllib.request.urlopen(chiedi, timeout=20).read())
            tutte[nome] = {"giga": round(scheda["byte"] / 1e9, 1), "da": f"{CASA_ISO}/{scheda['file']}", "giorno": scheda["giorno"], "sha256": scheda["sha256"]}
        except (OSError, ValueError, KeyError) as errore:
            print(f"{nome}: per ora da GitHub ({errore})")
            tutte[nome] = {"giga": giga, "da": f"https://github.com/Neferion/neferos/actions/runs/{esecuzione}"}
    return tutte


def pagina(lingua, valori):
    testo = (QUI / "pagina.html").read_text()
    testo = re.sub(r"\[\[(.*?)\|\|(.*?)\]\]", lambda p: p[1 if lingua == "it" else 2], testo, flags=re.S)
    # Quello che serve soltanto a farla vedere in privato, o soltanto quando è in rete
    testo = re.sub(r"<!--{0}-->.*?<!--/{0}-->\n?".format("pubblico" if scelte.anteprima else "anteprima"), "", testo, flags=re.S)
    testo = re.sub(r"<!--/?(pubblico|anteprima)-->\n", "", testo)
    tutte = {nome: voce | ({"giorno": data_scritta(voce["giorno"], lingua)} if "giorno" in voce else {}) for nome, voce in valori["iso"].items()}
    migliaia = f"{valori['quanti'] // 1000 * 1000:,}"
    valori = valori | {"indice": "index.html" if scelte.anteprima else "", "lingua": lingua, "su": "" if lingua == "it" else "../", "guida": "docs" if lingua == "it" else "docs/en",
                       "giorno": data_scritta(valori["data"], lingua), "iso": json.dumps(tutte, separators=(",", ":")), "prima-iso": tutte["neferos-nvidia"]["da"],
                       "prima-giga": str(tutte["neferos-nvidia"]["giga"]).replace(".", "," if lingua == "it" else "."),
                       "migliaia": migliaia.replace(",", ".") if lingua == "it" else migliaia,
                       "versione": (PROGETTO / "system_files/usr/share/neferos/versione").read_text().strip()}
    testo = re.sub(r"\{\{([\w-]+)\}\}", lambda p: str(valori[p[1]]), testo)
    dove = USCITA / ("index.html" if lingua == "it" else "en/index.html")
    dove.parent.mkdir(parents=True, exist_ok=True)
    dove.write_text(testo)


shutil.rmtree(USCITA, ignore_errors=True)
USCITA.mkdir(parents=True)
valori = giochi() | {"iso": iso()}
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
for nome in ("stile.css", "sito.js"):
    shutil.copy(QUI / nome, USCITA)
shutil.copy(PROGETTO / "system_files/usr/share/pixmaps/neferos-logo.svg", USCITA / "logo.svg")
for lingua in ("it", "en"):
    pagina(lingua, valori)
if not scelte.anteprima:
    for lingua in ("it", "en"):
        shutil.copy(sfondi / f"anteprima-{lingua}.jpg", USCITA / "img" / lingua / "anteprima.jpg")
    shutil.copy(QUI / "404.html", USCITA)
    (USCITA / "CNAME").write_text("neferos.org\n")
    (USCITA / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://neferos.org/sitemap.xml\n")
    (USCITA / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                        "  <url><loc>https://neferos.org/</loc></url>\n  <url><loc>https://neferos.org/en/</loc></url>\n</urlset>\n")
print({k: v for k, v in valori.items() if k not in ("alias", "esempi", "iso")})
