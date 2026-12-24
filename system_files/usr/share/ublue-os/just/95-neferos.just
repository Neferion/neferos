# vim: set ft=make :

# Applica l'aspetto NeferOS e ricrea barra e dock (notte o giorno)
[group("neferos")]
neferos-aspetto TEMA="notte":
    #!/usr/bin/bash
    set -euo pipefail
    case "{{ TEMA }}" in
        notte) tema=org.neferos.desktop ;;
        giorno) tema=org.neferos.giorno.desktop ;;
        *)
            echo "Uso: ujust neferos-aspetto notte|giorno" >&2
            exit 2
            ;;
    esac
    echo "I pannelli attuali verranno sostituiti con barra in alto e dock."
    read -rp "Continuo? [s/N] " risposta
    [[ "${risposta,,}" == "s" ]] || exit 0
    # In un sistema bootc le date dei file non cambiano: KDE non si accorge delle app nuove
    # e nel dock comparirebbe un'icona col punto interrogativo.
    kbuildsycoca6 --noincremental &>/dev/null || true
    /usr/libexec/neferos-aggiorna-utente --forza
    plasma-apply-lookandfeel --apply "$tema" --resetLayout
    echo "Fatto. Esci e rientra nella sessione per completare il cambio."

# Macchine virtuali: on, off o stato
[group("neferos")]
neferos-virt AZIONE="stato":
    #!/usr/bin/bash
    set -euo pipefail
    case "{{ AZIONE }}" in
        on)
            sudo /usr/libexec/neferos-virt on "$USER"
            echo "Fatto. Le macchine virtuali si aprono dal Gestore macchine virtuali."
            ;;
        off)
            sudo /usr/libexec/neferos-virt off
            echo "Servizi spenti. Le macchine virtuali restano sul disco."
            ;;
        stato)
            if [[ -e /dev/kvm ]]; then
                echo "KVM:       disponibile"
            else
                echo "KVM:       assente (attiva SVM o VT-x nel BIOS)"
            fi
            gruppi=$(find /sys/kernel/iommu_groups -mindepth 1 -maxdepth 1 2>/dev/null | wc -l)
            echo "IOMMU:     ${gruppi} gruppi (0 = spento: serve solo per dare una GPU a una VM)"
            echo "Servizi:   $(systemctl is-enabled virtqemud.socket 2>/dev/null || true)"
            if grep -qw libvirt <<<"$(id -nG "$USER")"; then
                echo "Permessi:  a posto"
            else
                echo "Permessi:  manca il gruppo libvirt (ujust neferos-virt on)"
            fi
            ;;
        *)
            echo "Uso: ujust neferos-virt on|off|stato" >&2
            exit 2
            ;;
    esac

