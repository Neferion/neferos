#!/usr/bin/env bash
# Controlli finali. Meglio una build rossa su GitHub che un desktop rotto sul tuo PC.
set -euo pipefail

errori=0
controlla() {
    local descrizione="$1"
    shift
    if "$@" &>/dev/null; then
        echo "[ok]     ${descrizione}"
    else
        echo "[ERRORE] ${descrizione}" >&2
        errori=$((errori + 1))
    fi
}

# Cose che si possono sistemare dopo: si segnalano, ma non bloccano la build.
avvisa() {
    local descrizione="$1" testo
    shift
    if testo=$("$@" 2>&1); then
        echo "[ok]     ${descrizione}${testo:+ (${testo//$'\n'/, })}"
    else
        echo "::warning::non trovato: ${descrizione}${testo:+ (${testo//$'\n'/, })}"
    fi
}

temi=/usr/share/plasma/look-and-feel
valore() { sed -n "s/^$1=//p" "${lnf}/contents/defaults" | head -n 1; }
configurato() { [[ "$(kreadconfig6 --file "/etc/xdg/$1" --group "$2" --key "$3")" == "$4" ]]; }

controlla "tema predefinito" grep -q '^LookAndFeelPackage=org.neferos.desktop' /etc/xdg/kdeglobals
controlla "coppia automatica: notte" configurato kdeglobals KDE DefaultDarkLookAndFeel org.neferos.desktop
controlla "coppia automatica: giorno" configurato kdeglobals KDE DefaultLightLookAndFeel org.neferos.giorno.desktop
for id in org.neferos.desktop org.neferos.giorno.desktop; do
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
stile=$(kreadconfig6 --file /etc/xdg/Kvantum/kvantum.kvconfig --group General --key theme)
controlla "stile Kvantum notte" test -s "/usr/share/Kvantum/${stile}/${stile}Dark.kvconfig"
controlla "stile Kvantum giorno" test -s "/usr/share/Kvantum/${stile}/${stile}.kvconfig"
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
avvisa "plugin Kvantum per Qt 6" compgen -G '/usr/lib64/qt6/plugins/styles/*vantum*.so'

# Caratteri: non basta che il pacchetto ci sia, il nome scritto nel tema deve essere quello
# che il sistema trova davvero. Altrimenti KDE ripiega su un altro carattere senza dirlo.
carattere() { [[ "$(fc-match -f '%{family[0]}' "$1")" == "$1" ]]; }
for chiave in font menuFont toolBarFont smallestReadableFont fixed activeFont; do
    nome=$(valore "${chiave}")
    controlla "carattere ${chiave}: ${nome%%,*}" carattere "${nome%%,*}"
done
# In fontconfig il trattino separa il nome dalla dimensione: "system-ui" si scrive system\-ui
predefinito() { [[ "$(fc-match -f '%{family[0]}' "$1")" == "$2" ]]; }
controlla "carattere predefinito delle app" predefinito 'system\-ui' Inter
controlla "carattere predefinito del terminale" predefinito monospace "JetBrains Mono NL"

for sfondo in Dune/contents/images Dune/contents/images_dark Eclisse/contents/images Eclisse/contents/images_dark Tramonto/contents/images; do
    controlla "sfondo ${sfondo%%/*} (${sfondo##*/})" test -s "/usr/share/wallpapers/NeferOS-${sfondo}/3840x2160.jxl"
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
# Le icone vanno guardate come le vede il desktop: stesso nome che usa il programma
for icona in org.kde.dolphin:file systemsettings:impostazioni org.kde.konsole:terminale utilities-system-monitor:monitor \
    org.gnome.DiskUtility:dischi filelight:spazio kwrite:testo kdeconnect:telefono hwinfo:processore \
    kmenuedit:menu webapp-manager:web krdc:schermo-remoto spectacle:cattura preferences-desktop-mouse:mouse \
    dialog-password:lucchetto preferences-desktop-sound:suono preferences-desktop-notification-bell:notifiche \
    preferences-desktop-keyboard-shortcut:tastiera; do
    controlla "icona ${icona%%:*}" cmp "/usr/share/icons/WhiteSur-dark/apps/scalable/${icona%%:*}.svg" "/usr/share/neferos/icone/${icona##*:}.svg"
