#!/usr/bin/env python3
"""Le icone dello stile WhiteSur. Lo chiama icone.sh dopo programmi.py, e serve sia a KDE sia a GNOME.

Con lo stile NeferOS cartelle, cestino, dischi e programmi di sistema hanno i nostri disegni, e i programmi degli altri l'icona ufficiale.
Con WhiteSur e' tutto come su macOS: i disegni sono quelli di Vince Liuice, e anche i programmi degli altri prendono la tessera
arrotondata. E' un tema a parte, NeferOSWhiteSur. Quello che e' uguale nei due stili sta una volta sola, nel primo: qui ci sono i
collegamenti.

Nessuno dei due ha il logo Apple, i disegni copiati dalle sue app o un marchio messo sul programma di un altro. Al loro posto ci sono altri
disegni dello stesso autore, che ne fa due serie, e dove non bastano i nostri, qui sotto.

whitesur.py PROGETTO_DI_WHITESUR TEMA_APPENA_INSTALLATO
"""

import base64
import io
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from programmi import DISPOSITIVI, ICONE, LUOGHI, PROGRAMMI, SENZA_PADRONE  # noqa: E402

QUI = Path(__file__).resolve().parent
BASE, NUOVO = "WhiteSur", "NeferOSWhiteSur"
VARIANTI = ("", "-light", "-dark")
CON_DISEGNI = ("apps", "devices", "places", "mimes")

# Quale disegno va a ogni gruppo di nomi di programmi.py. Dove manca ce n'e' uno nostro con lo stesso nome del gruppo
PROGRAMMA = {gruppo: ("apps", disegno) for gruppo, disegno in {
    "file": "file-manager", "terminale": "terminal", "impostazioni": "preferences-system", "monitor": "utilities-system-monitor",
    "dischi": "gnome-disks", "spazio": "baobab", "testo": "text-editor", "codice": "kate", "telefono": "preferences-kde-connect",
    "processore": "hwinfo", "menu": "preferences-desktop-icons", "web": "webapp-manager", "schermo_remoto": "remote-desktop",
    "cattura": "accessories-screenshot", "mouse": "preferences-desktop-peripherals", "archivi": "file-roller", "calcolatrice": "calc",
    "immagini": "eog", "firewall": "gufw", "macchine": "virt-manager", "cerca": "preferences-system-search", "aiuto": "help",
    "portafoglio": "kwalletmanager", "emoji": "preferences-desktop-emoticons", "copie": "btrfs-assistant", "aspetto": "theme-config",
    "famiglia": "preferences-system-parental-controls", "video": "org.gnome.Totem", "caratteri": "accessories-character-map",
    "font": "fonts", "registro": "logview", "calendario": "calendar", "orologio": "preferences-system-time", "meteo": "indicator-weather",
    "contatti": "addressbook",
}.items()} | {"firmware": ("devices", "memory")}  # fmt: skip
LUOGO = {"folder-pictures": "folder-images", "folder-network": "folder-html", "folder-publicshare": "folder-public"}
DISPOSITIVO = {gruppo: ("devices", disegno) for gruppo, disegno in {
    "disco": "drive-harddisk", "disco_sistema": "drive-harddisk", "chiavetta": "drive-removable-media", "scheda": "gnome-dev-media-sdmmc",
    "dischetto": "media-optical", "cellulare": "phone", "tastierina": "input-keyboard", "topo": "input-mouse", "joypad": "input-gaming",
    "stampante": "printer", "cuffie": "audio-headphones", "computer": "computer", "portatile": "computer-laptop", "fotocamera": "camera-photo",
}.items()} | {"server": ("places", "network-server")}  # fmt: skip
# Delle due serie si prende la piu' recente. Per questi la prima: somigliano di piu' ai dischi, alle cartelle e agli apparecchi di macOS
DALLA_PRIMA = {"help", "drive-harddisk", "drive-removable-media", "printer", "media-optical"}
# In tutte e due le serie somigliano troppo a un'app di Apple, o hanno il marchio di un altro. Chi cerca questi nomi trova l'icona ufficiale
MAI = set(
    """web-browser safari shotwell gnome-music gnome-sound-recorder gnome-maps polari icloud basket deja-dup timeshift cs-user jockey putty
    variety variety-slideshow accessories-dictionary accessories-podcast accessories-system-cleaner accessories-document-viewer
    accessories-media-converter preferences-system-windows xwaylandvideobridge communicator credentials-preferences
    keyring-manager org.gnome.PasswordSafe org.gnome.World.Secrets wine wine-uninstaller wine-winecfg wine-winefile wine-winetricks
    cpu preferences-devices-cpu phone-apple-iphone multimedia-player Bazaar softwarecenter-debian softwarecenter-manjaro softwarecenter-ubuntu
    distributor-logo-android""".split()
)
# I nomi di sistema che portavano a uno di quelli prendono questo: cartella e disegno, o uno dei nostri gruppi
AL_POSTO = {"keyring-manager": ("nostro", "lucchetto"), "shotwell": ("apps", "eog"), "cpu": ("apps", "hwinfo"), "preferences-devices-cpu": ("apps", "hwinfo")}
# I nomi che cominciano cosi' sono scorciatoie di giochi o di siti, con un'icona loro
SCORCIATOIE = re.compile(r"^(steam_icon_|lutris_|brave-.*-Default$|chrome-.*-Default$|msedge-)")
# I programmi gia' installati che Vince Liuice non ha disegnato: la loro icona ufficiale, intera, sopra una tessera bianca
TESSERE = ("io.github.kolunmi.Bazaar", "input-remapper", "waydroid", "io.github.ublue_os.yafti_gtk", "io.github.rfrench3.bazzite-updater")

