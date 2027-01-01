"""Le pagine della guida, fatte con gli stessi file di docs/ che si leggono su GitHub: il testo è uno solo.

Nei file ci sono istruzioni per il sito, scritte come commenti, che su GitHub non si vedono:

    <!-- passo -->              il titolo che segue è un passo dell'installazione
    <!-- passo: FILE#punto -->  qui il passo è una parte di un altro file
    <!-- se: github -->         quello che segue si legge solo su GitHub. Prima di un titolo vale per tutta la sua parte
    <!-- se: windows -->        quello che segue riguarda solo chi tiene Windows. C'è anche: due dischi, un disco, senza windows
    <!-- qui: scelta -->        qui va un pezzo che esiste solo sul sito: pezzi/scelta.html

Un commento che comincia la riga la nasconde tutta a GitHub: dentro una voce di elenco va dopo le prime parole.
"""
import html
import re
from pathlib import Path

from markdown_it import MarkdownIt

QUI = Path(__file__).resolve().parent
PROGETTO = QUI.parent
GITHUB = "https://github.com/Neferion/neferos/blob/main/"
# Il file di docs/, e dove si trova sul sito
PAGINE = {"it": {"docs/iso.md": "guida/", "docs/README.md": "guida/ogni-giorno/", "docs/gnome.md": "guida/gnome/", "docs/macchina-virtuale.md": "guida/macchina-virtuale/"},
          "en": {"docs/en/install.md": "en/guide/", "docs/en/README.md": "en/guide/every-day/", "docs/en/gnome.md": "en/guide/gnome/", "docs/en/virtual-machine.md": "en/guide/virtual-machine/"}}
# Le novità non sono un capitolo della guida: stanno nella pagina per scaricare NeferOS
NOVITA = {"it": ("docs/novita.md", "scarica/"), "en": ("docs/en/changelog.md", "en/download/")}
# I piani hanno la loro pagina, e in breve stanno anche nella prima
PIANI = {"it": ("docs/piani.md", "piani/"), "en": ("docs/en/plans.md", "en/plans/")}
# Dove portano i codici QR che l'installatore mostra alla fine: strumenti/codici-guida.py
DALLE_ISO = (("guida/", "la-schermata-blu"), ("en/guide/", "the-blue-screen"))
DATATA = re.compile(r"<p><em>(.+?)</em></p>\n(.*)", re.S)   # una parte che comincia con una data in corsivo: una versione, o una tappa dei piani
ISTRUZIONE = re.compile(r"<!-- *(passo|se|qui)(?:: *(.+?))? *-->")


def ancora(titolo):
    """Il nome che GitHub dà a un titolo: è lo stesso in strumenti/documenti.py."""
    return re.sub(r"[^\w\- ]", "", titolo.strip().lower()).replace(" ", "-")


def blocchi(pezzi):
    """I pezzi di primo livello: un titolo, un paragrafo, un elenco intero."""
    inizio = livello = 0
    for n, pezzo in enumerate(pezzi):
        livello += pezzo.nesting
        if not livello:
            yield pezzi[inizio:n + 1]
            inizio = n + 1


