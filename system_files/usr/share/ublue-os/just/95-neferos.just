# vim: set ft=make :

alias neferos-look := neferos-aspetto
alias neferos-startup := neferos-avvio
alias neferos-report := neferos-rapporto

# Aspetto: notte o giorno, neferos o whitesur | Look: night or day, neferos or whitesur
[group("neferos")]
neferos-aspetto TEMA="notte" STILE="neferos":
    #!/usr/bin/bash
    set -euo pipefail
    source /usr/share/neferos/lingua.sh
    ora= stile="{{ STILE }}"
    case "{{ TEMA }}" in
        notte | night) ora=notte ;;
        giorno | day) ora=giorno ;;
    esac
    if [[ -z "$ora" || ! "${stile,,}" =~ ^(neferos|whitesur)$ ]]; then
        dico "Uso: ujust neferos-aspetto notte|giorno neferos|whitesur" "Usage: ujust neferos-look night|day neferos|whitesur" >&2
        exit 2
    fi
    dico "I pannelli attuali verranno sostituiti con barra in alto e dock." "Your current panels will be replaced with a top bar and a dock."
    read -rp "$(dico "Continuo? [s/N]" "Go on? [y/N]") " risposta
    [[ "${risposta,,}" == [sy]* ]] || exit 0
    # In un sistema bootc le date dei file non cambiano: KDE non si accorge delle app nuove
    # e nel dock comparirebbe un'icona col punto interrogativo.
    kbuildsycoca6 --noincremental &>/dev/null || true
    /usr/libexec/neferos-aggiorna-utente --forza
    /usr/libexec/neferos-tema "${stile,,}" "$ora"
    # Chi aveva la barra come su Windows riprende anche i pulsanti delle finestre e le icone del desktop
    python3 -c 'import sys; sys.path[:0] = ["/usr/share/neferos/portale", "/usr/share/neferos/gaming-center"]; import barra; barra.rimetti()' || true
    # Lo stesso tema un'altra volta, per rimettere barra e dock
    plasma-apply-lookandfeel --apply "$(<"${XDG_CONFIG_HOME:-$HOME/.config}/kdedefaults/package")" --resetLayout
    dico "Fatto. Esci e rientra nella sessione per completare il cambio." "Done. Log out and back in to complete the change."

# Macchine virtuali: on, off, stato | Virtual machines: on, off, status
[group("neferos")]
neferos-virt AZIONE="stato":
    #!/usr/bin/bash
    set -euo pipefail
    source /usr/share/neferos/lingua.sh
    case "{{ AZIONE }}" in
        on)
            sudo /usr/libexec/neferos-virt on "$USER"
            dico "Fatto. Le macchine virtuali si aprono dal Gestore macchine virtuali." "Done. You open virtual machines from the Virtual Machine Manager."
            ;;
        off)
            sudo /usr/libexec/neferos-virt off
            dico "Servizi spenti. Le macchine virtuali restano sul disco." "Services turned off. Your virtual machines stay on the disk."
            ;;
        stato | status)
            if [[ -e /dev/kvm ]]; then
                dico "KVM:       disponibile" "KVM:          available"
            else
                dico "KVM:       assente (attiva SVM o VT-x nel BIOS)" "KVM:          missing (turn on SVM or VT-x in the BIOS)"
            fi
            gruppi=$(find /sys/kernel/iommu_groups -mindepth 1 -maxdepth 1 2>/dev/null | wc -l)
            servizi=$(systemctl is-enabled virtqemud.socket 2>/dev/null || true)
            dico "IOMMU:     ${gruppi} gruppi (0 = spento: serve solo per dare una GPU a una VM)" "IOMMU:        ${gruppi} groups (0 = off: only needed to give a GPU to a VM)"
            dico "Servizi:   ${servizi}" "Services:     ${servizi}"
            if grep -qw libvirt <<<"$(id -nG "$USER")"; then
                dico "Permessi:  a posto" "Permissions:  all good"
            else
                dico "Permessi:  manca il gruppo libvirt (ujust neferos-virt on)" "Permissions:  the libvirt group is missing (ujust neferos-virt on)"
            fi
            ;;
        *)
            dico "Uso: ujust neferos-virt on|off|stato" "Usage: ujust neferos-virt on|off|status" >&2
            exit 2
            ;;
    esac

