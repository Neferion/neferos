"""Le tre cose che il Gaming Center fa in modo diverso su GNOME: aprire i programmi, il terminale e le icone nuove.

Il resto è identico alla versione KDE. Lo carica neferos-gaming-center prima di aprire la finestra."""
import contextlib
import os
import shlex

import gi

import finestra
import sistema
from lingua import dico

gi.require_version("GioUnix", "2.0")
from gi.repository import Gio, GioUnix, GLib  # noqa: E402


class Contesto(Gio.AppLaunchContext):
    """Consegna al programma il permesso di venire davanti, che la finestra ha chiesto a GNOME al momento del clic."""

    def __init__(self, gettone):
        super().__init__()
        self.gettone = gettone
        if gettone:
            # Vale anche per chi nella voce di menu non dice di aspettarselo
            self.setenv("XDG_ACTIVATION_TOKEN", gettone)

    def do_get_startup_notify_id(self, _programma, _file):
        return self.gettone


def _apri(nome, indirizzo=None, gettone=None):
    """Come un clic nella griglia di GNOME: il programma resta aperto anche se si chiude il Gaming Center."""
    file = sistema.trova_desktop(nome)
    if not file:
        raise sistema.Problema(dico("Non trovo più il programma. Prova a installarlo di nuovo."))
    try:
        GioUnix.DesktopAppInfo.new_from_filename(str(file)).launch_uris([indirizzo] if indirizzo else [], Contesto(gettone))
    except (GLib.Error, TypeError) as errore:
        raise sistema.Problema(dico("Non parte: {0}", errore)) from errore


def _terminale(_pagina, comando):
    comando += f"; echo; read -rp {shlex.quote(dico('Finito. Premi Invio per chiudere.'))}"
    sistema.subprocess.Popen(["ptyxis", "--new-window", "--", "bash", "-lc", comando], start_new_session=True)


def _installa(compito, voce, di_partenza=sistema.installa):
    di_partenza(compito, voce)
    # GNOME cerca icone nuove solo se cambia la data di questa cartella: senza, nel dock ci sarebbe un ingranaggio
    with contextlib.suppress(OSError):
        os.utime(sistema.DATI / "icons/hicolor")


# Se un giorno la versione KDE cambia questi nomi, la build si ferma qui invece di pubblicare pulsanti che non fanno niente
assert callable(sistema._apri) and callable(finestra.Ottimizzazioni._terminale)
sistema.installa = _installa
sistema._apri = _apri
finestra.Ottimizzazioni._terminale = _terminale