class Pagina:
    def __init__(self, lingua, file, foto, scala=0):
        self.lingua, self.file, self.foto, self.scala = lingua, file, foto, scala   # scala: di quanti livelli scendono i titoli
        self.md = MarkdownIt("commonmark", {"html": True}).enable("table")
        self.punti, self.parti, self.collegamenti, self.passi, self.titolo, self.descrizione = set(), [], [], 0, "", ""
        for nome in ("heading_open", "heading_close", "image", "fence", "code_inline", "table_open", "table_close", "html_block", "html_inline", "link_open"):
            self.md.add_render_rule(nome, self._regola(nome))

    # --- Come si scrive ogni pezzo
    def _regola(self, nome):
        mia = getattr(self, "_" + nome)
        return lambda _renderer, pezzi, n, opzioni, ambiente: mia(pezzi, n, opzioni, ambiente)

    def _heading_open(self, pezzi, n, *_):
        testo = "".join(p.content for p in pezzi[n + 1].children if p.type in ("text", "code_inline"))
        return f'<h{int(pezzi[n].tag[1]) + self.scala} id="{self._punto(ancora(testo))}">'

    def _heading_close(self, pezzi, n, *_):
        return f"</h{int(pezzi[n].tag[1]) + self.scala}>\n"

    def _punto(self, nome):
        # Se un titolo torna, GitHub ci aggiunge un numero: «corretto», «corretto-1»
        numero = next(n for n in range(99) if (nome if not n else f"{nome}-{n}") not in self.punti)
        self.punti.add(nome if not numero else f"{nome}-{numero}")
        return nome if not numero else f"{nome}-{numero}"

    def _image(self, pezzi, n, *_):
        da = (PROGETTO / self.dove).parent / pezzi[n].attrs["src"]
        strada, largo, alto = self.foto(da)
        return f'<img loading="lazy" src="/{strada}" width="{largo}" height="{alto}" alt="{html.escape(pezzi[n].content)}">'

    def _fence(self, pezzi, n, *_):
        return f'<div class="comando"><pre><code>{html.escape(pezzi[n].content)}</code></pre></div>\n'

    def _code_inline(self, pezzi, n, *_):
        # I tasti e i nomi brevi non si spezzano a fine riga: «Ctrl + Maiusc + Esc» si legge tutto insieme
        breve = ' class="breve"' if len(pezzi[n].content) <= 24 else ""
        return f"<code{breve}>{html.escape(pezzi[n].content)}</code>"

    def _table_open(self, *_):
        return '<div class="tavola"><table>\n'

    def _table_close(self, *_):
        return "</table></div>\n"

    def _html_block(self, pezzi, n, *_):
        return ISTRUZIONE.sub("", pezzi[n].content)

    _html_inline = _html_block

    def _link_open(self, pezzi, n, *_):
        return f'<a href="{html.escape(self._indirizzo(pezzi[n].attrs["href"]))}">'

    def _indirizzo(self, dove):
        """Un file di docs/ diventa la sua pagina sul sito. Quelli che sul sito non ci sono si aprono su GitHub."""
        if re.match(r"https?:", dove):
            return dove
        file, _, punto = dove.partition("#")
        meta = ((PROGETTO / self.dove).parent / file).resolve().relative_to(PROGETTO).as_posix() if file else self.dove
        via = (PAGINE[self.lingua] | dict([NOVITA[self.lingua], PIANI[self.lingua]])).get(meta)
        if via is None:
            return GITHUB + dove if not file else GITHUB + meta + (f"#{punto}" if punto else "")
        self.collegamenti.append((via, punto))
        return ("" if meta == self.file and punto else f"/{via}") + (f"#{punto}" if punto else "")

    # --- La pagina
    def scrivi(self, pezzi):
        return self.md.renderer.render(pezzi, self.md.options, {})

    def leggi(self, file):
        """I pezzi di un file, ognuno con le istruzioni che lo precedono. Quello che è solo per GitHub qui si ferma."""
        self.dove = file
        testo = (PROGETTO / file).read_text()
        testo = re.sub(r"\A(# .+\n)\n.*(?:Italiano|English).*\n", r"\1", testo)   # la riga con le due lingue: sul sito sta nella barra
        ordini, salta = [], 0
        for blocco in blocchi(self.md.parse(testo)):
            primo = blocco[0]
            if primo.type == "html_block" and ISTRUZIONE.fullmatch(primo.content.strip()):
                ordini.append(ISTRUZIONE.fullmatch(primo.content.strip()).groups())
                if ordini[-1][0] != "qui" and not (ordini[-1][0] == "passo" and ordini[-1][1]):
                    continue
                ordini, soli = [], [ordini[-1]]
                if not salta:
                    yield soli, None
                continue
            miei, ordini = ordini, []
            if primo.type == "heading_open":
                livello = int(primo.tag[1])
                if salta and livello <= salta:
                    salta = 0
                if ("se", "github") in miei:
                    salta = livello
            if salta or ("se", "github") in miei:
                continue
            yield miei, blocco

    def _se(self, blocco, ordini):
        """Mette data-se sul pezzo, o sulla voce di elenco, che vale solo per alcuni."""
        for cosa, quando in ordini:
            if cosa == "se":
                blocco[0].attrSet("data-se", quando)
        voci = []
        for pezzo in blocco:
            if pezzo.type == "list_item_open":
                voci.append(pezzo)
            elif pezzo.type == "list_item_close":
                voci.pop()
            for figlio in pezzo.children or ():
                trovata = ISTRUZIONE.fullmatch(figlio.content) if figlio.type == "html_inline" else None
                if trovata:
                    voci[-1].attrSet("data-se", trovata[2])

    def _cose(self, blocco):
        """Le cose da fare in un passo, una per una: ognuna ha il suo rombo da riempire."""
        blocco[0].attrSet("class", "cose")
        for pezzo in blocco:
            if pezzo.type == "list_item_open" and pezzo.level == 1:
                pezzo.meta["cosa"] = True

    def costruisci(self):
        aperta, sospeso = None, None
        for ordini, blocco in self.leggi(self.file):
            if blocco is None:
                (cosa, quale), = ordini
                if cosa == "passo":
                    self._chiudi(aperta); aperta = None
                    self._altrove(*quale.split("#"))
                else:
                    aperta["testo"] += (QUI / f"pezzi/{quale}.html").read_text()
                continue
            aperta = self._metti(aperta, ordini, blocco)
        self._chiudi(aperta)
        return self

    def _altrove(self, file, punto):
        """Un passo che sta in un altro file: la sua parte, dal titolo fino al titolo dopo."""
        file, prima = ((PROGETTO / self.file).parent / file).resolve().relative_to(PROGETTO).as_posix(), self.dove
        aperta = None
        for ordini, blocco in Pagina.leggi(self, file):
            if blocco and blocco[0].type == "heading_open" and blocco[0].tag == "h2":
                if aperta:
                    break
                if ancora(blocco[1].content) == punto:
                    ordini = [*ordini, ("passo", None)]
                else:
                    continue
            elif not aperta:
                continue
            aperta = self._metti(aperta, ordini, blocco)
        assert aperta, f"{self.file}: in {file} non c'è #{punto}"
        self._chiudi(aperta)
        self.dove = prima

    def _metti(self, aperta, ordini, blocco):
        primo = blocco[0]
        self._se(blocco, ordini)
        if primo.type == "heading_open" and primo.tag == "h1":
            self.titolo = blocco[1].content
            return {"nome": None, "testo": "", "passo": 0}
        if primo.type == "heading_open" and primo.tag == "h2":
            self._chiudi(aperta)
            passo = ("passo", None) in ordini
            self.passi += passo
            titolo = html.escape(blocco[1].content, quote=False)
            return {"nome": self._punto(ancora(blocco[1].content)), "titolo": titolo, "testo": "", "passo": self.passi if passo else 0}
        if primo.type == "paragraph_open" and not self.descrizione:
            self.descrizione = "".join(p.content if p.type != "softbreak" else " " for p in blocco[1].children if p.type in ("text", "code_inline", "softbreak"))
        if primo.type == "ordered_list_open" and aperta["passo"]:
            self._cose(blocco)
        testo = self.scrivi(blocco)
        if primo.type == "ordered_list_open" and aperta["passo"]:
            testo = self._rombi(testo)
        aperta["testo"] += testo
        return aperta

    @staticmethod
    def _rombi(testo):
        """Dentro a ogni voce di primo livello mette il rombo da riempire, e raccoglie il resto accanto."""
        uscita, livello = [], 0
        for pezzo in re.split(r"(<[ou]l[^>]*>|</[ou]l>|<li[^>]*>|</li>)", testo):
            if re.match(r"<[ou]l", pezzo):
                livello += 1
            elif re.match(r"</[ou]l", pezzo):
                livello -= 1
            elif pezzo.startswith("<li") and livello == 1:
                pezzo += '<label class="tacca"><input type="checkbox"><span>[[Fatto||Done]]</span></label><div>'
            elif pezzo == "</li>" and livello == 1:
                pezzo = "</div></li>"
            uscita.append(pezzo)
        return "".join(uscita)

    def _chiudi(self, aperta):
        if aperta:
            self.parti.append(aperta)


