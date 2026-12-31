"""WowUp con gli addon di Wago, su KDE: nelle foto del giro a volte c'e' la sua icona in alto ma non la finestra. Quante volte si apre con
Wayland, che e' come parte da solo, e quante con X11?"""
import time

VIA = "pkill -f mount_wowup; sleep 4; true"


def prova(pc, a):
    pc.persona("pkill -f bin/neferos-portale; true")
    pc.apri("kde-inhibit --power --screenSaver sleep infinity" if not a.GNOME else "gnome-session-inhibit --inhibit idle sleep infinity")
    a.racconta("installazione", pc.python("import sistema\nfrom catalogo import VOCI\nsistema.installa(sistema.in_silenzio(), VOCI['wowup'])", 600))
    programma = a.racconta("dove sta", pc.persona("find ~/.local ~/Applications ~/Applicazioni -iname '*wowup*.AppImage' 2>/dev/null | head -1")).strip()
    for volta in range(6):
        for come in ("wayland", "x11"):
            pc.apri(f"exec '{programma}' --ozone-platform={come}")
            pc.foto(f"wowup-{come}-{volta + 1}", 22)
            # Una finestra X11 la vede anche xprop; per Wayland decide la foto
            pc.persona(VIA)