# Questi nei gruppi di programmi.py stanno con altri, ma un disegno loro ce l'hanno
CON_IL_SUO = {"okular": ("okular", "org.kde.okular"), "kvantum": ("kvantum",)}

ORO = ("#ffe29a", "#f0a52e")
NOSTRI = {
    "lucchetto": ("#5f6470", "#383b43", '<g transform="rotate(45 32 32)" fill="url(#n)"><path fill-rule="evenodd" d="M32 9.6a10.6 10.6 0 1 1 0 21.2'
                  'a10.6 10.6 0 1 1 0-21.2zm0 5.6a5 5 0 1 0 0 10a5 5 0 1 0 0-10z"/><rect width="5.2" height="24" x="29.4" y="28.8" rx="2.6"/>'
                  '<rect width="8" height="4.4" x="31" y="38.4" rx="1.8"/><rect width="6.6" height="4.4" x="31" y="45.4" rx="1.8"/></g>', ORO),
    "suono": ("#ff6a86", "#ea2f5b", '<path fill="url(#n)" d="M15.4 26.1h6.5l9.2-7.8c1.1-.9 2.7-.1 2.7 1.3v24.8c0 1.4-1.6 2.2-2.7 1.3l-9.2-7.8h-6.5a2.5 2.5 0 0 1-2.5-2.5'
              'v-6.8a2.5 2.5 0 0 1 2.5-2.5z"/><path fill="none" stroke="url(#n)" stroke-linecap="round" stroke-width="3.4" d="M39.4 25.8a9.2 9.2 0 0 1 0 12.4'
              'M45 20.4a17 17 0 0 1 0 23.2"/>', ("#fff", "#ffe3ea")),
    "notifiche": ("#ff7466", "#e6382d", '<path fill="url(#n)" d="M32 14c1.5 0 2.7 1.2 2.7 2.7v.6c5 1.2 8.5 5.6 8.5 11v6.6c0 1.5.5 2.9 1.5 4l1.5 1.7c1.3 1.4.3 3.7-1.7 3.7h-25'
                  'c-2 0-3-2.3-1.7-3.7l1.5-1.7c1-1.1 1.5-2.5 1.5-4v-6.6c0-5.4 3.5-9.8 8.5-11v-.6c0-1.5 1.2-2.7 2.7-2.7zM26.8 47.2h10.4a5.2 5.2 0 0 1-10.4 0z"/>', ("#fff", "#ffe6e2")),
    "tastiera": ("#9aa0aa", "#676c75", '<rect width="42" height="24" x="11" y="20" fill="url(#n)" rx="5"/><path fill="#7b818b" d="'
                 + "".join(f"M{14.6 + k * 6:g} {24 + r * 5.7:g}h4.8v3.9h-4.8z" for r in range(2) for k in range(6)) + 'M14.6 35.4h4.8v3.9h-4.8zM20.6 35.4h22.8v3.9H20.6z'
                 'M44.6 35.4h4.8v3.9h-4.8z"/>', ("#fff", "#eceef1")),
    "documenti": ("#ff8a5c", "#e8492f", '<path fill="url(#n)" d="M21.4 12.6h14.8l9 9v27a2.8 2.8 0 0 1-2.8 2.8h-21a2.8 2.8 0 0 1-2.8-2.8V15.4a2.8 2.8 0 0 1 2.8-2.8z"/>'
                  '<path fill="#f3c1b2" d="M36.2 12.6v6.6a2.4 2.4 0 0 0 2.4 2.4h6.6z"/><path fill="none" stroke="#c9ccd3" stroke-linecap="round" stroke-width="2.4" d="M24 29.6h16'
                  'M24 35.4h16M24 41.2h10"/><rect width="9.6" height="4.6" x="22.8" y="18.4" fill="#ee5a3c" rx="1.6"/>', ("#fff", "#f1f2f5")),
}  # fmt: skip
# Il segno della cartella Modelli, al posto di quello dell'App Store: un foglio gia' diviso in parti. Nelle misure piccole e' di linee sottili
MODELLI = "M6.21 6.12h4.52a1.1 1.1 0 0 1 1.1 1.1v4.52a1.1 1.1 0 0 1-1.1 1.1H6.21a1.1 1.1 0 0 1-1.1-1.1V7.22a1.1 1.1 0 0 1 1.1-1.1zm-.05.53a.5.5 0 0 0-.5.5v1.3h5.62v-1.3a.5.5 0 0 0-.5-.5zm-.5 2.33v2.83a.5.5 0 0 0 .5.5h1.5V8.98zm2.53 0v3.33h2.59a.5.5 0 0 0 .5-.5V8.98z"  # fmt: skip
MODELLI_PICCOLI = {
    16: "M5 2a3 3 0 0 0-3 3v6a3 3 0 0 0 3 3h6a3 3 0 0 0 3-3V5a3 3 0 0 0-3-3zm0 1h6a2 2 0 0 1 2 2v1H3V5a2 2 0 0 1 2-2zM3 7h3v6H5a2 2 0 0 1-2-2zm4 0h6v4a2 2 0 0 1-2 2H7z",
    22: "M7 4a3 3 0 0 0-3 3v8a3 3 0 0 0 3 3h8a3 3 0 0 0 3-3V7a3 3 0 0 0-3-3zm0 1h8a2 2 0 0 1 2 2v1H5V7a2 2 0 0 1 2-2zM5 9h4v8H7a2 2 0 0 1-2-2zm5 0h7v6a2 2 0 0 1-2 2h-5z",
    24: "M8 5a3 3 0 0 0-3 3v8a3 3 0 0 0 3 3h8a3 3 0 0 0 3-3V8a3 3 0 0 0-3-3zm0 1h8a2 2 0 0 1 2 2v1H6V8a2 2 0 0 1 2-2zM6 10h4v8H8a2 2 0 0 1-2-2zm5 0h7v6a2 2 0 0 1-2 2h-5z",
}
# La scritta PDF (carattere Inter, licenza OFL), al posto del marchio di Acrobat
PDF = ("M16.61 47.5H19.12V43.49H21.34C24.16 43.49 25.78 41.8 25.78 39.37C25.78 36.96 24.19 35.23 21.4 35.23H16.61ZM19.12 41.46V37.31H20.93C22.47 37.31 23.19 38.14 23.19 39.37"
       "C23.19 40.61 22.47 41.46 20.93 41.46ZM31.85 47.5C35.58 47.5 37.83 45.19 37.83 41.36C37.83 37.54 35.58 35.23 31.89 35.23H27.54V47.5ZM30.05 45.33V37.4H31.74"
       "C34.09 37.4 35.33 38.62 35.33 41.36C35.33 44.12 34.09 45.33 31.73 45.33ZM39.71 47.5H42.23V42.79H47.24V40.74H42.23V37.32H47.78V35.23H39.71Z")  # fmt: skip