# Giochi sui core con la 3D V-Cache: auto, spento, stato | Games on the 3D V-Cache cores: auto, off, status
[group("neferos")]
neferos-x3d AZIONE="stato" APPID="":
    #!/usr/bin/bash
    set -euo pipefail
    source /usr/share/neferos/lingua.sh
    regola=/run/systemd/user/app-steam-.scope.d/50-neferos-vcache.conf
    eccezioni="$HOME/.config/systemd/user"
    serve_id() {
        [[ "{{ APPID }}" =~ ^[0-9]+$ ]] || { dico "Serve il numero del gioco: e' nell'indirizzo della sua pagina su Steam." "I need the game's number: it's in the address of its Steam page." >&2; exit 2; }
    }
    case "{{ AZIONE }}" in
        auto)
            sudo /usr/libexec/neferos-vcache --accendi
            systemctl --user daemon-reload
            ;;
        spento | off)
            sudo /usr/libexec/neferos-vcache --spegni
            systemctl --user daemon-reload
            ;;
        escludi | exclude)
            serve_id
            mkdir -p "$eccezioni/app-steam-app{{ APPID }}-.scope.d"
            printf '[Scope]\nAllowedCPUs=\n' >"$eccezioni/app-steam-app{{ APPID }}-.scope.d/60-neferos-tutti-i-core.conf"
            systemctl --user daemon-reload
            dico "Il gioco {{ APPID }} usera' tutti i core dal prossimo avvio." "Game {{ APPID }} will use all cores from its next start."
            ;;
        includi | include)
            serve_id
            rm -f "$eccezioni/app-steam-app{{ APPID }}-.scope.d/60-neferos-tutti-i-core.conf"
            systemctl --user daemon-reload
            dico "Il gioco {{ APPID }} torna sui core con la V-Cache dal prossimo avvio." "Game {{ APPID }} goes back to the V-Cache cores from its next start."
            ;;
        stato | status) ;;
        *)
            dico "Uso: ujust neferos-x3d auto|spento|stato  oppure  ujust neferos-x3d escludi|includi NUMERO" "Usage: ujust neferos-x3d auto|off|status  or  ujust neferos-x3d exclude|include NUMBER" >&2
            exit 2
            ;;
    esac
    neferos-game --info
    if [[ -f "$regola" ]]; then
        core=$(sed -n 's/^AllowedCPUs=//p' "$regola")
        dico "Giochi di Steam, Heroic, Epic, Faugus, Lutris e XIVLauncher: automatico, core $core" "Games from Steam, Heroic, Epic, Faugus, Lutris and XIVLauncher: automatic, cores $core"
    else
        dico "Giochi: nessun vincolo" "Games: no limits"
    fi
    while read -r f; do
        id=${f#*app-steam-app}
        dico "Eccezione: gioco ${id%%-*} su tutti i core" "Exception: game ${id%%-*} on all cores"
    done < <(compgen -G "$eccezioni/app-steam-app*-.scope.d/60-neferos-tutti-i-core.conf" || true)

# Steam e Portale di Bazzite all'accesso: leggero, completo | Steam and Bazzite's Portal at login: light, full
[group("neferos")]
neferos-avvio AZIONE="stato":
    #!/usr/bin/bash
    set -euo pipefail
    source /usr/share/neferos/lingua.sh
    cartella="$HOME/.config/autostart"
    case "{{ AZIONE }}" in
        leggero | light)
            rm -f "$cartella/steam.desktop" "$cartella/bazzite-portal.desktop"
            ;;
        completo | full)
            mkdir -p "$cartella"
            cp /usr/share/neferos/autostart/*.desktop "$cartella/"
            ;;
        stato | status) ;;
        *)
            dico "Uso: ujust neferos-avvio leggero|completo|stato" "Usage: ujust neferos-startup light|full|status" >&2
            exit 2
            ;;
    esac
    for voce in steam bazzite-portal; do
        if [[ -f "$cartella/$voce.desktop" ]]; then
            dico "$voce: parte a ogni accesso" "$voce: starts at every login"
        else
            dico "$voce: non parte da solo" "$voce: doesn't start on its own"
        fi
    done

# Riassunto del PC, da copiare se qualcosa non va | PC summary, to copy if something's wrong
[group("neferos")]
neferos-rapporto:
    #!/usr/bin/bash
    set -uo pipefail
    source /usr/share/neferos/lingua.sh
    export LC_ALL=C.UTF-8
    titolo() { printf '\n== %s\n' "$1"; }
    titolo "$(dico Sistema System)"
    grep -E '^(PRETTY_NAME|VERSION|VARIANT_ID)=' /usr/lib/os-release
    uname -r
    rpm-ostree status --booted 2>/dev/null | sed -n '1,8p'
    titolo "$(dico Processore Processor)"
    lscpu | grep -E '^(Model name|CPU\(s\)|L3)'
    LANGUAGE="$lingua" neferos-game --info
    systemctl show -P ActiveState neferos-vcache.service | sed "s/^/$(dico "Servizio V-Cache:" "V-Cache service:") /"
    titolo "$(dico Memoria Memory)"
    free -h | sed -n '1,2p'
    titolo "$(dico "Schede video" "Graphics cards")"
    lspci -nnk | grep -A 3 -E 'VGA|3D controller|Display controller'
    titolo "Desktop"
    echo "$(dico Sessione: Session:) ${XDG_SESSION_TYPE:-?}"
    rpm -q --qf 'KDE Plasma %{VERSION}\n' plasma-workspace
    echo "$(dico "Tema globale:" "Global theme:") $(kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage)"
    echo "$(dico "Automatico giorno/notte:" "Automatic day/night:") $(kreadconfig6 --file kdeglobals --group KDE --key AutomaticLookAndFeel --default false)"
    echo "$(dico Bordi: Borders:) $(kreadconfig6 --file kwinrc --group org.kde.kdecoration2 --key library)"
    rpm -q kvantum kwin
    titolo "Secure Boot"
    mokutil --sb-state 2>&1
    titolo "$(dico "Servizi falliti" "Failed services")"
    systemctl --failed --no-legend --plain
    systemctl --user --failed --no-legend --plain
    exit 0
