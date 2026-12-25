#!/usr/bin/env bash
# Aspetto di NeferOS per KDE Plasma 6: temi Notte e Giorno, icone, caratteri, barra e dock.
# Le forme vengono dai temi WhiteSur di Vince Liuice (GPL-3.0).
set -euo pipefail

# Commit fissati: la build di domani usa gli stessi file di quella di oggi.
KDE_COMMIT=cf4df59ce91004f7ea39358b1b8ff917d5c329f7
ICONE_COMMIT=73d8040da51a9ed74e47c7366e7e9ff437601a5c
CURSORI_COMMIT=e190baf618ed95ee217d2fd45589bd309b37672b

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
scarica WhiteSur-icon-theme "${ICONE_COMMIT}"
scarica WhiteSur-cursors "${CURSORI_COMMIT}"

export HOME=/tmp/casa
mkdir -p "${HOME}"

(cd /tmp/WhiteSur-kde && bash ./install.sh)
(cd /tmp/WhiteSur-icon-theme && bash ./install.sh --kde-plasma --dest /usr/share/icons)
(cd /tmp/WhiteSur-cursors && bash ./install.sh)

# La licenza e i nomi degli autori viaggiano con l'immagine, come chiede la GPL
for opera in WhiteSur-kde WhiteSur-icon-theme WhiteSur-cursors; do
    mkdir -p "/usr/share/licenses/${opera}"
    find "/tmp/${opera}" -maxdepth 1 -type f \( -name LICENSE -o -name COPYING -o -name AUTHORS \) \
        -exec install -m 0644 -t "/usr/share/licenses/${opera}" {} +
done

# I nostri temi: stesse forme di WhiteSur, con i colori e i pulsanti di NeferOS
python3 /ctx/aspetto/tema.py /usr/share
# Gli originali hanno finito il loro lavoro. Con loro se ne vanno i temi d'esempio di Kvantum:
# fra tutti riempivano le Impostazioni di quaranta schemi di colore. Sfondi: usiamo i nostri.
rm -rf /usr/share/plasma/look-and-feel/com.github.vinceliuice.WhiteSur* \
    /usr/share/plasma/desktoptheme/WhiteSur* \
    /usr/share/aurorae/themes/WhiteSur* \
    /usr/share/color-schemes/{WhiteSur,Kv}*.colors \
    /usr/share/Kvantum/{WhiteSur,Kv}* \
    /usr/share/wallpapers/WhiteSur*

# L'opzione --kde-plasma lascia il logo Apple in diverse cartelle. Lo sostituiamo ovunque
# con il nostro simbolo.
simbolo=/ctx/system_files/usr/share/icons/hicolor/scalable/apps/neferos-symbolic.svg
find /usr/share/icons/WhiteSur* -name 'start-here*' -type f -exec cp "${simbolo}" {} \;
find /usr/share/icons/WhiteSur* \( -name 'folder-apple*' -o -name 'safari.svg' \) -delete

# Icone nostre al posto di quelle che ricalcano le app di Apple. A sinistra il nome nel tema,
# a destra il nostro file; gli altri nomi (konsole, org.kde.dolphin...) sono collegamenti e seguono.
app=/usr/share/icons/WhiteSur/apps/scalable
declare -A nostre=(
    [file-manager]=file
    [preferences-system]=impostazioni
    [terminal]=terminale
    [utilities-system-monitor]=monitor
    [gnome-disks]=dischi
    [baobab]=spazio
    [text-editor]=testo
    [preferences-kde-connect]=telefono
    [hwinfo]=processore
    [menu-editor]=menu
    [webapp-manager]=web
    [remote-desktop]=schermo-remoto
    [accessories-screenshot]=cattura
    [keyring-manager]=lucchetto
    [multimedia-volume-control]=suono
    [preferences-desktop-notification]=notifiche
    [preferences-desktop-keyboard]=tastiera
)
for nome in "${!nostre[@]}"; do
    # Se il tema cambia nome a un file, meglio fermarsi qui che ritrovarsi l'icona vecchia
    if [[ ! -f "${app}/${nome}.svg" || -L "${app}/${nome}.svg" ]]; then
        echo "Nel tema di icone manca ${nome}.svg" >&2
        exit 1
    fi
    install -m 0644 "/ctx/system_files/usr/share/neferos/icone/${nostre[${nome}]}.svg" "${app}/${nome}.svg"
done
ln -sf text-editor.svg "${app}/accessories-text-editor.svg"
ln -sf hwinfo.svg "${app}/preferences-devices-cpu.svg"

# Icone con il logo Apple dentro o copiate dalle sue app (Safari, Foto, Musica, App Store...):
# via dal tema, cosi' ogni programma mostra la propria. Prima di cambiare ICONE_COMMIT va
# rilanciato strumenti/cerca-mela.py, che cerca la mela in tutte le icone.
for nome in accessories-system-cleaner input-mouse preferences-desktop-icons preferences-desktop-peripherals \
    preferences-system-windows putty variety variety-slideshow xwaylandvideobridge \
    accessories-camera accessories-dictionary accessories-podcast addressbook applications-system basket \
    calendar cheese cs-user deja-dup eog fonts gnome-maps gnome-music gnome-sound-recorder icloud \
    indicator-weather jockey org.gnome.Totem polari preferences-system-time shotwell software-properties \
    softwarecenter softwarecenter-debian softwarecenter-ubuntu system-software-install \
    system-software-update timeshift web-browser Bazaar io.github.kolunmi.Bazaar; do
    rm -f "${app}/${nome}.svg"
done
rm -f /usr/share/icons/WhiteSur/devices/scalable/{computer,input-mouse,video-television}.svg
find /usr/share/icons/WhiteSur* \( -name 'multimedia-player-ipod*' -o -name 'preferences-desktop-mouse.svg' \) -delete