def una(testo, *coppie):
    """Cambia un pezzo di disegno, e si ferma se non c'e' una volta sola: se un giorno il tema lo ridisegna lo si viene a sapere."""
    for vecchio, nuovo in coppie:
        testo, quante = re.subn(vecchio, lambda _: nuovo, testo, flags=re.S)
        if quante != 1:
            sys.exit(f"WhiteSur ha cambiato un disegno: {vecchio!r} c'e' {quante} volte")
    return testo


class Disegni:
    def __init__(self, origine):
        self.prima, self.recente = origine / "src", origine / "alternative"
        self.ombra = re.search(r"<image [^>]*/>", (self.prima / "apps/scalable/lock-screen.svg").read_text())[0]

    def cerca(self, tipo, nome):
        """Il disegno con questo nome, o niente se non si puo' usare."""
        if tipo == "nostro":
            return self.nostro(nome)
        if nome in MAI:
            return self.cerca(*AL_POSTO[nome]) if nome in AL_POSTO else None
        if nome == "preferences-desktop-locale":  # nell'altro c'e' l'emblema delle Nazioni Unite
            return (self.prima / "preferences/32" / f"{nome}.svg").read_text()
        serie = (self.prima, self.recente) if nome in DALLA_PRIMA or tipo == "places" else (self.recente, self.prima)
        file = next((f for s in serie if (f := s / tipo / "scalable" / f"{nome}.svg").is_file()), None)
        if file is None:
            return None
        testo = file.read_text()
        if nome == "remote-desktop":  # la mela nella barra della finestrella
            testo = una(testo, (r"(?<=d=\")M14\.225 15\.594.*?(?=M47\.334 14)", ""))
        if nome == "file-manager":  # la cartellina ha l'azzurro delle cartelle vere
            testo = una(testo, ("#3ab8fb", "#60c0f0"), ("#60c4fb", "#83d4fb"), ("#009ef8", "#3f9bd1"), ("#27affa", "#52addf"))
        if nome == "calendar":  # il giorno della settimana in cinese
            testo = una(testo, (r'<path fill="gray" [^>]*aria-label="[^"]*"[^>]*/>', ""), (r"(?<=<path fill=\"url\(#b\)\" )(?=d=)", 'transform="matrix(1.12 0 0 1.12 -1.02 -2.02)" '))
        if nome == "folder-templates":
            testo = una(testo, (r'(?<=<path )d="M7\.913 6\.607[^"]*"(?=[^>]*/></svg>)', f'd="{MODELLI}" fill-rule="evenodd"'))
        return testo

    def tessera(self, sopra, sotto, dentro, defs=""):
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="64" height="64"><defs><linearGradient id="tessera" x1="32" x2="32" '
            f'y1="4" y2="60" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{sopra}"/><stop offset="1" stop-color="{sotto}"/></linearGradient>{defs}</defs>'
            f'{self.ombra}<rect width="56" height="56" x="4" y="4" fill="url(#tessera)" rx="14"/>{dentro}</svg>\n'
        )

    def nostro(self, nome):
        sopra, sotto, segno, (chiaro, scuro) = NOSTRI[nome]
        sfuma = (f'<linearGradient id="n" x1="32" x2="32" y1="14" y2="50" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{chiaro}"/>'
                 f'<stop offset="1" stop-color="{scuro}"/></linearGradient>')  # fmt: skip
        # Sotto il segno la sua ombra, appena piu' in basso
        ombra = re.sub(r'(fill|stroke)="(?!none)[^"]*"', r'\1="#000"', segno)
        return self.tessera(sopra, sotto, f'<g opacity=".14" transform="translate(0 1)">{ombra}</g>{segno}', sfuma)

    def ufficiale(self, file):
        """L'icona di un programma cosi' com'e', sopra una tessera bianca."""
        if file.suffix == ".png":
            from PIL import Image

            pronta = io.BytesIO()
            Image.open(file).convert("RGBA").resize((160, 160), Image.Resampling.LANCZOS).save(pronta, "PNG", optimize=True)
            dati = base64.b64encode(pronta.getvalue()).decode()
            dentro, misura, angolo = f'<image width="160" height="160" xlink:href="data:image/png;base64,{dati}"/>', 160, (0, 0)
        else:
            testo = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>|<!--.*?-->", "", file.read_text(), flags=re.S)
            radice = re.search(r"<svg\b([^>]*)>(.*)</svg>", testo, re.S)
            vista = re.search(r'viewBox="([^"]+)"', radice[1])
            quadro = [float(n) for n in re.split(r"[ ,]+", vista[1].strip())] if vista else [0, 0, *(float(re.search(rf'\b{lato}="([\d.]+)', radice[1])[1]) for lato in ("width", "height"))]
            dentro, misura, angolo = f"<g{''.join(re.findall(r' (?:fill|style|stroke|xmlns:\w+)=\"[^\"]*\"', radice[1]))}>{radice[2]}</g>", max(quadro[2:]), quadro[:2]
        k = 42 / misura
        return self.tessera("#ffffff", "#e9eaee", f'<g transform="translate({32 - 21 - angolo[0] * k:g} {32 - 21 - angolo[1] * k:g}) scale({k:.5g})">{dentro}</g>')