# Ryzen X3D a due blocchi: giochi sui core con la 3D V-Cache (auto, spento, escludi, includi, stato)
[group("neferos")]
neferos-x3d AZIONE="stato" APPID="":
    #!/usr/bin/bash
    set -euo pipefail
    regola=/run/systemd/user/app-steam-.scope.d/50-neferos-vcache.conf
    eccezioni="$HOME/.config/systemd/user"
    serve_id() {
        [[ "{{ APPID }}" =~ ^[0-9]+$ ]] || { echo "Serve il numero del gioco: e' nell'indirizzo della sua pagina su Steam." >&2; exit 2; }
    }
    case "{{ AZIONE }}" in
        auto)
            sudo rm -f /etc/neferos/vcache-spenta
            sudo systemctl restart neferos-vcache.service
            systemctl --user daemon-reload
            ;;
        spento)
            sudo mkdir -p /etc/neferos && sudo touch /etc/neferos/vcache-spenta
            sudo systemctl stop neferos-vcache.service
            sudo find /run/systemd/user -name 50-neferos-vcache.conf -delete
            systemctl --user daemon-reload
            ;;
        escludi)
            serve_id
            mkdir -p "$eccezioni/app-steam-app{{ APPID }}-.scope.d"
            printf '[Scope]\nAllowedCPUs=\n' >"$eccezioni/app-steam-app{{ APPID }}-.scope.d/60-neferos-tutti-i-core.conf"
            systemctl --user daemon-reload
            echo "Il gioco {{ APPID }} usera' tutti i core dal prossimo avvio."
            ;;
        includi)
            serve_id
            rm -f "$eccezioni/app-steam-app{{ APPID }}-.scope.d/60-neferos-tutti-i-core.conf"
            systemctl --user daemon-reload
            echo "Il gioco {{ APPID }} torna sui core con la V-Cache dal prossimo avvio."
            ;;
        stato) ;;
        *)
            echo "Uso: ujust neferos-x3d auto|spento|stato  oppure  ujust neferos-x3d escludi|includi NUMERO" >&2
            exit 2
            ;;
    esac
    neferos-game --info
    if [[ -f "$regola" ]]; then
        echo "Giochi di Steam, Heroic, Epic, Faugus, Lutris e XIVLauncher: automatico, core $(sed -n 's/^AllowedCPUs=//p' "$regola")"
    else
        echo "Giochi: nessun vincolo"
    fi
    while read -r f; do
        id=${f#*app-steam-app}
        echo "Eccezione: gioco ${id%%-*} su tutti i core"
    done < <(compgen -G "$eccezioni/app-steam-app*-.scope.d/60-neferos-tutti-i-core.conf" || true)

# Avvio della sessione: leggero (senza Steam e Portale di Bazzite) o completo
[group("neferos")]
neferos-avvio AZIONE="stato":
    #!/usr/bin/bash
    set -euo pipefail
    cartella="$HOME/.config/autostart"
    case "{{ AZIONE }}" in
        leggero)
            rm -f "$cartella/steam.desktop" "$cartella/bazzite-portal.desktop"
            ;;
        completo)
            mkdir -p "$cartella"
            cp /usr/share/neferos/autostart/*.desktop "$cartella/"
            ;;
        stato) ;;
        *)
            echo "Uso: ujust neferos-avvio leggero|completo|stato" >&2
            exit 2
            ;;
    esac
    for voce in steam bazzite-portal; do
        if [[ -f "$cartella/$voce.desktop" ]]; then
            echo "$voce: parte a ogni accesso"
        else
            echo "$voce: non parte da solo"
        fi
    done

# Riassunto del sistema da copiare quando qualcosa non va
[group("neferos")]
neferos-rapporto:
    #!/usr/bin/bash
    set -uo pipefail
    export LC_ALL=C.UTF-8
    titolo() { printf '\n== %s\n' "$1"; }
    titolo "Sistema"
    grep -E '^(PRETTY_NAME|VERSION|VARIANT_ID)=' /usr/lib/os-release
    uname -r
    rpm-ostree status --booted 2>/dev/null | sed -n '1,8p'
    titolo "Processore"
    lscpu | grep -E '^(Model name|CPU\(s\)|L3)'
    neferos-game --info
    systemctl show -P ActiveState neferos-vcache.service | sed 's/^/Servizio V-Cache: /'
    titolo "Memoria"
    free -h | sed -n '1,2p'
    titolo "Schede video"
    lspci -nnk | grep -A 3 -E 'VGA|3D controller|Display controller'
    titolo "Desktop"
    echo "Sessione: ${XDG_SESSION_TYPE:-sconosciuta}"
    rpm -q --qf 'KDE Plasma %{VERSION}\n' plasma-workspace
    echo "Tema globale: $(kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage)"
    echo "Automatico giorno/notte: $(kreadconfig6 --file kdeglobals --group KDE --key AutomaticLookAndFeel --default false)"
    echo "Bordi: $(kreadconfig6 --file kwinrc --group org.kde.kdecoration2 --key library)"
    rpm -q kvantum kwin
    titolo "Avvio sicuro"
    mokutil --sb-state 2>&1
    titolo "Servizi falliti"
    systemctl --failed --no-legend --plain
    systemctl --user --failed --no-legend --plain
    exit 0