# Con quelle icone se ne va anche il mouse. Quando nel tema manca un'icona KDE accorcia il nome e
# usa la prima che trova: "Mouse e touchpad" mostrava la stessa di "Impostazioni rapide".
# Le Impostazioni usano i disegni da 22 punti, che in questo tema hanno uno stile a parte.
icone=/ctx/system_files/usr/share/neferos/icone
install -m 0644 "${icone}/mouse.svg" "${app}/preferences-desktop-mouse.svg"
ln -sf preferences-desktop-mouse.svg "${app}/preferences-desktop-peripherals.svg"
# Telefono e tastiera ricalcavano due prodotti Apple, e la tastiera piccola era il tasto Comando
install -m 0644 "${icone}/dispositivo-telefono.svg" /usr/share/icons/WhiteSur/devices/scalable/phone.svg
install -m 0644 "${icone}/dispositivo-tastiera.svg" /usr/share/icons/WhiteSur/devices/scalable/input-keyboard.svg
for variante in chiara:WhiteSur scura:WhiteSur-dark; do
    tema=/usr/share/icons/${variante#*:}
    install -m 0644 "${icone}/piccole/mouse.svg" "${tema}/apps/22/preferences-desktop-mouse.svg"
    ln -sf preferences-desktop-mouse.svg "${tema}/apps/22/preferences-desktop-peripherals.svg"
    rm -f "${tema}/apps/22/input-keyboard.svg"
    for misura in 16 22 24; do
        install -m 0644 "${icone}/piccole/tastiera-${variante%%:*}-${misura}.svg" "${tema}/devices/${misura}/input-keyboard.svg"
    done
    # La cartella da 22 punti ha gli stessi azzurri di quelle grandi, qui sotto
    sed -i 's/#60c0f0/#5f8af5/g; s/#83d4fb/#86a9ff/g; s/#2c96d3/#3a5fd0/g' "${tema}/apps/22/system-file-manager.svg"
done
# Il lucchetto, la tastiera e il volume coprivano anche programmi che hanno un'icona propria
for nome in 1password com.onepassword.OnePassword appimagekit-1password keepassx keepassx2 keepassxc \
    org.keepassxc.KeePassXC appimagekit-org.keepassxc.KeePassXC seahorse org.gnome.Seahorse \
    org.gnome.seahorse.Application kleopatra org.kde.kleopatra kgpg org.kde.kgpg gpa org.gnupg.GPA cryfs-gui \
    com.github.christophernugent.locksmith info.olasagasti.revelation revelation ktouch org.kde.ktouch \
    org.kde.kcharselect org.fcitx.Fcitx5 pavucontrol org.pulseaudio.pavucontrol; do
    rm -f "${app}/${nome}.svg"
done
rm -f /usr/share/icons/WhiteSur/devices/scalable/multimedia-player-apple-ipod-touch.svg

# Cartelle: dall'azzurro di macOS al blu lapislazzuli. "Modelli" aveva il simbolo dell'App Store.
find /usr/share/icons/WhiteSur*/places/scalable -type f -name '*.svg' -exec \
    sed -i 's/#60c0f0/#5f8af5/g; s/#83d4fb/#86a9ff/g; s/#46a2d7/#3a5fd0/g; s/#008ea2/#1b3aa0/g' {} +
# Il compasso viene da folder-design.svg, che pero' KDE colora a modo suo: qui va sulla cartella normale.
for cartelle in /usr/share/icons/WhiteSur*/places/scalable; do
    rm -f "${cartelle}"/folder-*-templates.svg
    compasso=$(grep -o ' d="m31\.887 21\.971[^"]*"' "${cartelle}/folder-design.svg")
    rm -f "${cartelle}/folder-templates.svg"
    sed "s|</svg>|<path transform=\"scale(.26458)\"${compasso} opacity=\".18\"/></svg>|" "${cartelle}/folder.svg" >"${cartelle}/folder-templates.svg"
done

# Le icone sono una versione modificata di WhiteSur: il nome mostrato lo dice (GPL-3.0, punto 5)
declare -A nomi=([WhiteSur]="NeferOS Giorno" [WhiteSur-light]="NeferOS Giorno, chiara" [WhiteSur-dark]="NeferOS Notte")
for tema in "${!nomi[@]}"; do
    sed -i -e "s/^Name=.*/Name=${nomi[${tema}]}/" \
        -e 's/^Comment=.*/Comment=Icone di Neferion \& Claude AI, da WhiteSur di Vince Liuice/' \
        "/usr/share/icons/${tema}/index.theme"
    find "/usr/share/icons/${tema}" -xtype l -delete
    gtk-update-icon-cache -f -t "/usr/share/icons/${tema}"
done

# I nostri file: tema globale, disposizione dei pannelli, comandi
cp -R /ctx/system_files/. /
gtk-update-icon-cache -f -t /usr/share/icons/hicolor

# Giorno usa la stessa disposizione di barra e dock di Notte
temi=/usr/share/plasma/look-and-feel
notte=${temi}/org.neferos.desktop/contents
giorno=${temi}/org.neferos.giorno.desktop/contents
cp -R "${notte}/layouts" "${giorno}/"

# Le decorazioni SVG hanno due motori. Il v2 e' nativo; il primo passa da QML.
plugin=/usr/lib64/qt6/plugins/org.kde.kdecoration3
if [[ -e "${plugin}/org.kde.kwin.aurorae.v2.so" ]]; then
    sed -i 's/^library=.*/library=org.kde.kwin.aurorae.v2/' "${notte}/defaults" "${giorno}/defaults"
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
