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
# Qui sotto cambia quasi tutto: la copia serve alle icone dello stile WhiteSur
cp -a /usr/share/icons/WhiteSur /tmp/WhiteSur-originale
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

app=/usr/share/icons/WhiteSur/apps/scalable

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
for variante in chiara:WhiteSur scura:WhiteSur-dark; do
    tema=/usr/share/icons/${variante#*:}
    install -m 0644 "${icone}/piccole/mouse.svg" "${tema}/apps/22/preferences-desktop-mouse.svg"
    ln -sf preferences-desktop-mouse.svg "${tema}/apps/22/preferences-desktop-peripherals.svg"
    # Quella dei bordi dello schermo era grigia su grigio: sul tema scuro si vedeva una macchia
    install -m 0644 "${icone}/piccole/bordi.svg" "${tema}/apps/22/preferences-desktop-gestures-screenedges.svg"
    rm -f "${tema}/apps/22/input-keyboard.svg"
    for misura in 16 22 24; do
        install -m 0644 "${icone}/piccole/tastiera-${variante%%:*}-${misura}.svg" "${tema}/devices/${misura}/input-keyboard.svg"
    done
    # La cartella da 22 punti ha gli stessi azzurri di quelle grandi, qui sotto
    sed -i 's/#60c0f0/#5f8af5/g; s/#83d4fb/#86a9ff/g; s/#2c96d3/#3a5fd0/g' "${tema}/apps/22/system-file-manager.svg"
done
install -m 0644 "${icone}/piccole/bordi.svg" /usr/share/icons/WhiteSur/preferences/32/preferences-desktop-gestures-screenedges.svg
# Quello che resta delle cartelle di rete: dall'azzurro di macOS al blu lapislazzuli
find /usr/share/icons/WhiteSur*/places/scalable -type f -name '*.svg' -exec \
    sed -i 's/#60c0f0/#5f8af5/g; s/#83d4fb/#86a9ff/g; s/#46a2d7/#3a5fd0/g; s/#008ea2/#1b3aa0/g' {} +

# A ogni programma la sua icona ufficiale, e le nostre a quelli di sistema, alle cartelle e al cestino
python3 -I /ctx/aspetto/programmi.py /ctx/icone
# Lo stile WhiteSur ha le sue, come su macOS: NeferOSWhiteSur
python3 -I /ctx/aspetto/whitesur.py /tmp/WhiteSur-icon-theme /tmp/WhiteSur-originale

# Le icone sono una versione modificata di WhiteSur: il nome mostrato lo dice (GPL-3.0, punto 5)
declare -A nomi=([WhiteSur]="NeferOS Day|NeferOS Giorno" [WhiteSur-light]="NeferOS Day, light|NeferOS Giorno, chiara" [WhiteSur-dark]="NeferOS Night|NeferOS Notte"
    [NeferOSWhiteSur]="WhiteSur Day|WhiteSur Giorno" [NeferOSWhiteSur-light]="WhiteSur Day, light|WhiteSur Giorno, chiara" [NeferOSWhiteSur-dark]="WhiteSur Night|WhiteSur Notte")
for tema in "${!nomi[@]}"; do
    sed -i -e "s/^Name=.*/Name=${nomi[${tema}]%|*}\nName[it]=${nomi[${tema}]#*|}/" \
        -e 's/^Comment=.*/Comment=Icons by Neferion \& Claude AI, from WhiteSur by Vince Liuice\nComment[it]=Icone di Neferion \& Claude AI, da WhiteSur di Vince Liuice/' \
        "/usr/share/icons/${tema}/index.theme"
    find "/usr/share/icons/${tema}" -xtype l -delete
    gtk-update-icon-cache -f -t "/usr/share/icons/${tema}"
done
