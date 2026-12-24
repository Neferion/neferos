#!/usr/bin/env bash
# Aspetto in stile macOS per KDE Plasma 6. Temi WhiteSur di Vince Liuice (GPL-3.0).
set -euo pipefail

# Commit fissati: la build di domani usa gli stessi file di quella di oggi.
KDE_COMMIT=cf4df59ce91004f7ea39358b1b8ff917d5c329f7
ICONE_COMMIT=73d8040da51a9ed74e47c7366e7e9ff437601a5c
CURSORI_COMMIT=e190baf618ed95ee217d2fd45589bd309b37672b

scarica() {
    local nome="$1" commit="$2" dir="/tmp/$1"
    git init -q "${dir}"
    git -C "${dir}" fetch -q --depth 1 "https://github.com/vinceliuice/${nome}.git" "${commit}"
    git -C "${dir}" checkout -q FETCH_HEAD
}

# Kvantum disegna pulsanti, menu e finestre delle app Qt.
# Inter e' il carattere dell'interfaccia, JetBrains Mono quello del terminale (licenza OFL).
# Del secondo si usa la versione NL, senza legature: nei comandi "--" deve restare "--".
dnf5 install -y --setopt=install_weak_deps=False kvantum rsms-inter-fonts jetbrains-mono-nl-fonts

scarica WhiteSur-kde "${KDE_COMMIT}"
scarica WhiteSur-icon-theme "${ICONE_COMMIT}"
scarica WhiteSur-cursors "${CURSORI_COMMIT}"

export HOME=/tmp/casa
mkdir -p "${HOME}"

(cd /tmp/WhiteSur-kde && bash ./install.sh)
(cd /tmp/WhiteSur-icon-theme && bash ./install.sh --kde-plasma --dest /usr/share/icons)
(cd /tmp/WhiteSur-cursors && bash ./install.sh)

# Le varianti "Liquid" puntano a cursori, icone e temi che non esistono: via dalla lista.
rm -rf /usr/share/plasma/look-and-feel/com.github.vinceliuice.WhiteSurLiquid*
# Sfondi del tema: usiamo i nostri.
rm -rf /usr/share/wallpapers/WhiteSur*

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

for tema in WhiteSur WhiteSur-light WhiteSur-dark; do
    find "/usr/share/icons/${tema}" -xtype l -delete
    gtk-update-icon-cache -f -t "/usr/share/icons/${tema}"
done

# I nostri file: tema globale, disposizione dei pannelli, comandi
cp -R /ctx/system_files/. /
gtk-update-icon-cache -f -t /usr/share/icons/hicolor

# Le decorazioni SVG hanno due motori. Il v2 e' nativo; il primo passa da QML.
tema=/usr/share/plasma/look-and-feel/org.neferos.desktop/contents/defaults
plugin=/usr/lib64/qt6/plugins/org.kde.kdecoration3
if [[ -e "${plugin}/org.kde.kwin.aurorae.v2.so" ]]; then
    sed -i 's/^library=.*/library=org.kde.kwin.aurorae.v2/' "${tema}"
fi
# Finestre senza cornice: il contenuto arriva fino al bordo e l'angolo resta tondo.
# "Auto" vale di suo e fa ignorare BorderSize, quindi va spento.
kwriteconfig6 --file /etc/xdg/kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto false
kwriteconfig6 --file /etc/xdg/kwinrc --group org.kde.kdecoration2 --key BorderSize None
# Due ritocchi al bordo: passando su un pulsante si accendono tutti e tre, come su macOS;
# la linea scura laterale esce di un pixel, altrimenti senza cornice il contenuto la copre.
for rc in /usr/share/aurorae/themes/WhiteSur*/*rc; do
    kwriteconfig6 --file "${rc}" --group General --key ButtonGroupHover true
    for lato in PaddingLeft PaddingRight; do
        largo=$(kreadconfig6 --file "${rc}" --group Layout --key "${lato}")
        kwriteconfig6 --file "${rc}" --group Layout --key "${lato}" "$((largo + 1))"
    done
done

# Tema predefinito per i nuovi utenti. Bazzite e Fedora lo impostano in file diversi:
# aggiorniamo /etc/xdg e ogni altro file che contiene gia' la chiave.
mapfile -t globali < <(grep -rl --include=kdeglobals '^LookAndFeelPackage' /etc/xdg /usr/share/kde-settings 2>/dev/null || true)
globali+=(/etc/xdg/kdeglobals)
for file in "${globali[@]}"; do
    kwriteconfig6 --file "${file}" --group KDE --key LookAndFeelPackage org.neferos.desktop
done

# Caratteri: valgono anche per la schermata di accesso e per chi non usa il tema globale
ln -sf /usr/share/fontconfig/conf.avail/30-neferos.conf /etc/fonts/conf.d/30-neferos.conf
for chiave in font menuFont toolBarFont smallestReadableFont fixed; do
    valore=$(sed -n "s/^${chiave}=//p" "${tema}" | head -n 1)
    kwriteconfig6 --file /etc/xdg/kdeglobals --group General --key "${chiave}" "${valore}"
done
# Bazzite indica qui il profilo del terminale
kwriteconfig6 --file /etc/xdg/kdeglobals --group "Desktop Entry" --key DefaultProfile NeferOS.profile
fc-cache -s

# Chi cerca lo sfondo predefinito della distribuzione trova il nostro
ln -sf /usr/share/wallpapers/NeferOS-Dune/contents/images/3840x2160.jxl /usr/share/backgrounds/default.jxl
ln -sf /usr/share/wallpapers/NeferOS-Dune/contents/images_dark/3840x2160.jxl /usr/share/backgrounds/default-dark.jxl

# Finestre che si riducono "a lampada" verso il dock
kwriteconfig6 --file /etc/xdg/kwinrc --group Plugins --key magiclampEnabled true
kwriteconfig6 --file /etc/xdg/kwinrc --group Plugins --key squashEnabled false
# Barra di stato di Dolphin a tutta larghezza: quella ridotta taglia il testo con questo tema
kwriteconfig6 --file /etc/xdg/dolphinrc --group General --key ShowStatusBar FullWidth
chmod 0644 /etc/xdg/kdeglobals /etc/xdg/kwinrc /etc/xdg/dolphinrc