# --- La pagina intera
def _voce(parte, passo=False):
    segno = '<i aria-hidden="true"></i>' if passo else ""
    return f'      <li><a href="#{parte["nome"]}">{segno}{parte["titolo"]}</a></li>\n'


def corpo(pagina):
    """Quello che sta fra la barra e il piede: capitoli, indice e testo."""
    pezzo = lambda nome: (QUI / f"pezzi/{nome}.html").read_text()
    qui = PAGINE[pagina.lingua][pagina.file]
    nomi = ("[[Installarla||Install it]]", "[[Usarla ogni giorno||Use it every day]]", "[[Con GNOME||With GNOME]]", "[[In una macchina virtuale||In a virtual machine]]")
    capitoli = "".join(f'<a href="/{via}"{" aria-current=page" if via == qui else ""}>{nome}</a>' for via, nome in zip(PAGINE[pagina.lingua].values(), nomi))
    apertura, parti = pagina.parti[0]["testo"], pagina.parti[1:]
    passi = [p for p in parti if p["passo"]]
    altre = [p for p in parti if not p["passo"]]
    indice = f'    <ol class="passi">\n{"".join(_voce(p, True) for p in passi)}    </ol>\n    <p>[[Se ti serve||If you need it]]</p>\n' if passi else ""
    indice += f'    <ul>\n{"".join(map(_voce, altre))}    </ul>\n'
    su_github = f'<p class="su-github"><a href="{GITHUB}{pagina.file}">[[Questa pagina su GitHub||This page on GitHub]]</a></p>\n'
    primo = apertura.index("</p>") + len("</p>\n")
    testo = ""
    for p in parti:
        if p["passo"]:
            ultimo = p is passi[-1]
            testo += (f'<section class="passo" data-passo="{p["passo"]}">\n<h2 id="{p["nome"]}"><span>{p["passo"]}</span>{p["titolo"]}</h2>\n{p["testo"]}'
                      f'<p><button class="avanti" type="button">{"[[Fatto||Done]]" if ultimo else "[[Fatto, avanti||Done, next]]"}</button></p>\n</section>\n')
            if ultimo:
                testo += pezzo("arrivo")
        else:
            testo += f'<section>\n<h2 id="{p["nome"]}">{p["titolo"]}</h2>\n{p["testo"]}</section>\n'
    return pezzo("../guida").replace("{{capitoli}}", capitoli).replace("{{luna}}", pezzo("luna") if passi else "").replace("{{indice}}", indice) \
        .replace("{{nome-pagina}}", pagina.titolo).replace("{{inizio}}", apertura[:primo] + su_github + apertura[primo:]).replace("{{parti}}", testo)


