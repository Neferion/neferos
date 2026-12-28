#!/usr/bin/env bash
# Icone e puntatore di NeferOS. Servono sia a KDE sia a GNOME: qui dentro niente che valga per uno solo.
# Il disegno di partenza e' WhiteSur di Vince Liuice (GPL-3.0).
set -euo pipefail

# Commit fissati: la build di domani usa gli stessi file di quella di oggi.
ICONE_COMMIT=73d8040da51a9ed74e47c7366e7e9ff437601a5c
CURSORI_COMMIT=e190baf618ed95ee217d2fd45589bd309b37672b

scarica() {
    local nome="$1" commit="$2" dir="/tmp/$1"
    git init -q "${dir}"
    bash /ctx/riprova.sh git -C "${dir}" fetch -q --depth 1 "https://github.com/vinceliuice/${nome}.git" "${commit}"
    git -C "${dir}" checkout -q FETCH_HEAD
}

scarica WhiteSur-icon-theme "${ICONE_COMMIT}"
scarica WhiteSur-cursors "${CURSORI_COMMIT}"

(cd /tmp/WhiteSur-icon-theme && bash ./install.sh --kde-plasma --dest /usr/share/icons)
(cd /tmp/WhiteSur-cursors && bash ./install.sh)

# La licenza e i nomi degli autori viaggiano con l'immagine, come chiede la GPL
for opera in WhiteSur-icon-theme WhiteSur-cursors; do
    mkdir -p "/usr/share/licenses/${opera}"
    find "/tmp/${opera}" -maxdepth 1 -type f \( -name LICENSE -o -name COPYING -o -name AUTHORS \) \
        -exec install -m 0644 -t "/usr/share/licenses/${opera}" {} +
done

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
declare -A nomi=([WhiteSur]="NeferOS Day|NeferOS Giorno" [WhiteSur-light]="NeferOS Day, light|NeferOS Giorno, chiara" [WhiteSur-dark]="NeferOS Night|NeferOS Notte")
for tema in "${!nomi[@]}"; do
    sed -i -e "s/^Name=.*/Name=${nomi[${tema}]%|*}\nName[it]=${nomi[${tema}]#*|}/" \
        -e 's/^Comment=.*/Comment=Icons by Neferion \& Claude AI, from WhiteSur by Vince Liuice\nComment[it]=Icone di Neferion \& Claude AI, da WhiteSur di Vince Liuice/' \
        "/usr/share/icons/${tema}/index.theme"
    find "/usr/share/icons/${tema}" -xtype l -delete
    gtk-update-icon-cache -f -t "/usr/share/icons/${tema}"
done
