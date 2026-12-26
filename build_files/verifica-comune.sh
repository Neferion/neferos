# Controlli che valgono sia per KDE sia per GNOME, e gli attrezzi per farne altri. Lo caricano i due 90-verifica.sh,
# che in fondo chiamano "tira_le_somme".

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

# In fontconfig il trattino separa il nome dalla dimensione: "system-ui" si scrive system\-ui
predefinito() { [[ "$(fc-match -f '%{family[0]}' "$1")" == "$2" ]]; }
controlla "carattere predefinito delle app" predefinito 'system\-ui' Inter
controlla "carattere predefinito del terminale" predefinito monospace "JetBrains Mono NL"

for sfondo in Dune/contents/images Dune/contents/images_dark Eclisse/contents/images Eclisse/contents/images_dark Tramonto/contents/images; do
    controlla "sfondo ${sfondo%%/*} (${sfondo##*/})" test -s "/usr/share/wallpapers/NeferOS-${sfondo}/3840x2160.jxl"
done
controlla "nessun collegamento rotto fra le icone" bash -c '[[ -z "$(find /usr/share/icons/WhiteSur* -xtype l -print -quit)" ]]'
for icona in web-browser softwarecenter shotwell gnome-music putty 1password keepassxc; do
    controlla "icona ${icona} tolta" test ! -e "/usr/share/icons/WhiteSur/apps/scalable/${icona}.svg"
done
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
controlla "Gaming Center: catalogo" python3 /ctx/gaming-center.py catalogo
controlla "Gaming Center: prepara i giochi di Steam e torna indietro" python3 /ctx/gaming-center.py steam
controlla "Gaming Center: Claude, ChatGPT e GE-Proton si aggiornano ogni giorno" bash -c '
    systemctl --global is-enabled neferos-programmi.timer &&
    XDG_RUNTIME_DIR=/tmp systemd-analyze --user verify --recursive-errors=no neferos-programmi.service neferos-programmi.timer'
controlla "Gaming Center: si accorge dei giochi nuovi di Steam" bash -c '
    systemctl --global is-enabled neferos-guida.path &&
    XDG_RUNTIME_DIR=/tmp systemd-analyze --user verify --recursive-errors=no neferos-guida.service neferos-guida.path'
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
controlla "gamemoderun avvia il gioco" bash -c '[[ "$(gamemoderun echo "due parole")" == "due parole" ]]'
controlla "utente qemu" getent passwd qemu
controlla "nome del PC predefinito" grep -q '^DEFAULT_HOSTNAME="neferos"' /usr/lib/os-release
controlla "saluto del terminale" test /usr/libexec/ublue-motd -ef /usr/libexec/neferos-saluto
controlla "controllo inutile a ogni terminale tolto" test ! -e /etc/profile.d/verify_motd.sh
controlla "macchine virtuali: domanda all'apertura" grep -q '^Exec=/usr/libexec/neferos-macchine' /usr/share/applications/virt-manager.desktop
controlla "macchine virtuali: permesso" python3 -c "import xml.dom.minidom as x; assert 'neferos-virt' in x.parse('/usr/share/polkit-1/actions/org.neferos.virt.policy').toxml()"
controlla "avviso su Fcitx5 tolto" test ! -e /usr/share/ublue-os/announcements/fcitx5-flatpak.msg.json
controlla "gli altri avvisi di Bazzite ci sono" test -x /usr/libexec/bazzite-announcement
controlla "gruppo libvirt" getent group libvirt
controlla "comandi ujust" just --unstable --justfile /usr/share/ublue-os/justfile --show neferos-rapporto

tira_le_somme() {
    if ((errori > 0)); then
        echo "${errori} controlli falliti." >&2
        exit 1
    fi
    echo "Tutti i controlli superati."
}
