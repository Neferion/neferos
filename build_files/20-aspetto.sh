#!/usr/bin/env bash
# Aspetto di NeferOS per KDE Plasma 6: temi Notte, Giorno e WhiteSur, icone, caratteri, barra e dock.
# Le forme vengono dai temi WhiteSur di Vince Liuice (GPL-3.0).
set -euo pipefail

# Commit fissati: la build di domani usa gli stessi file di quella di oggi.
KDE_COMMIT=cf4df59ce91004f7ea39358b1b8ff917d5c329f7

scarica() {
    local nome="$1" commit="$2" dir="/tmp/$1"
    git init -q "${dir}"
    bash /ctx/riprova.sh git -C "${dir}" fetch -q --depth 1 "https://github.com/vinceliuice/${nome}.git" "${commit}"
    git -C "${dir}" checkout -q FETCH_HEAD
}

# Kvantum disegna pulsanti, menu e finestre delle app Qt.
# Inter e' il carattere dell'interfaccia, JetBrains Mono quello del terminale (licenza OFL).
# Del secondo si usa la versione NL, senza legature: nei comandi "--" deve restare "--".
bash /ctx/riprova.sh dnf5 install -y --setopt=install_weak_deps=False kvantum rsms-inter-fonts jetbrains-mono-nl-fonts

scarica WhiteSur-kde "${KDE_COMMIT}"

export HOME=/tmp/casa
mkdir -p "${HOME}"

(cd /tmp/WhiteSur-kde && bash ./install.sh)
bash /ctx/aspetto/icone.sh

# La licenza e i nomi degli autori viaggiano con l'immagine, come chiede la GPL
mkdir -p /usr/share/licenses/WhiteSur-kde
find /tmp/WhiteSur-kde -maxdepth 1 -type f \( -name LICENSE -o -name COPYING -o -name AUTHORS \) \
    -exec install -m 0644 -t /usr/share/licenses/WhiteSur-kde {} +

# I nostri temi: stesse forme di WhiteSur, con i colori e i pulsanti di NeferOS. E WhiteSur con i suoi colori, per chi lo preferisce
python3 /ctx/aspetto/tema.py /usr/share
# Gli originali hanno finito il loro lavoro. Con loro se ne vanno i temi d'esempio di Kvantum:
# fra tutti riempivano le Impostazioni di quaranta schemi di colore. Sfondi: usiamo i nostri.
rm -rf /usr/share/plasma/look-and-feel/com.github.vinceliuice.WhiteSur* \
    /usr/share/plasma/desktoptheme/WhiteSur* \
    /usr/share/aurorae/themes/WhiteSur* \
    /usr/share/color-schemes/{WhiteSur,Kv}*.colors \
    /usr/share/Kvantum/{WhiteSur,Kv}* \
    /usr/share/wallpapers/WhiteSur*

# I nostri file: tema globale, disposizione dei pannelli, comandi
cp -R /ctx/system_files/. /
gtk-update-icon-cache -f -t /usr/share/icons/hicolor

# Gli altri temi usano la stessa disposizione di barra e dock di Notte
temi=/usr/share/plasma/look-and-feel
notte=${temi}/org.neferos.desktop/contents
altri=("${temi}"/org.neferos.{giorno,whitesur.scuro,whitesur.chiaro}.desktop/contents)
for tema in "${altri[@]}"; do
    cp -R "${notte}/layouts" "${tema}/"
done
# Pulsanti, menu, app GTK e terminale li accorda questo, quando il tema cambia dalle Impostazioni
systemctl --global enable neferos-tema.path neferos-batteria.service

# Le decorazioni SVG hanno due motori. Il v2 e' nativo; il primo passa da QML.
plugin=/usr/lib64/qt6/plugins/org.kde.kdecoration3
if [[ -e "${plugin}/org.kde.kwin.aurorae.v2.so" ]]; then
    sed -i 's/^library=.*/library=org.kde.kwin.aurorae.v2/' "${notte}/defaults" "${altri[@]/%//defaults}"