def uscite(pagina, adesso):
    """Le versioni, dalla più nuova: a sinistra il numero e il giorno, a destra che cosa cambia. Il rombo è a metà finché è una candidata, e vuoto finché
    non è uscita: «adesso» è quella che si scarica."""
    testo, uscita = "", False
    for parte in pagina.parti[1:]:
        giorno, resto = DATATA.fullmatch(parte["testo"]).groups()
        uscita |= parte["titolo"] == adesso
        stato = "" if not uscita else "mezzo" if "RC" in parte["titolo"] else "pieno" if re.match(r"\d", parte["titolo"]) else ""
        testo += f'  <article>\n<header><h3 id="{parte["nome"]}"><i class="{stato}" aria-hidden="true"></i>{parte["titolo"]}</h3><p>{giorno}</p></header>\n<div>\n{resto}</div>\n  </article>\n'
    return testo


def tappe(pagina, gia_uscite):
    """I piani, uno per uno, lungo un filo. Quello che è già uscito ha il rombo pieno, il prossimo ce l'ha vuoto e d'oro, gli altri sono ancora spenti."""
    elenco, prossima = [], False
    for parte in pagina.parti[1:]:
        if datata := DATATA.fullmatch(parte["testo"]):
            stato = "fatta" if parte["titolo"] in gia_uscite else "" if prossima else "prossima"
            prossima |= stato == "prossima"
            elenco.append(parte | {"giorno": datata[1], "testo": datata[2], "stato": stato})
    return elenco


def piani_in_breve(elenco):
    """Per la prima pagina: di ogni tappa che ha una data, la prima frase."""
    return "".join(f'    <li class="{t["stato"]}"><div><h3>{t["titolo"]}</h3><p class="quando">{t["giorno"]}</p></div>{t["testo"].partition("</p>")[0]}</p></li>\n'
                   for t in elenco if re.search(r"\d{4}", t["giorno"]))


def piani_interi(pagina, elenco):
    """La loro pagina: in cima di che si tratta, poi il filo, e in fondo le parti senza una data."""
    fili = "".join(f'<li class="{t["stato"]}"><div><h2 id="{t["nome"]}">{t["titolo"]}</h2><p class="quando">{t["giorno"]}</p></div>\n<div>\n{t["testo"]}</div></li>\n' for t in elenco)
    resto = "".join(f'<section>\n<h2 id="{p["nome"]}">{p["titolo"]}</h2>\n{p["testo"]}</section>\n' for p in pagina.parti[1:] if p["nome"] not in {t["nome"] for t in elenco})
    su_github = f'<p class="su-github"><a href="{GITHUB}{pagina.file}">[[Questa pagina su GitHub||This page on GitHub]]</a></p>'
    return f'<main class="pagina-piani" id="contenuto">\n<h1>{pagina.titolo}</h1>\n{pagina.parti[0]["testo"]}<ol class="tappe intere">\n{fili}</ol>\n{resto}{su_github}\n</main>\n'
