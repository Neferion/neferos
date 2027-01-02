#!/usr/bin/env bash
# Controlli finali. Meglio una build rossa su GitHub che un desktop rotto sul tuo PC.
set -euo pipefail
source /ctx/verifica-comune.sh

temi=/usr/share/plasma/look-and-feel
valore() { sed -n "s/^$1=//p" "${lnf}/contents/defaults" | head -n 1; }
configurato() { [[ "$(kreadconfig6 --file "/etc/xdg/$1" --group "$2" --key "$3")" == "$4" ]]; }

controlla "tema predefinito" grep -q '^LookAndFeelPackage=org.neferos.desktop' /etc/xdg/kdeglobals
controlla "coppia automatica: notte" configurato kdeglobals KDE DefaultDarkLookAndFeel org.neferos.desktop
controlla "coppia automatica: giorno" configurato kdeglobals KDE DefaultLightLookAndFeel org.neferos.giorno.desktop
for id in org.neferos.{,giorno.,whitesur.scuro.,whitesur.chiaro.}desktop; do
    lnf="${temi}/${id}"
    t="$(jq -r .KPlugin.Name "${lnf}/metadata.json")"
    controlla "${t}: metadati validi" jq -e --arg id "${id}" '.KPlugin.Id == $id' "${lnf}/metadata.json"
    controlla "${t}: disposizione dei pannelli" test -s "${lnf}/contents/layouts/org.kde.plasma.desktop-layout.js"
    # Plasma legge la posizione dei pulsanti solo da questo file, non da "defaults".
    controlla "${t}: pulsanti delle finestre a sinistra" grep -q '^ButtonsOnLeft=XIA' "${lnf}/contents/layouts/defaults"
    controlla "${t}: anteprima" test -s "${lnf}/contents/previews/preview.png"
    # Ogni nome scritto in "defaults" deve corrispondere a un file installato.
    controlla "${t}: schema colori" test -f "/usr/share/color-schemes/$(valore ColorScheme).colors"
    controlla "${t}: icone" test -f "/usr/share/icons/$(valore Theme)/index.theme"
    controlla "${t}: cursori" test -d "/usr/share/icons/$(valore cursorTheme)/cursors"
    controlla "${t}: tema di barra e dock" test -s "/usr/share/plasma/desktoptheme/$(valore name)/widgets/panel-background.svgz"
    controlla "${t}: sfondo" test -d "/usr/share/wallpapers/$(valore Image)/contents/images"
    controlla "${t}: motore dei bordi" test -e "/usr/lib64/qt6/plugins/org.kde.kdecoration3/$(valore library).so"
    bordo=$(valore theme); bordo=${bordo##*__}
    controlla "${t}: tre pulsanti insieme" grep -q '^ButtonGroupHover=true' "/usr/share/aurorae/themes/${bordo}/${bordo}rc"
    for pulsante in close minimize maximize restore; do
        controlla "${t}: pulsante ${pulsante}" grep -q 'id="active-center"' "/usr/share/aurorae/themes/${bordo}/${pulsante}.svg"
    done
done
lnf=${temi}/org.neferos.desktop
controlla "finestre senza cornice" configurato kwinrc org.kde.kdecoration2 BorderSizeAuto false
# Gli stessi due bordi con i pulsanti come su Windows, per chi sceglie quella barra: ogni pulsante ha tutti i suoi stati
bordo_windows() {
    local pulsante stato cartella=/usr/share/aurorae/themes/NeferOS-$1-windows
    grep -q '^ButtonWidth=46' "${cartella}/NeferOS-$1-windowsrc" && ! grep -q '^ButtonGroupHover=true' "${cartella}/NeferOS-$1-windowsrc" || return 1
    for pulsante in close minimize maximize restore; do
        for stato in active inactive hover hover-inactive pressed deactivated; do
            grep -q "id=\"${stato}-center\"" "${cartella}/${pulsante}.svg" || return 1
        done
    done
    cmp -s "${cartella}/decoration.svg" "/usr/share/aurorae/themes/NeferOS-$1/decoration.svg"
}
for ora in notte giorno; do
    controlla "pulsanti come su Windows: ${ora}" bordo_windows "${ora}"
done
stile=$(kreadconfig6 --file /etc/xdg/Kvantum/kvantum.kvconfig --group General --key theme)
for stile in "${stile}" NeferOSWhiteSur; do
    controlla "stile Kvantum notte: ${stile}" test -s "/usr/share/Kvantum/${stile}/${stile}Dark.kvconfig"
    controlla "stile Kvantum giorno: ${stile}" test -s "/usr/share/Kvantum/${stile}/${stile}.kvconfig"
done
# I temi originali sono stati tolti: nessuna impostazione deve ancora nominarli
controlla "nessun rimando ai temi tolti" bash -c "! grep -rqE '__svg__WhiteSur|ColorScheme=WhiteSur|^theme=WhiteSur|^name=WhiteSur' /etc/xdg ${temi}/org.neferos*"
controlla "ricerca al centro" configurato krunnerrc General FreeFloating true

# App GTK: il tema deve esistere, e i colori che usa il nostro file devono essere fra quelli
# che scrive il modulo di KDE
controlla "app GTK: tema" bash -c '[[ "$(GSETTINGS_BACKEND=memory gsettings get org.gnome.desktop.interface gtk-theme)" == "'"'"'Breeze'"'"'" ]]'
colori_gtk() {
    local nome
    while read -r nome; do
        grep -qaF "${nome}" /usr/lib64/qt6/plugins/kf6/kded/gtkconfig.so || return 1
    done < <(grep -oE '@[a-z_]+_breeze' /usr/share/neferos/gtk/neferos-4.0.css | tr -d @ | sort -u)
}
controlla "app GTK: file del tema" test -s /usr/share/themes/Breeze/gtk-3.0/gtk.css
controlla "app GTK: colori" colori_gtk
controlla "allineamento degli utenti: impronta" grep -qE '^[0-9a-f]{16}$' /usr/share/neferos/impronta
controlla "allineamento degli utenti: servizio" systemctl --global is-enabled neferos-aggiorna-utente.service
# Prova vera su una cartella vuota, due volte: la seconda deve uscire senza toccare niente
allinea() {
    local casa
    casa=$(mktemp -d)
    HOME="${casa}" /usr/libexec/neferos-aggiorna-utente || return 1
    grep -q "neferos-colori.css" "${casa}/.config/gtk-4.0/gtk.css" || return 1
    grep -q '^gtk-theme-name=Breeze' "${casa}/.config/gtk-3.0/settings.ini" || return 1
    test -s "${casa}/.local/share/aurorae/themes/NeferOS-notte/close.svg" || return 1
    echo "/* mio */" >"${casa}/.config/gtk-4.0/gtk.css"
    HOME="${casa}" /usr/libexec/neferos-aggiorna-utente --forza || return 1
    [[ "$(<"${casa}/.config/gtk-4.0/gtk.css")" == "/* mio */" ]]
}
controlla "allineamento degli utenti: prova" allinea
# Quello che una persona si e' scritta da se' resta com'e', anche dove somiglia a una cosa nostra. E se un pezzo non si riesce a scrivere si
# riprova ai tre accessi dopo, non di piu': rifarlo ogni volta rallenterebbe l'accesso per sempre
cose_sue() {
    local casa esito=0 conf bordi ricordo
    casa=$(mktemp -d)
    conf=${casa}/.config bordi=${casa}/.local/share/aurorae/themes ricordo=${casa}/.local/state/neferos/impronta
    accede() { env -u XDG_CONFIG_HOME -u XDG_DATA_HOME -u XDG_STATE_HOME -u XDG_CACHE_HOME HOME="${casa}" /usr/libexec/neferos-aggiorna-utente "$@"; }
    mkdir -p "${conf}/gtk-3.0" "${conf}/gtk-4.0" "${casa}/miei" "${bordi}/NeferOS-notte"
    echo "@import 'personale.css';" >"${conf}/gtk-4.0/gtk.css"
    echo "@import 'colors.css';" >"${casa}/miei/gtk.css"
    ln -s "${casa}/miei/gtk.css" "${conf}/gtk-3.0/gtk.css"
    printf '[org.kde.kdecoration2]\nButtonsOnLeft[$d]\nButtonsOnRight=IA\n' >"${conf}/kwinrc"
    accede || esito=1
    [[ "$(<"${conf}/gtk-4.0/gtk.css")" == "@import 'personale.css';" ]] || esito=2
    [[ -L "${conf}/gtk-3.0/gtk.css" && "$(<"${casa}/miei/gtk.css")" == "@import 'colors.css';" ]] || esito=3
    grep -qx 'ButtonsOnRight=IA' "${conf}/kwinrc" || esito=4
    ! grep -q 'ButtonsOnLeft' "${conf}/kwinrc" || esito=5
    [[ -z "$(ls -A "${bordi}/NeferOS-notte")" && -L "${bordi}/NeferOS-giorno" ]] || esito=6
    # Quello di KDE invece si aggiorna
    echo "@import 'colors.css';" >"${conf}/gtk-4.0/gtk.css"
    accede --forza || esito=7
    grep -q neferos-colori "${conf}/gtk-4.0/gtk.css" || esito=8
    # Al posto della cartella c'e' un file: non ci si puo' scrivere niente
    rm -r "${conf}/gtk-4.0" "${ricordo}"
    : >"${conf}/gtk-4.0"
    for _ in 1 2; do accede 2>/dev/null || esito=9; done
    rm "${conf}/gtk-4.0"
    accede || esito=10
    test -s "${conf}/gtk-4.0/gtk.css" || esito=11
    rm -r "${conf}/gtk-4.0" "${ricordo}"
    : >"${conf}/gtk-4.0"
    for _ in 1 2 3; do accede 2>/dev/null || esito=12; done
    rm "${conf}/gtk-4.0"
    accede || esito=13
    [[ ! -e "${conf}/gtk-4.0" ]] || esito=14
    rm -r "${casa}"
    ((esito == 0)) || echo "cose sue: punto ${esito}" >&2
    return "${esito}"
}
sue=true
cose_sue || sue=false
controlla "allineamento degli utenti: quello che e' di una persona resta com'e'" "${sue}"
# Il cambio di stile, senza un desktop acceso: da NeferOS a WhiteSur e ritorno la cartella personale deve tornare com'era, e a chi ha
# un tema o una coppia di un altro non si tocca niente
cambia_stile() {
    local casa esito=0
    casa=$(mktemp -d)
    mkdir -p "${casa}/.config/kdedefaults"
    con() {
        printf '[KDE]\nLookAndFeelPackage=%s\n%s' "$1" "${2:-}" >"${casa}/.config/kdeglobals"
        env -u XDG_CONFIG_HOME -u XDG_STATE_HOME -u XDG_RUNTIME_DIR HOME="${casa}" /usr/libexec/neferos-tema accesso || esito=1
    }
    bordo_scritto() { [[ "$(sed -n 's/^theme=//p' "${casa}/.config/kwinrc" 2>/dev/null)" == "${1:+__aurorae__svg__$1}" ]]; }
    dice() { [[ "$(HOME="${casa}" XDG_CONFIG_DIRS="${casa}/.config/kdedefaults:/etc/xdg" kreadconfig6 --file "$1" --group "$2" --key "$3")" == "$4" ]]; }
    con org.neferos.desktop
    cp -R "${casa}/.config" "${casa}/prima"
    con org.neferos.whitesur.scuro.desktop
    dice Kvantum/kvantum.kvconfig General theme NeferOSWhiteSur || esito=2
    dice konsolerc LightDarkTheme DarkThemeProfile "$(sed -n 's/^Name=//p' /usr/share/konsole/WhiteSurScuro.profile)" || esito=3
    dice konsolerc LightDarkTheme LightThemeProfile "$(sed -n 's/^Name=//p' /usr/share/konsole/WhiteSurChiaro.profile)" || esito=4
    dice kdeglobals KDE DefaultLightLookAndFeel org.neferos.whitesur.chiaro.desktop || esito=5
    cmp -s /usr/share/neferos/gtk/whitesur-colori.css "${casa}/.config/gtk-4.0/neferos-colori.css" || esito=6
    sed -i 's/^LookAndFeelPackage=.*/LookAndFeelPackage=org.neferos.desktop/' "${casa}/.config/kdeglobals"
    env -u XDG_CONFIG_HOME -u XDG_RUNTIME_DIR HOME="${casa}" /usr/libexec/neferos-tema accesso || esito=7
    dice kdeglobals KDE DefaultLightLookAndFeel org.neferos.giorno.desktop || esito=8
    rmdir "${casa}/.config/kdedefaults/Kvantum"
    sed -i '/^Default.*LookAndFeel=org\.neferos\.\(giorno\.\)\?desktop$/d' "${casa}/.config/kdeglobals"
    diff -r "${casa}/prima" "${casa}/.config" >&2 || esito=9
    con org.kde.breeze.desktop $'DefaultDarkLookAndFeel=org.kde.breezedark.desktop\n'
    ! grep -q neferos-colori "${casa}/.config/gtk-4.0/gtk.css" || esito=10
    con org.neferos.whitesur.chiaro.desktop $'DefaultDarkLookAndFeel=org.kde.breezedark.desktop\n'
    dice kdeglobals KDE DefaultDarkLookAndFeel org.kde.breezedark.desktop || esito=11
    # Con la barra come su Windows i pulsanti cambiano forma, notte e giorno. Con WhiteSur no, e chi ha un bordo suo se lo tiene
    mkdir -p "${casa}/.local/state/neferos"
    echo '{"pannelli": {}, "pulsanti": {"ButtonsOnLeft": null}}' >"${casa}/.local/state/neferos/barra.json"
    con org.neferos.desktop
    bordo_scritto NeferOS-notte-windows && cmp -s /usr/share/neferos/gtk/neferos-windows-colori.css "${casa}/.config/gtk-4.0/neferos-colori.css" || esito=12
    cat /usr/share/neferos/gtk/{neferos,windows}-3.0.css | cmp -s - "${casa}/.config/gtk-3.0/neferos.css" || esito=13
    con org.neferos.giorno.desktop
    bordo_scritto NeferOS-giorno-windows || esito=14
    con org.neferos.whitesur.scuro.desktop
    bordo_scritto && cmp -s /usr/share/neferos/gtk/whitesur-colori.css "${casa}/.config/gtk-4.0/neferos-colori.css" || esito=15
    con org.neferos.giorno.desktop
    echo '{"pannelli": {}}' >"${casa}/.local/state/neferos/barra.json"
    con org.neferos.giorno.desktop
    bordo_scritto && cmp -s /usr/share/neferos/gtk/neferos-3.0.css "${casa}/.config/gtk-3.0/neferos.css" || esito=16
    echo '{"pannelli": {}, "pulsanti": {}}' >"${casa}/.local/state/neferos/barra.json"
    printf '[org.kde.kdecoration2]\ntheme=__aurorae__svg__Altro\n' >"${casa}/.config/kwinrc"
    con org.neferos.desktop
    bordo_scritto Altro || esito=17
    # Tornando indietro vale quello che dice il tema, anche per chi si e' trovato le scelte nascoste
    printf '[org.kde.kdecoration2]\nButtonsOnLeft=XIA\ntheme=daltema\n' >"${casa}/.config/kdedefaults/kwinrc"
    printf '[Desktops]\nNumber=1\n\n[org.kde.kdecoration2]\nButtonsOnLeft[$d]\nButtonsOnRight[$d]\ntheme=__aurorae__svg__NeferOS-notte-windows\n\n[Plugins]\ntheme=suo\n' >"${casa}/.config/kwinrc"
    echo '{"pannelli": {}}' >"${casa}/.local/state/neferos/barra.json"
    con org.neferos.desktop
    dice kwinrc org.kde.kdecoration2 ButtonsOnLeft XIA && dice kwinrc org.kde.kdecoration2 theme daltema && dice kwinrc Plugins theme suo && dice kwinrc Desktops Number 1 || esito=18
    rm -r "${casa}"
    ((esito == 0)) || echo "cambio di stile: punto ${esito}" >&2
    return "${esito}"
}
controlla "cambio di stile: WhiteSur e ritorno" cambia_stile
controlla "cambio di stile: anche dalle Impostazioni di KDE" bash -c '
    systemctl --global is-enabled neferos-tema.path &&
    XDG_RUNTIME_DIR=/tmp systemd-analyze --user verify --recursive-errors=no neferos-tema.service neferos-tema.path'
avvisa "plugin Kvantum per Qt 6" compgen -G '/usr/lib64/qt6/plugins/styles/*vantum*.so'

# Caratteri: non basta che il pacchetto ci sia, il nome scritto nel tema deve essere quello
# che il sistema trova davvero. Altrimenti KDE ripiega su un altro carattere senza dirlo.
carattere() { [[ "$(fc-match -f '%{family[0]}' "$1")" == "$1" ]]; }
for chiave in font menuFont toolBarFont smallestReadableFont fixed activeFont; do
    nome=$(valore "${chiave}")
    controlla "carattere ${chiave}: ${nome%%,*}" carattere "${nome%%,*}"
done
for file in /etc/xdg/kscreenlockerrc /usr/lib/plasmalogin/plasmalogin.conf.d/50-neferos.conf; do
    immagine=$(sed -n 's|^Image=file://||p' "${file}")
    controlla "sfondo indicato in ${file##*/}" test -s "${immagine}"
done
controlla "schermata di caricamento" test -f "${lnf}/contents/splash/Splash.qml"
controlla "immagine della schermata di caricamento" test -f "${lnf}/contents/splash/images/diamante.svg"
controlla "profilo del terminale" test -f "/usr/share/konsole/$(sed -n 's/^DefaultProfile=//p' /etc/xdg/kdeglobals)"
# Konsole cerca i due profili per nome: se non lo trova usa il suo, grigio, senza dirlo
for ora in Dark Light; do
    nome=$(kreadconfig6 --file /etc/xdg/konsolerc --group LightDarkTheme --key "${ora}ThemeProfile")
    controlla "profilo del terminale: ${nome}" grep -qxF "Name=${nome}" /usr/share/konsole/NeferOS.profile /usr/share/konsole/NeferOSGiorno.profile
done
for profilo in /usr/share/konsole/{NeferOS,WhiteSur}*.profile; do
    controlla "colori del terminale: ${profilo##*/}" test -s "/usr/share/konsole/$(sed -n 's/^ColorScheme=//p' "${profilo}").colorscheme"
done
# Se nel tema manca un'icona KDE accorcia il nome e ne prende in prestito un'altra: due voci delle
# Impostazioni finiscono con lo stesso disegno. Ogni voce deve avere la sua.
icone_proprie() {
    python3 - <<'PY'
import glob, os, re, sys
nomi = {os.path.splitext(f)[0] for _, _, file in os.walk("/usr/share/icons/WhiteSur-dark", followlinks=True) for f in file}
prestiti = set()
for voce in glob.glob("/usr/share/systemsettings/categories/*.desktop") + glob.glob("/usr/share/applications/kcm_*.desktop"):
    with open(voce, encoding="utf-8") as f:
        icona = re.search(r"(?m)^Icon=(\S+)", f.read())
    corto = icona[1] if icona else ""
    while corto not in nomi and "-" in corto[2:]:
        corto = corto.rpartition("-")[0]
    if icona and corto in nomi and corto != icona[1]:
        prestiti.add(icona[1])
sys.exit(", ".join(sorted(prestiti)) or 0)
PY
}
controlla "icone delle Impostazioni: ognuna la sua" icone_proprie
for licenza in WhiteSur-kde/LICENSE WhiteSur-icon-theme/COPYING WhiteSur-cursors/LICENSE; do
    controlla "licenza di ${licenza%%/*}" grep -q 'GNU GENERAL PUBLIC LICENSE' "/usr/share/licenses/${licenza}"
done

orologio=/usr/share/plasma/plasmoids/org.neferos.orologio
controlla "orologio NeferOS" jq -e '.KPlugin.Id == "org.neferos.orologio"' "${orologio}/metadata.json"
controlla "orologio NeferOS: ricorda la percentuale della batteria" python3 -c "import sys, xml.dom.minidom as x; assert 'percentuale' in x.parse(sys.argv[1]).toxml()" "${orologio}/contents/config/main.xml"
# Le parti di Plasma che l'orologio usa: se spariscono, la barra resta senza ora
for parte in clock/qmldir workspace/calendar/MonthView.qml; do
    controlla "parte dell'orologio: ${parte%%/*}" test -f "/usr/lib64/qt6/qml/org/kde/plasma/${parte}"
done

cestino=/usr/share/plasma/plasmoids/org.neferos.cestino
controlla "cestino NeferOS" jq -e '.KPlugin.Id == "org.neferos.cestino"' "${cestino}/metadata.json"
# Senza la cartella di Plasma il cestino si apre lo stesso, ma non sa se e' pieno e non prende quello che ci si trascina
avvisa "parte del cestino: la cartella di Plasma" bash -c '
    cd /usr/lib64/qt6/qml/org/kde/private/desktopcontainment/folder &&
    grep -q "name: \"dropCwd\"" folderplugin.qmltypes && grep -q "name: \"openUrl\"" folderplugin.qmltypes'

for widget in kickoff appmenu panelspacer systemtray icontasks marginsseparator showdesktop; do
    avvisa "widget ${widget}" bash -c "
        test -d /usr/share/plasma/plasmoids/org.kde.plasma.${widget} ||
        compgen -G '/usr/lib64/qt6/plugins/plasma/applets/org.kde.plasma.${widget}.so'"
done

# Le app fissate nel dock devono esistere davvero.
while read -r app; do
    avvisa "app nel dock: ${app}" test -f "/usr/share/applications/${app}"
done < <(grep -oP '(?<="applications:)[^"]+' "${lnf}/contents/layouts/org.kde.plasma.desktop-layout.js")

# Tre utenti finti: uno nuovo, uno con i tasti di KDE e uno che ha scelto i suoi
tasti_ai_giochi() {
    local prova utente file esito=0 di_kde='Ctrl+F1\tMeta+F1'
    prova=$(mktemp -d)
    mkdir -p "${prova}"/{nuovo,kde,suoi}/.config
    printf '[kwin]\nSwitch to Desktop 1=%s,%s,Vai al desktop 1\n' "${di_kde}" "${di_kde}" >"${prova}/kde/.config/kglobalshortcutsrc"
    printf '[kwin]\nSwitch to Desktop 1=Meta+K,%s,Vai al desktop 1\n' "${di_kde}" >"${prova}/suoi/.config/kglobalshortcutsrc"
    for utente in nuovo kde suoi; do
        env -u XDG_CONFIG_HOME -u XDG_DATA_HOME -u XDG_CACHE_HOME -u XDG_STATE_HOME HOME="${prova}/${utente}" \
            /usr/libexec/neferos-aggiorna-utente || esito=1
        file="${prova}/${utente}/.config/kglobalshortcutsrc"
        # Nel primo campo, quello dei tasti in uso, non deve restare nessun Ctrl+F
        [[ $(grep -c '^[^=]*=' "${file}") -ge 8 ]] && ! grep -q '^[^=,]*=[^,]*Ctrl+F' "${file}" || esito=2
    done
    grep -qF "=Meta+F1,${di_kde},Switch to Desktop 1" "${prova}/nuovo/.config/kglobalshortcutsrc" || esito=3
    grep -qF "=Meta+F1,${di_kde},Vai al desktop 1" "${prova}/kde/.config/kglobalshortcutsrc" || esito=4
    grep -qF "=Meta+K,${di_kde},Vai al desktop 1" "${prova}/suoi/.config/kglobalshortcutsrc" || esito=5
    rm -r "${prova}"
    return "${esito}"
}
controlla "tasti: Ctrl+F1-F12 arrivano ai giochi" tasti_ai_giochi
# Gestione attività: una voce nostra accanto al Monitor di sistema di KDE, che resta com'e'
controlla "Gestione attività: voce nel menu" desktop-file-validate /usr/share/applications/org.neferos.Attivita.desktop
controlla "Gestione attività: icona" test -s /usr/share/icons/hicolor/256x256/apps/org.neferos.Attivita.png
controlla "Gestione attività: Ctrl+Maiusc+Esc è solo sua" bash -c \
    '[[ "$(grep -rlE "^X-KDE-Shortcuts=.*Ctrl\+Shift\+Esc" /usr/share/applications /usr/share/kglobalaccel)" == /usr/share/applications/org.neferos.Attivita.desktop ]]'
controlla "Gestione attività: pagina del Monitor di sistema" test -s /usr/share/plasma-systemmonitor/applications.page
# Due programmi finti scrivono che cosa e' stato aperto: senza Mission Center, con, con le preferenze
# di chi lo usa gia', con Mission Center che si rompe (134) e che viene chiuso a forza (143)
attivita() {
    local prova esito=0 preferenze app=io.missioncenter.MissionCenter kde="plasma-systemmonitor --page-id applications.page"
    prova=$(mktemp -d)
    preferenze="${prova}/.var/app/${app}/config/glib-2.0/settings/keyfile"
    mkdir "${prova}/bin"
    cat >"${prova}/bin/flatpak" <<'FINE'
#!/usr/bin/bash
echo "${0##*/} $*" >>"${HOME}/aperto"
[[ "${0##*/}" != flatpak || ! -e "${HOME}/esito" ]] || exit "$(<"${HOME}/esito")"
FINE
    chmod 0755 "${prova}/bin/flatpak"
    cp "${prova}/bin/flatpak" "${prova}/bin/plasma-systemmonitor"
    apre() {
        rm -f "${prova}/aperto"
        env -u XDG_DATA_HOME HOME="${prova}" PATH="${prova}/bin:${PATH}" /usr/libexec/neferos-attivita
        [[ "$(<"${prova}/aperto")" == "$1" ]]
    }
    apre "${kde}" || esito=1
    mkdir -p "${prova}/.local/share/flatpak/app/${app}/current"
    apre "flatpak run ${app}" || esito=2
    grep -qx "window-selected-page='apps-page'" "${preferenze}" || esito=3
    echo "le mie" >"${preferenze}"
    apre "flatpak run ${app}" || esito=4
    [[ "$(<"${preferenze}")" == "le mie" ]] || esito=5
    echo 134 >"${prova}/esito"
    apre "flatpak run ${app}"$'\n'"${kde}" || esito=6
    echo 143 >"${prova}/esito"
    apre "flatpak run ${app}" || esito=7
    rm -r "${prova}"
    return "${esito}"
}
controlla "Gestione attività: apre la finestra giusta" attivita
# Un errore nel file di configurazione, o un logo che non c'e', finisce nel testo
saluto() {
    local testo
    testo=$(COLORFGBG="$1" LANGUAGE="$4" /usr/libexec/neferos-info --pipe false 2>&1) || return 1
    grep -qF "$3" <<<"${testo}" && grep -q 'm@' <<<"${testo}" && grep -qF "$2" <<<"${testo}" &&
        grep -q 'KDE Plasma [0-9]' <<<"${testo}" && ! grep -qi 'error' <<<"${testo}"
}
controlla "logo e dati nel terminale, notte" saluto '15;0' '38;2;240;180;85' "NeferOS ${versione}, base Bazzite" it
controlla "logo e dati nel terminale, giorno" saluto '0;15' '38;2;150;88;16' "NeferOS ${versione}, base Bazzite" it
controlla "logo e dati nel terminale, in inglese" saluto '15;0' '38;2;240;180;85' "NeferOS ${versione}, based on Bazzite" en

tira_le_somme