fi
# Finestre senza cornice: il contenuto arriva fino al bordo e l'angolo resta tondo.
# "Auto" vale di suo e fa ignorare BorderSize, quindi va spento.
kwriteconfig6 --file /etc/xdg/kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto false
kwriteconfig6 --file /etc/xdg/kwinrc --group org.kde.kdecoration2 --key BorderSize None

# Tema predefinito per i nuovi utenti. Bazzite e Fedora lo impostano in file diversi:
# aggiorniamo /etc/xdg e ogni altro file che contiene gia' la chiave.
mapfile -t globali < <(grep -rl --include=kdeglobals '^LookAndFeelPackage' /etc/xdg /usr/share/kde-settings 2>/dev/null || true)
globali+=(/etc/xdg/kdeglobals)
for file in "${globali[@]}"; do
    kwriteconfig6 --file "${file}" --group KDE --key LookAndFeelPackage org.neferos.desktop
done

# La coppia che appare in "Impostazioni rapide" e che KDE alterna da sola in modalita' automatica.
# Senza queste righe li' ci sono solo i temi Brezza, e un clic basta a perdere quello di NeferOS.
kwriteconfig6 --file /etc/xdg/kdeglobals --group KDE --key DefaultDarkLookAndFeel org.neferos.desktop
kwriteconfig6 --file /etc/xdg/kdeglobals --group KDE --key DefaultLightLookAndFeel org.neferos.giorno.desktop

# Caratteri: valgono anche per la schermata di accesso e per chi non usa il tema globale
ln -sf /usr/share/fontconfig/conf.avail/30-neferos.conf /etc/fonts/conf.d/30-neferos.conf
for chiave in font menuFont toolBarFont smallestReadableFont fixed; do
    valore=$(sed -n "s/^${chiave}=//p" "${notte}/defaults" | head -n 1)
    kwriteconfig6 --file /etc/xdg/kdeglobals --group General --key "${chiave}" "${valore}"
done
# Bazzite indica qui il profilo del terminale
kwriteconfig6 --file /etc/xdg/kdeglobals --group "Desktop Entry" --key DefaultProfile NeferOS.profile
# Con i colori chiari il terminale passa da solo al profilo chiaro. Qui va il nome, non il file.
kwriteconfig6 --file /etc/xdg/konsolerc --group LightDarkTheme --key SyncProfileWithSystemTheme true
kwriteconfig6 --file /etc/xdg/konsolerc --group LightDarkTheme --key DarkThemeProfile "NeferOS"
kwriteconfig6 --file /etc/xdg/konsolerc --group LightDarkTheme --key LightThemeProfile "NeferOS Giorno"
fc-cache -s

# App GTK: di serie usano il tema Breeze, che prende i colori di KDE
glib-compile-schemas /usr/share/glib-2.0/schemas

# Chi cerca lo sfondo predefinito della distribuzione trova il nostro
ln -sf /usr/share/wallpapers/NeferOS-Dune/contents/images/3840x2160.jxl /usr/share/backgrounds/default.jxl
ln -sf /usr/share/wallpapers/NeferOS-Dune/contents/images_dark/3840x2160.jxl /usr/share/backgrounds/default-dark.jxl

# Finestre che si riducono "a lampada" verso il dock
kwriteconfig6 --file /etc/xdg/kwinrc --group Plugins --key magiclampEnabled true
kwriteconfig6 --file /etc/xdg/kwinrc --group Plugins --key squashEnabled false
# Barra di stato di Dolphin a tutta larghezza: quella ridotta taglia il testo con questo tema
kwriteconfig6 --file /etc/xdg/dolphinrc --group General --key ShowStatusBar FullWidth
chmod 0644 /etc/xdg/kdeglobals /etc/xdg/kwinrc /etc/xdg/dolphinrc /etc/xdg/konsolerc
