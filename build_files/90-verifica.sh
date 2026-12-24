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
    local descrizione="$1"
    shift
    if "$@" &>/dev/null; then
        echo "[ok]     ${descrizione}"
    else
        echo "::warning::non trovato: ${descrizione}"
    fi
}

valore() { sed -n "s/^$1=//p" "${lnf}/contents/defaults" | head -n 1; }

lnf=/usr/share/plasma/look-and-feel/org.neferos.desktop
controlla "metadati del tema validi" jq -e '.KPlugin.Id == "org.neferos.desktop"' "${lnf}/metadata.json"
controlla "disposizione dei pannelli" test -s "${lnf}/contents/layouts/org.kde.plasma.desktop-layout.js"
# Plasma legge la posizione dei pulsanti solo da questo file, non da "defaults".
controlla "pulsanti delle finestre a sinistra" grep -q '^ButtonsOnLeft=XIA' "${lnf}/contents/layouts/defaults"
controlla "tema predefinito" grep -q '^LookAndFeelPackage=org.neferos.desktop' /etc/xdg/kdeglobals

# Ogni nome scritto in "defaults" deve corrispondere a un file installato.
controlla "schema colori" test -f "/usr/share/color-schemes/$(valore ColorScheme).colors"
controlla "icone" test -f "/usr/share/icons/$(valore Theme)/index.theme"
controlla "cursori" test -d "/usr/share/icons/$(valore cursorTheme)/cursors"
controlla "tema Plasma" test -d "/usr/share/plasma/desktoptheme/$(valore name)"
bordo=$(valore theme)
controlla "bordi finestre" test -d "/usr/share/aurorae/themes/${bordo#__aurorae__svg__}"
controlla "motore dei bordi" test -e "/usr/lib64/qt6/plugins/org.kde.kdecoration3/$(valore library).so"
controlla "finestre senza cornice" bash -c '[[ "$(kreadconfig6 --file /etc/xdg/kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto)" == false ]]'
bordo=$(valore theme); bordo=${bordo##*__}
controlla "bordo ${bordo}: tre pulsanti insieme" grep -q '^ButtonGroupHover=true' "/usr/share/aurorae/themes/${bordo}/${bordo}rc"
controlla "stile Kvantum" test -f /usr/share/Kvantum/WhiteSur/WhiteSurDark.kvconfig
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
# Le icone vanno guardate come le vede il desktop: stesso nome che usa il programma
for icona in org.kde.dolphin:file systemsettings:impostazioni org.kde.konsole:terminale utilities-system-monitor:monitor \
    org.gnome.DiskUtility:dischi filelight:spazio kwrite:testo kdeconnect:telefono hwinfo:processore \
    kmenuedit:menu webapp-manager:web krdc:schermo-remoto spectacle:cattura; do
    controlla "icona ${icona%%:*}" cmp "/usr/share/icons/WhiteSur-dark/apps/scalable/${icona%%:*}.svg" "/usr/share/neferos/icone/${icona##*:}.svg"
done
for icona in web-browser softwarecenter shotwell gnome-music putty; do
    controlla "icona ${icona} tolta" test ! -e "/usr/share/icons/WhiteSur/apps/scalable/${icona}.svg"
done
controlla "nessun collegamento rotto fra le icone" bash -c '[[ -z "$(find /usr/share/icons/WhiteSur* -xtype l -print -quit)" ]]'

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
controlla "utente qemu" getent passwd qemu
controlla "nome del PC predefinito" grep -q '^DEFAULT_HOSTNAME="neferos"' /usr/lib/os-release
controlla "avviso su Fcitx5 tolto" test ! -e /usr/share/ublue-os/announcements/fcitx5-flatpak.msg.json
controlla "gli altri avvisi di Bazzite ci sono" test -x /usr/libexec/bazzite-announcement
controlla "gruppo libvirt" getent group libvirt
controlla "comandi ujust" just --unstable --justfile /usr/share/ublue-os/justfile --show neferos-rapporto

if ((errori > 0)); then
    echo "${errori} controlli falliti." >&2
    exit 1
fi
echo "Tutti i controlli superati."
