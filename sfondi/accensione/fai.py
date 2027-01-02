"""I disegni del menu che, quando si accende il PC, fa scegliere fra NeferOS e Windows. In quattro misure, secondo quanto è alto lo schermo.

    python3 fai.py ECLISSE CARTELLA     (servono numpy, opencv, pillow e il carattere Inter)

ECLISSE è il programma compilato da ../eclisse.c. CARTELLA nel sistema è /usr/share/neferos/accensione. Il resto lo fa neferos-accensione.

Con Secure Boot acceso GRUB accetta solo il suo carattere, che in 4K non si legge: qui ogni scritta è un'immagine.
"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ECLISSE, DOVE = sys.argv[1], Path(sys.argv[2])
INTER = Path("/usr/share/fonts/opentype/inter")
FIANCHI = (1, 3, 10)   # il colore dei lati, che continua sugli schermi più larghi: lo stesso è in neferos-accensione
ORO, BIANCO, SPENTO = (255, 196, 112), (255, 255, 255), (140, 154, 205)
SCRITTE = {
    "titolo": {"it": "Che cosa avvio?", "en": "What should I start?"},
    "tasti": {"it": "Frecce per scegliere, Invio per avviare", "en": "Arrow keys to choose, Enter to start"},
    "neferos": {"it": "NeferOS"},
    "windows": {"it": "Windows"},
    "altro": {"it": "Versioni precedenti e BIOS", "en": "Earlier versions and BIOS"},
    "nota-neferos": {"it": "Se non scegli, parte NeferOS", "en": "If you don't choose, NeferOS starts"},
    "nota-windows": {"it": "Se non scegli, parte Windows", "en": "If you don't choose, Windows starts"},
    "nota-ultimo": {"it": "Se non scegli, parte l'ultimo che hai usato", "en": "If you don't choose, the last one you used starts"},
    # La seconda pagina, quella che si apre con «Versioni precedenti e BIOS»
    "titolo_altro": {"it": "Versioni precedenti e BIOS", "en": "Earlier versions and BIOS"},
    "adesso": {"it": "NeferOS attuale", "en": "Current NeferOS"},
    "prima": {"it": "NeferOS precedente", "en": "Previous NeferOS"},
    "ancora": {"it": "NeferOS più vecchio", "en": "The NeferOS before that"},
    "bios": {"it": "Impostazioni del BIOS", "en": "BIOS settings"},
    "nota_altro": {"it": "Un aggiornamento dà problemi? Avvia la versione precedente", "en": "Trouble after an update? Start the previous one"},
    "tasti_altro": {"it": "Invio per avviare, Esc per tornare indietro", "en": "Enter to start, Esc to go back"},
}
PICCOLE = ("altro", "bios")   # le voci che si usano di rado, più in ombra


def scrivi(testo, carattere, misura, colore, file, foglio=None):
    """La scritta su un foglio trasparente: grande quanto lei, oppure in mezzo all'altezza di quello chiesto."""
    tipo = ImageFont.truetype(str(INTER / f"{carattere}.otf"), misura)
    sale, scende = tipo.getmetrics()
    larga, alta = foglio or (round(tipo.getlength(testo)) + 4, sale + scende)
    immagine = Image.new("RGBA", (larga, alta), (*colore, 0))
    ImageDraw.Draw(immagine).text((0, (alta - sale - scende) // 2), testo, font=tipo, fill=(*colore, 255))
    immagine.save(file, optimize=True)


def riquadro(cartella, largo, alto, raggio, spesso, rombo):
    """Quello della voce scelta, tagliato nei nove pezzi che GRUB allunga. A sinistra ha il diamante. Le altre voci ne hanno uno
    uguale ma trasparente, o GRUB le scrive qualche punto più in su."""
    z = 4   # si disegna grande e si rimpicciolisce: i bordi vengono morbidi
    foglio = Image.new("RGBA", (largo * z, alto * z), (*ORO, 0))
    penna = ImageDraw.Draw(foglio)
    penna.rounded_rectangle((0, 0, largo * z - 1, alto * z - 1), raggio * z, fill=(*ORO, 34), outline=(*ORO, 235), width=round(spesso * z))
    x, y, r = rombo * .55 * z, alto * z / 2, rombo * .19 * z
    penna.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=(255, 226, 172, 255))
    foglio = foglio.resize((largo, alto), Image.LANCZOS)
    colonne, righe = (0, rombo, largo - raggio, largo), (0, raggio, alto - raggio, alto)
    for j, nord in enumerate("n s"):
        for i, ovest in enumerate("w e"):
            pezzo, nome = foglio.crop((colonne[i], righe[j], colonne[i + 1], righe[j + 1])), (nord + ovest).strip() or "c"
            pezzo.save(cartella / f"scelta_{nome}.png", optimize=True)
            Image.new("RGBA", pezzo.size, (0, 0, 0, 0)).save(cartella / f"altra_{nome}.png", optimize=True)


for misura in (720, 1080, 1440, 2160):
    cartella, largo, z = DOVE / str(misura), misura * 16 // 9, misura / 1080
    cartella.mkdir(parents=True, exist_ok=True)

    def p(quanto):
        return round(quanto * z)

    grezzo = cartella / "sfondo.ppm"
    subprocess.run([ECLISSE, grezzo, str(largo), str(misura), "7", "notte", ".29", ".5", ".197"], check=True)
    foto = cv2.imread(str(grezzo), cv2.IMREAD_UNCHANGED).astype(np.float32) / 257
    grezzo.unlink()
    x = np.linspace(0, 1, largo, dtype=np.float32)
    resta = np.clip(x / .07, 0, 1) * np.clip((1 - x) / .10, 0, 1)
    resta = (resta * resta * (3 - 2 * resta))[None, :, None]
    foto = foto * resta + np.array(FIANCHI[::-1], np.float32) * (1 - resta)
    cv2.imwrite(str(cartella / "sfondo.jpg"), np.clip(foto + .5, 0, 255).astype(np.uint8),
                [cv2.IMWRITE_JPEG_QUALITY, 88, cv2.IMWRITE_JPEG_PROGRESSIVE, 0, cv2.IMWRITE_JPEG_OPTIMIZE, 1])

    riquadro(cartella, p(46) + p(12) + 40, p(66), p(12), 1.6 * z, p(46))
    for cosa, lingue in SCRITTE.items():
        for lingua, testo in lingue.items():
            file = cartella / (f"{cosa}-{lingua}.png" if len(lingue) > 1 else f"{cosa}.png")
            if cosa.startswith("titolo"):
                scrivi(testo, "InterDisplay-SemiBold", p(46), BIANCO, file)
            elif cosa.startswith(("tasti", "nota")):
                scrivi(testo, "Inter-Regular", p(20), SPENTO, file)
            else:
                scrivi(testo, "InterDisplay-Medium", p(27 if cosa in PICCOLE else 31), SPENTO if cosa in PICCOLE else BIANCO, file, (p(560), p(66) - 2 * p(12)))

    # Le tacche del conto alla rovescia, intorno all'eclisse: un punto di luce ciascuna
    lato = p(16)
    y, x = (np.mgrid[0:lato, 0:lato] - (lato - 1) / 2) / z
    luce = np.clip(1.15 * np.exp(-((np.abs(x) + np.abs(y)) / 3.4) ** 2) + .35 * np.exp(-np.hypot(x, y) / 3), 0, 1) * np.clip((8 - np.hypot(x, y)) / 2, 0, 1)
    tacca = np.zeros((lato, lato, 4), np.uint8)
    tacca[..., :3], tacca[..., 3] = (255, 222, 164), np.round(luce * 255)
    Image.fromarray(tacca, "RGBA").save(cartella / "tacca.png", optimize=True)
    Image.new("RGBA", (2, 2), (0, 0, 0, 0)).save(cartella / "vuoto.png")
