"""Gli angoli delle finestre: tondi di solito, dritti quando la finestra e' ingrandita o sta a meta' schermo. GTK 4, GTK 3 e quelle di KDE."""
import time

try:
    from PIL import Image
except ImportError:
    Image = None  # allora decidono le foto


def prova(pc, a):
    pc.persona("pkill -f bin/neferos-portale; true")
    pc.apri("gnome-session-inhibit --inhibit idle sleep infinity" if a.GNOME else "kde-inhibit --power --screenSaver sleep infinity")
    grande, sinistra = (("meta_l", "up"), ("meta_l", "left")) if a.GNOME else (("meta_l", "pgup"), ("meta_l", "left"))
    programmi = {"gtk4": "neferos-gaming-center", "gtk3": "gnome-disks", **({} if a.GNOME else {"kde": "dolphin"})}
    for nome, comando in programmi.items():
        pc.fuori_dai_piedi()
        pc.apri(comando)
        pc.foto(f"{nome}-di-solito", 12)
        for come, tasti in (("ingrandita", grande), ("a-sinistra", sinistra)):
            pc.tasti(*tasti)
            pc.foto(f"{nome}-{come}", 3)
            if not Image:
                continue
            # Sotto la barra in alto, a pochi punti dall'angolo: se e' tondo si vede lo sfondo
            file = sorted(a.CARTELLA.glob(f"*-{nome}-{come}.png"))[-1]
            with Image.open(file) as foto:
                foto = foto.convert("RGB")
                alta = next(y for y in range(8, 60) if foto.getpixel((400, y)) == foto.getpixel((400, y + 1)) == foto.getpixel((400, y + 2)) != foto.getpixel((400, 4)))
                angolo, dentro = foto.getpixel((1, alta + 1)), foto.getpixel((20, alta + 1))
            print(f"{nome} {come}: la finestra comincia a {alta}, angolo {angolo}, accanto {dentro}", flush=True)
            if max(abs(x - y) for x, y in zip(angolo, dentro)) > 12:
                a.difetti.append(f"{nome} {come}: l'angolo della finestra è ancora tondo")
        pc.persona(f"pkill -f {comando}; true")
        time.sleep(2)