def via_i_marchi(disegni):
    """Quello che i due stili hanno in comune: i documenti, e i segni in tinta unita delle app di GNOME."""
    base = ICONE / BASE
    for file in (disegni.recente / "mimes/scalable").glob("*.svg"):
        if file.stem != "application-x-firmware":
            shutil.copyfile(file, base / "mimes/scalable" / file.name)
    # Il processore con il nome di chi lo fa, e Acrobat
    (base / "mimes/scalable/application-x-firmware.svg").write_text(disegni.cerca("apps", "hwinfo"))
    pdf = base / "mimes/scalable/application-pdf.svg"
    pdf.write_text(una(pdf.read_text(), (r'(?<=<path id="c" )d="[^"]*"', f'd="{PDF}"')))
    # Il Finder e l'App Store
    for variante in VARIANTI:
        for nome in ("system-file-manager-symbolic", "software-store-symbolic", "gnome-software-symbolic"):
            file = ICONE / f"{BASE}{variante}/apps/symbolic/{nome}.svg"
            if file.parent.parent.is_symlink() or file.is_symlink() or not file.exists():
                continue
            colore = re.search(r"#dedede|#f2f2f2|#363636", file.read_text())
            file.write_text((disegni.recente / "apps/symbolic" / file.name).read_text().replace("#363636", colore[0] if colore else "#363636"))
        for misura, segno in MODELLI_PICCOLI.items():
            posti = [f"places/{misura}/folder-templates.svg"] + (["places/symbolic/folder-templates-symbolic.svg"] if misura == 16 else [])
            for file in (ICONE / f"{BASE}{variante}" / posto for posto in posti):
                if file.is_file() and not file.is_symlink() and not (ICONE / f"{BASE}{variante}/places").is_symlink():
                    file.write_text(una(file.read_text(), (r'\bd="[^"]*"', f'fill-rule="evenodd" d="{segno}"')))
    # L'emblema delle Nazioni Unite sulla lingua del sistema, e la A dell'App Store sugli aggiornamenti
    (base / "apps/scalable/preferences-desktop-locale.svg").write_text(disegni.cerca("apps", "preferences-desktop-locale"))
    (base / "preferences/32/system-software-update.svg").write_text(disegni.cerca("apps", "system-software-update"))