done
for icona in web-browser softwarecenter shotwell gnome-music putty 1password keepassxc; do
    controlla "icona ${icona} tolta" test ! -e "/usr/share/icons/WhiteSur/apps/scalable/${icona}.svg"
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
controlla "nessun collegamento rotto fra le icone" bash -c '[[ -z "$(find /usr/share/icons/WhiteSur* -xtype l -print -quit)" ]]'
for licenza in WhiteSur-kde/LICENSE WhiteSur-icon-theme/COPYING WhiteSur-cursors/LICENSE; do
    controlla "licenza di ${licenza%%/*}" grep -q 'GNU GENERAL PUBLIC LICENSE' "/usr/share/licenses/${licenza}"
done

orologio=/usr/share/plasma/plasmoids/org.neferos.orologio
controlla "orologio NeferOS" jq -e '.KPlugin.Id == "org.neferos.orologio"' "${orologio}/metadata.json"
# Le parti di Plasma che l'orologio usa: se spariscono, la barra resta senza ora
for parte in clock/qmldir workspace/calendar/MonthView.qml; do
    controlla "parte dell'orologio: ${parte%%/*}" test -f "/usr/lib64/qt6/qml/org/kde/plasma/${parte}"
done

for widget in kickoff appmenu panelspacer systemtray icontasks trash; do
    avvisa "widget ${widget}" bash -c "
        test -d /usr/share/plasma/plasmoids/org.kde.plasma.${widget} ||
        compgen -G '/usr/lib64/qt6/plugins/plasma/applets/org.kde.plasma.${widget}.so'"
done

# Le app fissate nel dock devono esistere davvero.
while read -r app; do
    avvisa "app nel dock: ${app}" test -f "/usr/share/applications/${app}"
done < <(grep -oP '(?<="applications:)[^"]+' "${lnf}/contents/layouts/org.kde.plasma.desktop-layout.js")

for comando in qemu-system-x86_64 virsh virt-manager swtpm neferos-game; do
    controlla "comando ${comando}" command -v "${comando}"
done
# All'avvio non deve partire niente che riguardi le macchine virtuali
# Un servizio parte da solo se ha un collegamento in una cartella ".wants" o ".requires".
# Fuori di li' c'e' iscsi.service, che Bazzite blocca apposta: non conta.
accesi=$(find /etc/systemd/system \( -path '*.wants/*' -o -path '*.requires/*' \) \
    \( -name 'virt*' -o -name 'libvirt*' -o -name 'iscsi*' \) -printf '%P\n')
[[ -z "${accesi}" ]] || echo "Accesi all'avvio: ${accesi//$'\n'/, }"
controlla "virtualizzazione spenta all'avvio" test -z "${accesi}"
controlla "servizio V-Cache acceso" systemctl is-enabled neferos-vcache.service
controlla "programma V-Cache" /usr/libexec/neferos-vcache --prova
# Un finto gioco per Windows: con lui acceso l'aggiornamento deve aspettare, dopo una settimana no
aspetta_il_gioco() {
    local prova esito=0
    prova=$(mktemp -d)
    export NEFEROS_FATTO="${prova}/fatto"
    cp /usr/bin/sleep "${prova}/wineserver"
    /usr/libexec/neferos-aggiorna-ora || esito=1
    "${prova}/wineserver" 60 &
    sleep 0.2
    ! /usr/libexec/neferos-aggiorna-ora || esito=2
    touch -d '8 days ago' "${NEFEROS_FATTO}"
    /usr/libexec/neferos-aggiorna-ora || esito=3
    kill "$!"
    touch "${NEFEROS_FATTO}"
    ! /usr/libexec/neferos-aggiorna-ora || esito=4
    rm -r "${prova}"
    return "${esito}"
}
controlla "aggiornamenti: aspettano chi gioca" aspetta_il_gioco
controlla "aggiornamenti: regole al loro posto" systemd-analyze verify --recursive-errors=no uupd.service uupd.timer neferos-pausa-aggiornamento.service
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
controlla "Gaming Center: catalogo" python3 /ctx/gaming-center.py catalogo
controlla "Gaming Center: Claude e ChatGPT si aggiornano ogni giorno" bash -c '
    systemctl --global is-enabled neferos-programmi.timer &&
    XDG_RUNTIME_DIR=/tmp systemd-analyze --user verify --recursive-errors=no neferos-programmi.service neferos-programmi.timer'
