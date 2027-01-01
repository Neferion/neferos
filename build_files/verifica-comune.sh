# Controlli che valgono sia per KDE sia per GNOME, e gli attrezzi per farne altri. Lo caricano i due 90-verifica.sh,
# che in fondo chiamano "tira_le_somme".

versione=$(</usr/share/neferos/versione)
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
controlla "icone: ogni programma ha la sua" python3 /ctx/aspetto/verifica_icone.py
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
controlla "shader: il driver ne tiene da parte di piu'" bash -c '
    /usr/lib/systemd/user-environment-generators/30-systemd-environment-d-generator | grep -xcE "(__GL_SHADER_DISK_CACHE_SIZE=10737418240|MESA_SHADER_CACHE_MAX_SIZE=10G)" | grep -qx 2'
# Letto come lo legge tuned: se Bazzite cambia nome al suo profilo, il nostro non saprebbe piu' da dove partire
tetto_al_disco() {
    grep -qx 'performance=throughput-performance-neferos' /etc/tuned/ppd.conf || return 1
    (cd / && python3 -I -) <<'FINE'
from tuned.profiles.factory import Factory
from tuned.profiles.loader import Loader
from tuned.profiles.locator import Locator
from tuned.profiles.merger import Merger
from tuned.profiles.variables import Variables
from tuned.utils.global_config import GlobalConfig

profili = Loader(Locator(["/usr/lib/tuned/profiles"]), Factory(), Merger(), GlobalConfig(), Variables())
di_bazzite, nostro = ({nome: dict(pezzo.options) for nome, pezzo in profili.load(f"throughput-performance-{chi}").units.items()} for chi in ("bazzite", "neferos"))
assert nostro.pop("vm") == {"dirty_bytes": "268435456", "dirty_background_bytes": "67108864"}
del di_bazzite["vm"]
assert nostro == di_bazzite and "cpu" in nostro
FINE
}
controlla "chi scrive tanto non ferma chi legge" tetto_al_disco
controlla "Gaming Center: catalogo" python3 /ctx/gaming-center.py catalogo
controlla "Gaming Center: prepara i giochi di Steam e torna indietro" python3 /ctx/gaming-center.py steam
controlla "Gaming Center: Claude, ChatGPT e GE-Proton si aggiornano ogni giorno" bash -c '
    systemctl --global is-enabled neferos-programmi.timer &&
    XDG_RUNTIME_DIR=/tmp systemd-analyze --user verify --recursive-errors=no neferos-programmi.service neferos-programmi.timer'
controlla "Gaming Center: si accorge dei giochi nuovi di Steam" bash -c '
    systemctl --global is-enabled neferos-guida.path &&
    XDG_RUNTIME_DIR=/tmp systemd-analyze --user verify --recursive-errors=no neferos-guida.service neferos-guida.path'
controlla "Gaming Center: voce nel menu" desktop-file-validate /usr/share/applications/org.neferos.GamingCenter.desktop
controlla "Gaming Center: icona" test -s /usr/share/icons/hicolor/256x256/apps/org.neferos.GamingCenter.png
# Si aprono davvero, su uno schermo finto: un aggiornamento di GTK potrebbe romperli senza avvisare
finestra_di_prova() (
    casa=$(mktemp -d)
    export HOME="${casa}" XDG_RUNTIME_DIR="${casa}" BROADWAY_DISPLAY=:9 GDK_BACKEND=broadway GTK_A11Y=none ADW_DISABLE_PORTAL=1
    gtk4-broadwayd :9 &
    trap 'kill "$!"; rm -r "${casa}"' EXIT
    sleep 1
    timeout 60 dbus-run-session -- python3 "/ctx/$1.py" "${2:-finestra}"
)
in_lingua() { LANGUAGE="$1" "${@:2}"; }
controlla "Gaming Center: la finestra si apre" in_lingua it finestra_di_prova gaming-center
controlla "Gaming Center: e in inglese parla solo inglese" in_lingua en finestra_di_prova gaming-center
avvisa "Gaming Center: i programmi si trovano ancora nei loro negozi" python3 /ctx/gaming-center.py rete
controlla "Portale: voci e password" python3 /ctx/portale.py voci
controlla "Portale: sa raccontare un aggiornamento" python3 /ctx/portale.py aggiornamenti
controlla "Portale: in Questo PC ci sono i dischi veri" python3 /ctx/portale.py dischi
# Su GNOME c'e' di mezzo l'estensione: lo fa prova-scrivania.sh, con la scrivania accesa
if [[ -x /usr/bin/plasmashell ]]; then
    controlla "Portale: le icone sul desktop si mettono e si tolgono" bash -c '
        export HOME="$(mktemp -d)" && xdg-user-dirs-update && python3 /ctx/portale.py icone; esito=$?; rm -r "${HOME}"; exit "${esito}"'
    controlla "Portale: barra come su Windows, e ritorno" bash -c '
        export HOME="$(mktemp -d)" && xdg-user-dirs-update && python3 /ctx/portale.py barra; esito=$?; rm -r "${HOME}"; exit "${esito}"'
fi
# Il servizio e' di Bazzite, e noi ci aggiungiamo la cartella vera del desktop: se cambia nome la nostra aggiunta non serve piu' a niente
controlla "Desktop pulito: il servizio di Bazzite con la nostra aggiunta" bash -c '
    grep -q "steam-icons remove" /usr/lib/systemd/user/steam-icons-cleanup.service &&
    XDG_RUNTIME_DIR=/tmp systemd-analyze --user verify --man=no --recursive-errors=no steam-icons-cleanup.service'
