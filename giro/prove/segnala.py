"""Assistenza e segnalazioni, nel Portale: la finestra con il rapporto del PC si apre, lo copia e porta al modulo giusto di GitHub.
Il pulsante lo preme la tastiera del PC finto, perche' su Wayland gli appunti li scrive solo chi ha appena ricevuto un tasto o un clic.
Prima con un browser finto, che annota l'indirizzo, poi con quello vero."""
NOSTRI = 'import sys\nsys.path[:0] = ["/usr/share/neferos/portale", "/usr/share/neferos/gaming-center"]\n'
# Apre il Portale su Aiuto, e preme il pulsante della riga che si chiama cosi'
APRI = """
import portale
from gi.repository import Adw, GLib, Gtk

def cerca(pezzo, buono):
    if buono(pezzo):
        return pezzo
    figlio = pezzo.get_first_child()
    while figlio:
        if trovato := cerca(figlio, buono):
            return trovato
        figlio = figlio.get_next_sibling()

def premi():
    riga = cerca(app.finestra, lambda p: isinstance(p, Adw.ActionRow) and p.get_title() == "{0}")
    cerca(riga, lambda p: isinstance(p, Gtk.Button)).emit("clicked")

app = portale.App()
GLib.timeout_add_seconds(7, premi)
app.run(["neferos-portale", "--sezione", "aiuto"])
"""
FINTO = """mkdir -p ~/.local/share/applications; rm -f /tmp/aperto.txt; cat >~/.local/share/applications/browser-finto.desktop <<'FINE'
[Desktop Entry]
Type=Application
Name=Browser finto
Exec=sh -c 'echo "$1" >>/tmp/aperto.txt' finto %u
MimeType=x-scheme-handler/https;x-scheme-handler/http;
FINE
update-desktop-database ~/.local/share/applications; xdg-settings get default-web-browser
xdg-mime default browser-finto.desktop x-scheme-handler/https; xdg-mime query default x-scheme-handler/https"""
CHIUDI = "pkill -f bin/neferos-portale; pkill -f /tmp/segnala.py; sleep 1; true"


def apri(pc, a, nome):
    pc.persona(CHIUDI)
    pc.apri(f"cat >/tmp/segnala.py <<'FINE'\n{NOSTRI}{'import gnome' if a.GNOME else ''}\n{APRI.replace('{0}', nome)}\nFINE\npython3 /tmp/segnala.py >/tmp/segnala.txt 2>&1")


def prova(pc, a):
    print(pc.persona(FINTO)[1], flush=True)
    for nome, modulo, rapporto in (("Segnala un problema", "1-problema", True), ("Lascia un feedback", "2-feedback", True), ("Proponi un'idea", "3-idea", False)):
        pc.persona("rm -f /tmp/aperto.txt")
        pc.apri("wl-copy niente")
        apri(pc, a, nome)
        pc.foto(f"segnala-{modulo}", 14)
        if rapporto:
            pc.tasti("ret")
            pc.foto(f"segnala-{modulo}-copiato", 4)
        a.racconta(f"{nome}: il modulo che si apre", pc.persona(f"cat /tmp/aperto.txt; test \"$(cat /tmp/aperto.txt)\" = 'https://github.com/Neferion/neferos/issues/new?template={modulo}.yml'"))
        copiato = a.racconta(f"{nome}: che cosa c'è negli appunti", pc.persona("timeout 10 wl-paste -n | head -60"))
        if rapporto != ("Secure Boot" in copiato and "NeferOS" in copiato):
            a.difetti.append(f"«{nome}»: negli appunti {'non ' if rapporto else ''}c'è il rapporto")
        print(pc.persona("grep -iE 'error|traceback|critical' -A6 /tmp/segnala.txt | head -20")[1], flush=True)
    pc.persona("rm -f ~/.local/share/applications/browser-finto.desktop; sed -i '/browser-finto/d' ~/.config/mimeapps.list; update-desktop-database ~/.local/share/applications")
    apri(pc, a, "Segnala un problema")
    pc.foto("segnala-vero", 14)
    pc.tasti("ret")
    pc.foto("segnala-browser-vero", 40)
    pc.persona(CHIUDI)