def elenco():
    """I programmi degli altri che prendono la tessera, e gli altri nomi dello stesso programma che nel tema non si capirebbero da soli."""
    righe = [r for r in (QUI / "whitesur-programmi.txt").read_text().splitlines() if not r.startswith("#")]
    nomi, altri = [], {}
    for voce in " ".join(righe).split():
        nome, _, suoi = voce.partition("=")
        nomi.append(nome)
        altri[nome] = set(filter(None, suoi.split(",")))
    return nomi, altri


COMUNI = set("""org com net gnome kde app apps icon desktop player editor studio browser client linux page codeberg free icons code visual tools tool
    manager center control power media music video image viewer www github gitlab logo view http""".split())


def suo(alias, disegno):
    """Il nome e' dello stesso programma del disegno? Nel tema il marchio di mpv va anche a Stremio, e quello di Opera a Odoo."""
    stretto = re.sub(r"[^a-z0-9]", "", alias.lower())
    parole = re.split(r"[^a-z0-9]+|(?<=[a-z])(?=[0-9])", re.sub(r"([a-z])([A-Z])", r"\1 \2", disegno).lower())
    return re.sub(r"[^a-z0-9]", "", disegno.lower()) in stretto or any(p in stretto for p in parole if len(p) > 2 and p not in COMUNI)