controlla "Gaming Center: voce nel menu" desktop-file-validate /usr/share/applications/org.neferos.GamingCenter.desktop
controlla "Gaming Center: icona" test -s /usr/share/icons/hicolor/scalable/apps/org.neferos.GamingCenter.svg
# Si apre davvero, su uno schermo finto: un aggiornamento di GTK potrebbe romperlo senza avvisare
finestra_di_prova() (
    casa=$(mktemp -d)
    export HOME="${casa}" XDG_RUNTIME_DIR="${casa}" BROADWAY_DISPLAY=:9 GDK_BACKEND=broadway GTK_A11Y=none ADW_DISABLE_PORTAL=1
    gtk4-broadwayd :9 &
    trap 'kill "$!"; rm -r "${casa}"' EXIT
    sleep 1
    timeout 60 dbus-run-session -- python3 /ctx/gaming-center.py finestra
)
controlla "Gaming Center: la finestra si apre" finestra_di_prova
avvisa "Gaming Center: i programmi si trovano ancora nei loro negozi" python3 /ctx/gaming-center.py rete
# Gestione attività: una voce nostra accanto al Monitor di sistema di KDE, che resta com'e'
controlla "Gestione attività: voce nel menu" desktop-file-validate /usr/share/applications/org.neferos.Attivita.desktop
controlla "Gestione attività: icona" test -s /usr/share/icons/hicolor/scalable/apps/org.neferos.Attivita.svg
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
controlla "gamemoderun avvia il gioco" bash -c '[[ "$(gamemoderun echo "due parole")" == "due parole" ]]'
controlla "utente qemu" getent passwd qemu
controlla "nome del PC predefinito" grep -q '^DEFAULT_HOSTNAME="neferos"' /usr/lib/os-release
controlla "saluto del terminale" test /usr/libexec/ublue-motd -ef /usr/libexec/neferos-saluto
# Un errore nel file di configurazione, o un logo che non c'e', finisce nel testo
saluto() {
    local testo
    testo=$(COLORFGBG="$1" /usr/libexec/neferos-info --pipe false 2>&1) || return 1
    grep -q 'NeferOS, base Bazzite' <<<"${testo}" && grep -q 'm@' <<<"${testo}" && grep -qF "$2" <<<"${testo}" &&
        grep -q 'KDE Plasma [0-9]' <<<"${testo}" && ! grep -qi 'error' <<<"${testo}"
}
controlla "logo e dati nel terminale, notte" saluto '15;0' '38;2;240;180;85'
controlla "logo e dati nel terminale, giorno" saluto '0;15' '38;2;150;88;16'
controlla "controllo inutile a ogni terminale tolto" test ! -e /etc/profile.d/verify_motd.sh
controlla "macchine virtuali: domanda all'apertura" grep -q '^Exec=/usr/libexec/neferos-macchine' /usr/share/applications/virt-manager.desktop
controlla "macchine virtuali: permesso" python3 -c "import xml.dom.minidom as x; assert 'neferos-virt' in x.parse('/usr/share/polkit-1/actions/org.neferos.virt.policy').toxml()"
controlla "avviso su Fcitx5 tolto" test ! -e /usr/share/ublue-os/announcements/fcitx5-flatpak.msg.json
controlla "gli altri avvisi di Bazzite ci sono" test -x /usr/libexec/bazzite-announcement
controlla "gruppo libvirt" getent group libvirt
controlla "comandi ujust" just --unstable --justfile /usr/share/ublue-os/justfile --show neferos-rapporto

if ((errori > 0)); then
    echo "${errori} controlli falliti." >&2
    exit 1
fi
echo "Tutti i controlli superati."
