"""GeForce NOW dal Gaming Center: deve arrivare il programma di NVIDIA, dal deposito di NVIDIA, lo stesso che si ha con i suoi tre comandi.
In questo PC finto nessuna scheda decodifica i video: il Gaming Center lo dice, e nel browser ci va solo chi lo sceglie."""
import re

NOSTRI = 'import sys\nsys.path[:0] = ["/usr/share/neferos/portale", "/usr/share/neferos/gaming-center"]\n'
DEPOSITO = "https://international.download.nvidia.com/GFNLinux/flatpak/geforcenow.flatpakrepo"
COM_E = ("flatpak info --user com.nvidia.geforcenow | grep -E '^ *(ID|Ref|Origin|Commit|Installation|Runtime):'; "
         "sed -n '/remote \"GeForceNOW\"/,/^$/p' ~/.local/share/flatpak/repo/config | sort; sha256sum ~/.local/share/flatpak/repo/GeForceNOW.trustedkeys.gpg")
AVVIA = """
import finestra
from catalogo import VOCI
from gi.repository import GLib
app = finestra.App()
GLib.timeout_add_seconds(7, lambda: app.finestra.avvia(VOCI["geforcenow"]))
app.run(["neferos-gaming-center", "--cerca", "GeForce NOW"])
"""


def prova(pc, a):
    pc.persona("pkill -f bin/neferos-portale; true")
    pc.apri("gnome-session-inhibit --inhibit idle sleep infinity" if a.GNOME else "kde-inhibit --power --screenSaver sleep infinity")
    a.racconta("installazione dal Gaming Center", pc.python("import sistema\nfrom catalogo import VOCI\nsistema.installa(sistema.in_silenzio(), VOCI['geforcenow'])\nassert 'geforcenow' in sistema.presenti()", 1500))
    nostra = a.racconta("che cosa è arrivato", pc.persona(COM_E))
    a.racconta("tolto", pc.python("import sistema\nfrom catalogo import VOCI\nsistema.togli(sistema.in_silenzio(), VOCI['geforcenow'])\nassert 'geforcenow' not in sistema.presenti()", 300))

    # I comandi di NVIDIA, su un PC che non ha mai visto il suo deposito
    pc.persona("flatpak remote-delete --user --force GeForceNOW; true")
    a.racconta("con i comandi di NVIDIA", pc.persona(f"set -e; flatpak remote-add --user --if-not-exists GeForceNOW {DEPOSITO}; flatpak install --user --noninteractive -y GeForceNOW com.nvidia.geforcenow 2>&1 | tail -3", 1500))
    loro = a.racconta("che cosa è arrivato con i comandi di NVIDIA", pc.persona(COM_E))
    if nostra != loro or "GeForceNOW" not in nostra:
        a.difetti.append("il Gaming Center non installa la stessa cosa dei comandi di NVIDIA")
    a.racconta("il Gaming Center vede quello messo a mano", pc.python("import sistema\nprint(sistema.presenti() & {'geforcenow'})\nassert 'geforcenow' in sistema.presenti()"))
    print(pc.python("import sistema; print('decodifica i video:', sistema.decodifica_video())")[1], flush=True)

    pc.apri(f"python3 - <<'FINE'\n{NOSTRI}{'import gnome' if a.GNOME else ''}\n{AVVIA}\nFINE")
    pc.foto("la-scelta", 16)
    pc.tasti("ret")
    pc.foto("prova-lo-stesso", 30)
    acceso = a.racconta("è acceso il programma di NVIDIA, non il browser", pc.persona("flatpak ps --columns=application | sort | uniq -c; flatpak ps --columns=application | grep -qx com.nvidia.geforcenow"))
    if re.search("chrome|firefox|brave|edge", acceso, re.I):
        a.difetti.append("si è aperto anche un browser")
    # Il suo programma accende da solo la decodifica video di Mesa? Lo dice il suo ambiente
    print(pc.root("for p in $(pgrep -f GeForceNOW); do tr '\\0' '\\n' </proc/$p/environ 2>/dev/null; done | grep -E '^(ANV|RADV|MESA|INTEL|LIBVA|VK_)' | sort | uniq -c")[1], flush=True)
    pc.persona("flatpak kill com.nvidia.geforcenow; pkill -f gaming-center; true")