def scrivi(cartella, disegno, nomi):
    """Un disegno con il suo primo nome, e gli altri nomi che ci portano."""
    primo, *altri = dict.fromkeys(nomi)
    for nome in (primo, *altri):
        (cartella / f"{nome}.svg").unlink(missing_ok=True)
    (cartella / f"{primo}.svg").write_text(disegno)
    for nome in altri:
        (cartella / f"{nome}.svg").symlink_to(f"{primo}.svg")


def nomi_del_tema(originale, tipo):
    """Tutti i nomi del tema com'era prima di toccarlo, e il disegno a cui portano: (cartella, disegno)."""
    dove = {}
    for file in sorted((originale / tipo / "scalable").glob("*.svg")):
        if (vero := file.resolve()).is_file():
            dove[file.stem] = (vero.relative_to(originale).parts[0], vero.stem)
    return dove


def impalcatura():
    """Le cartelle del tema nuovo: collegamenti a quelle del primo, tranne i disegni grandi."""
    for variante in VARIANTI:
        vecchio, nuovo = ICONE / f"{BASE}{variante}", ICONE / f"{NUOVO}{variante}"
        shutil.rmtree(nuovo, ignore_errors=True)
        nuovo.mkdir()
        for voce in sorted(vecchio.iterdir()):
            if voce.name in ("neferos", "index.theme", "icon-theme.cache"):
                continue
            if "@" in voce.name:
                (nuovo / voce.name).symlink_to(voce.name.split("@")[0])
            elif voce.name not in CON_DISEGNI:
                (nuovo / voce.name).symlink_to(f"../{vecchio.name}/{voce.name}")
            elif voce.is_symlink():  # la variante chiara
                (nuovo / voce.name).symlink_to(f"../{NUOVO}/{voce.name}")
            else:
                (nuovo / voce.name).mkdir()
                for misura in sorted(voce.iterdir()):
                    grandi = misura.name == "scalable"
                    if grandi and not variante:
                        (nuovo / voce.name / "scalable").mkdir()
                    else:
                        (nuovo / voce.name / misura.name).symlink_to(f"../../{NUOVO if grandi else vecchio.name}/{voce.name}/{misura.name}")


