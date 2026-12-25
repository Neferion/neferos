#!/usr/bin/env bash
# Aspetto di NeferOS per GNOME: stessi colori, icone, caratteri e sfondi della versione KDE.
# Le estensioni di Bazzite restano tutte installate; qui si aggiungono il dock e la nostra.
set -euo pipefail

# Inter e' il carattere dell'interfaccia, JetBrains Mono quello del terminale (licenza OFL)
bash /ctx/riprova.sh dnf5 install -y --setopt=install_weak_deps=False \
    gnome-shell-extension-dash-to-dock rsms-inter-fonts jetbrains-mono-nl-fonts

export HOME=/tmp/casa
mkdir -p "${HOME}"
bash /ctx/aspetto/icone.sh
# In quel tema quello che manca si cerca fra le icone di KDE: qui fra quelle di GNOME
sed -i 's/^Inherits=.*/Inherits=Adwaita,hicolor/' /usr/share/icons/WhiteSur{,-light,-dark}/index.theme

# Le app di GNOME hanno altri nomi. Il lettore di documenti ricalcava Acrobat, il registro di sistema i Promemoria
# di Apple e il cestino quello del suo dock: al loro posto i nostri.
app=/usr/share/icons/WhiteSur/apps/scalable
nostre=/ctx/gnome/system_files/usr/share/neferos/icone
for coppia in accessories-document-viewer:documento logview:registro; do
    [[ -f "${app}/${coppia%%:*}.svg" && ! -L "${app}/${coppia%%:*}.svg" ]] || { echo "Nel tema di icone manca ${coppia%%:*}.svg" >&2; exit 1; }
    install -m 0644 "${nostre}/${coppia#*:}.svg" "${app}/${coppia%%:*}.svg"
done
for nome in org.gnome.Ptyxis ptyxis; do ln -sfn terminal.svg "${app}/${nome}.svg"; done
ln -sfn remote-desktop.svg "${app}/gnome-connections.svg"
for cartelle in /usr/share/icons/WhiteSur{,-dark}/places/scalable; do
    rm -f "${cartelle}"/user-trash*.svg
    install -m 0644 "${nostre}/cestino.svg" "${cartelle}/user-trash.svg"
    install -m 0644 "${nostre}/cestino-pieno.svg" "${cartelle}/user-trash-full.svg"
done
for tema in /usr/share/icons/WhiteSur{,-light,-dark}; do
    find "${tema}" -xtype l -delete
    gtk-update-icon-cache -f -t "${tema}"
done

# I file in comune con la versione KDE, poi i nostri
while read -r voce; do
    [[ -n "${voce}" && "${voce}" != \#* ]] || continue
    mkdir -p "/$(dirname "${voce}")"
    cp -R "/ctx/system_files/${voce}" "/$(dirname "${voce}")/"
done </ctx/gnome/condivisi.txt
cp -R /ctx/gnome/system_files/. /
gtk-update-icon-cache -f -t /usr/share/icons/hicolor

# Impostazioni > Sistema > Informazioni: il logo e' quello di NeferOS, come nella versione KDE. GNOME lo cerca in
# questi due file, uno per il tema chiaro e uno per quello scuro. Il nome dice "base Bazzite".
install -m 0644 /usr/share/neferos/informazioni-giorno.png /usr/share/pixmaps/fedora_logo_med.png
install -m 0644 /usr/share/neferos/informazioni-notte.png /usr/share/pixmaps/fedora_whitelogo_med.png

# Comandi ujust: ai nostri si aggiungono quelli della versione KDE che non parlano di KDE
python3 -I - <<'PY'
import re
with open("/ctx/system_files/usr/share/ublue-os/just/95-neferos.just", encoding="utf-8") as f:
    ricette = re.split(r"\n(?=# .*\n\[group\()", f.read())
comuni = [r.rstrip() for nome in ("virt", "x3d", "avvio") for r in ricette if f"\nneferos-{nome}" in r]
assert len(comuni) == 3, "ricette in comune non trovate"
with open("/usr/share/ublue-os/just/95-neferos.just", "a", encoding="utf-8") as f:
    f.write("\n" + "\n\n".join(comuni) + "\n")
PY

# Colori della scrivania, delle app e del terminale
python3 -I /ctx/gnome/tema.py /usr/share
# GNOME accende solo le estensioni che dicono di essere fatte per la sua versione. Se questa ne ha una nuova lo decide
# la prova della scrivania, alla fine della build: se qualcosa non va si ferma li'.
gnome=$(rpm -q --qf '%{VERSION}' gnome-shell)
sed -i "s/\"shell-version\": .*/\"shell-version\": [\"${gnome%%.*}\"],/" /usr/share/gnome-shell/extensions/neferos@neferion/metadata.json

# Estensioni accese di partenza: quelle che sceglie Bazzite, la nostra e il dock. Non hotedge, che apre la
# panoramica quando si tocca il bordo in basso: proprio dove adesso c'e' il dock.
python3 -I - <<'PY'
import ast, subprocess
def leggi():
    esito = subprocess.run(["gsettings", "get", "org.gnome.shell", "enabled-extensions"], capture_output=True,
                           text=True, check=True, env={"GSETTINGS_BACKEND": "memory", "PATH": "/usr/bin"})
    return ast.literal_eval(esito.stdout)
accese = [nome for nome in leggi() if nome != "hotedge@jonathan.jdoda.ca"]
# Si accendono in ordine: le nostre per prime, cosi' barra e dock sono gia' a posto quando compare la scrivania
accese = ["neferos@neferion", "dash-to-dock@micxgx.gmail.com", *accese]
with open("/usr/share/glib-2.0/schemas/zz1-neferos-estensioni.gschema.override", "w") as f:
    f.write(f"[org.gnome.shell]\nenabled-extensions={accese!r}\n")
PY
glib-compile-schemas /usr/share/glib-2.0/schemas
dconf update
systemctl enable neferos-dconf.service

# Caratteri: valgono anche per le app che non guardano le impostazioni di GNOME
ln -sf /usr/share/fontconfig/conf.avail/30-neferos.conf /etc/fonts/conf.d/30-neferos.conf
fc-cache -s