controlla "Portale: aggiornamenti, permesso" python3 -c "import xml.dom.minidom as x; assert 'neferos-aggiornamenti' in x.parse('/usr/share/polkit-1/actions/org.neferos.aggiornamenti.policy').toxml()"
controlla "Portale: la finestra si apre" in_lingua it finestra_di_prova portale
controlla "Portale: anche dove c'è Windows, e in inglese" in_lingua en finestra_di_prova portale windows
controlla "Portale: finito l'aggiornamento chiede se riavviare" in_lingua it finestra_di_prova portale riavvio
controlla "inglese: a nessuna frase manca la sua" python3 /ctx/inglese.py parole
avvisa "Portale: i programmi si trovano ancora su Flathub" python3 /ctx/portale.py rete
controlla "Portale: voce nel menu" desktop-file-validate /usr/share/applications/org.neferos.Portale.desktop
controlla "Portale: benvenuto al primo accesso" desktop-file-validate /etc/xdg/autostart/org.neferos.Portale.desktop
controlla "Portale: icona" test -s /usr/share/icons/hicolor/256x256/apps/org.neferos.Portale.png
controlla "Riavvia in Windows: la scheda madre e il menu" bash /ctx/prova-windows.sh
controlla "Riavvia in Windows: permesso" python3 -c "import xml.dom.minidom as x; assert 'neferos-windows' in x.parse('/usr/share/polkit-1/actions/org.neferos.windows.policy').toxml()"
controlla "Riavvia in Windows: ci si guarda a ogni accesso" bash -c '
    systemctl --global is-enabled neferos-windows.service &&
    XDG_RUNTIME_DIR=/tmp systemd-analyze --user verify --recursive-errors=no neferos-windows.service'
controlla "correttore ortografico in italiano" test -s /usr/share/hunspell/it_IT.dic
controlla "scelta all'accensione: Windows, schermi, lingue e GRUB" python3 /ctx/accensione.py
controlla "scelta all'accensione: ci si guarda a ogni avvio" bash -c '
    systemctl is-enabled neferos-accensione.service neferos-etichette.service &&
    systemd-analyze verify --man=no --recursive-errors=no neferos-accensione.service neferos-etichette.service'
controlla "scelta all'accensione: permesso" python3 -c "import xml.dom.minidom as x; assert 'neferos-accensione' in x.parse('/usr/share/polkit-1/actions/org.neferos.accensione.policy').toxml()"
# Il Portale legge la stessa impostazione con cui il desktop decide se addormentare il PC
controlla "di partenza il PC con la corrente attaccata non si addormenta" env GSETTINGS_BACKEND=memory python3 -c "
import sys
sys.path[:0] = ['/usr/share/neferos/portale', '/usr/share/neferos/gaming-center']
import pc
assert pc.riposo() == 0, pc.riposo()"
# Schermata di avvio. Quella di Bazzite resta solo se di Plymouth non si trova il modulo giusto: vedi 40-avvio.sh
if grep -q '^Theme=neferos$' /usr/share/plymouth/plymouthd.defaults; then
    controlla "avvio: tutti i disegni, nelle tre misure" bash -c '
        cd /usr/share/plymouth/themes/neferos && test -s neferos.plymouth && test -s neferos.script &&
        for misura in 1080 1440 2160; do
            [[ $(find "${misura}" -name "*-*.bmp" | wc -l) == $(grep -o "q([0-9, ]*);" neferos.script | wc -l) ]] || exit 1
            for file in buio.bmp punta.png stella.png lucchetto.png campo.png pallino.png; do test -s "${misura}/${file}" || exit 1; done
        done'
    # Prima che il disco sia aperto Plymouth sa scrivere solo questi segni: gli altri diventano un rettangolo vuoto
    controlla "avvio: nelle scritte nessun segno speciale" \
        python3 -c "open('/usr/share/plymouth/themes/neferos/neferos.script', encoding='ascii').read()"
    controlla "avvio: il modulo di Plymouth si carica" python3 -I -c "
import ctypes, os
for libreria in ('libply.so.5', 'libply-splash-core.so.5', 'libply-splash-graphics.so.5'):
    ctypes.CDLL(libreria, os.RTLD_GLOBAL | os.RTLD_NOW)
ctypes.CDLL('/usr/lib64/plymouth/script.so', os.RTLD_NOW).ply_boot_splash_plugin_get_interface"
    if [[ -f /usr/lib/systemd/system/plasmalogin.service ]]; then
        controlla "avvio: la schermata di accesso prende il posto dell'eclisse" \
            systemd-analyze verify --man=no --recursive-errors=no plasmalogin.service neferos-fine-avvio.service plymouth-quit-wait.service
    fi
else
    echo "::warning::schermata di avvio: e' rimasta quella di Bazzite"
fi
controlla "gamemoderun avvia il gioco" bash -c '[[ "$(gamemoderun echo "due parole")" == "due parole" ]]'
controlla "utente qemu" getent passwd qemu
controlla "numero di versione" grep -qF "NeferOS ${versione} (" /usr/lib/os-release
controlla "nome del PC predefinito" grep -q '^DEFAULT_HOSTNAME="neferos"' /usr/lib/os-release
controlla "la casa e' il nostro sito" grep -q '^HOME_URL="https://neferos.org"' /usr/lib/os-release
controlla "le segnalazioni arrivano a noi" grep -q '^BUG_REPORT_URL="https://github.com/Neferion/neferos/issues"' /usr/lib/os-release
controlla "giorno di questa versione" bash -c '
    giorno=$(sed -nE "s/^VERSION=\"[0-9]+\.([0-9]{8})[^0-9].*/\1/p" /usr/lib/os-release)
    [[ -n "${giorno}" ]] && (( $(date -u +%s) - $(date -u -d "${giorno}" +%s) < 2 * 86400 ))'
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