def main(origine, originale):
    disegni = Disegni(origine)
    via_i_marchi(disegni)
    impalcatura()
    tema = ICONE / NUOVO
    programmi, in_piu = elenco()
    fatti = 0
    for tipo in CON_DISEGNI:
        cartella, primi = tema / tipo / "scalable", ICONE / BASE / tipo / "scalable"
        if tipo == "mimes":  # uguali nei due stili
            cartella.rmdir()
            cartella.symlink_to(f"../../{BASE}/mimes/scalable")
            continue
        per_disegno = {}
        for nome, (da, disegno) in nomi_del_tema(originale, tipo).items():
            if tipo == "apps" and not SENZA_PADRONE.match(nome):
                if disegno not in in_piu or SCORCIATOIE.match(nome) or not (suo(nome, disegno) or nome in in_piu[disegno]):
                    continue
            # Le cartelle colorate restano con il nome che usa KDE, "folder-green"
            if re.match(r"start-here|multimedia-player-ipod|folder-(apple|mac)|(green|grey|orange|pink|purple|red|yellow)-", nome):
                continue
            per_disegno.setdefault((da, disegno), []).append(nome)
        for (da, disegno), nomi in per_disegno.items():
            if testo := disegni.cerca(da, disegno):
                scrivi(cartella, testo, [disegno, *nomi] if disegno in nomi else nomi)
                fatti += 1
        for disegno, altri in in_piu.items():
            for nome in altri if tipo == "apps" and (cartella / f"{disegno}.svg").exists() else ():
                if not (cartella / f"{nome}.svg").exists():
                    (cartella / f"{nome}.svg").symlink_to(f"{disegno}.svg")
        # Il nostro simbolo nel menu e' lo stesso dei due stili
        for file in primi.glob("start-here*"):
            (cartella / file.name).symlink_to(f"../../../{BASE}/{tipo}/scalable/{file.name}")

    app, luoghi, apparecchi = (tema / tipo / "scalable" for tipo in ("apps", "places", "devices"))
    for disegno, nomi in CON_IL_SUO.items():
        scrivi(app, disegni.cerca("apps", disegno), nomi)
    for gruppo, nomi in PROGRAMMI.items():
        nomi = [nome for nome in nomi.split() if all(nome not in suoi for suoi in CON_IL_SUO.values())]
        scrivi(app, disegni.cerca(*PROGRAMMA.get(gruppo, ("nostro", gruppo))), nomi)
    for gruppo, nomi in LUOGHI.items():
        scrivi(luoghi, disegni.cerca("places", LUOGO.get(gruppo, gruppo)), nomi.split())
    for gruppo, nomi in DISPOSITIVI.items():
        scrivi(apparecchi, disegni.cerca(*DISPOSITIVO[gruppo]), nomi.split())
        # Da 49 punti in su GTK sceglieva quello di un'altra cartella: diventa lo stesso
        for doppio in (altrove / f"{nome}.svg" for nome in nomi.split() for altrove in (app, luoghi)):
            if doppio.exists():
                doppio.unlink()
                doppio.symlink_to(f"../../devices/scalable/{doppio.name}")
    messe = 0
    for nome in TESSERE:
        dove = [ICONE / "hicolor/scalable/apps" / f"{nome}.svg", *(ICONE / f"hicolor/{m}x{m}/apps/{nome}.png" for m in (512, 256, 128))]
        if file := next((f for f in dove if f.is_file()), None):
            scrivi(app, disegni.ufficiale(file), [nome])
            messe += 1

    for cartella in (app, luoghi, apparecchi):
        for file in list(cartella.iterdir()):
            if file.is_symlink() and not file.exists():
                file.unlink()
    for variante in VARIANTI:
        indice = (origine / "src/index.theme").read_text()
        (ICONE / f"{NUOVO}{variante}/index.theme").write_text(indice)
    print(f"Icone di WhiteSur: {fatti} disegni, {len(list(app.iterdir()))} nomi di programmi, {messe} tessere con l'icona ufficiale")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
