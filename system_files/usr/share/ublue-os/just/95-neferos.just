# vim: set ft=make :

# Applica l'aspetto NeferOS a un utente che esisteva gia' (ricrea i pannelli)
[group("neferos")]
neferos-aspetto:
    #!/usr/bin/bash
    set -euo pipefail
    echo "I pannelli attuali verranno sostituiti con barra in alto e dock."
    read -rp "Continuo? [s/N] " risposta
    [[ "${risposta,,}" == "s" ]] || exit 0
    # In un sistema bootc le date dei file non cambiano: KDE non si accorge delle app nuove
    # e nel dock comparirebbe un'icona col punto interrogativo.
    kbuildsycoca6 --noincremental &>/dev/null || true
    plasma-apply-lookandfeel --apply org.neferos.desktop --resetLayout
    echo "Fatto. Esci e rientra nella sessione per completare il cambio."

# Macchine virtuali: on, off o stato
[group("neferos")]
neferos-virt AZIONE="stato":
    #!/usr/bin/bash
    set -euo pipefail
    # Messaggi in inglese: in italiano i controlli sul testo di virsh non troverebbero nulla
    export LC_ALL=C
    case "{{ AZIONE }}" in
        on)
            # Nei sistemi bootc i gruppi di sistema stanno in /usr/lib/group: usermod vuole la riga in /etc/group
            if ! grep -q '^libvirt:' /etc/group; then
                getent group libvirt | sudo tee -a /etc/group >/dev/null
            fi
            sudo usermod -aG libvirt "$USER"
            sudo restorecon -R /var/lib/libvirt /var/log/libvirt
            sudo systemctl enable --now libvirtd.service
            if ! grep -qE '^Active: +yes' <<<"$(sudo virsh net-info default 2>/dev/null)"; then
                sudo virsh net-start default
            fi
            sudo virsh net-autostart default
            echo "Fatto. Esci e rientra nella sessione, poi apri Virtual Machine Manager."
            ;;
        off)
            sudo systemctl disable --now libvirtd.service libvirtd.socket libvirtd-ro.socket libvirtd-admin.socket
            echo "Servizio spento. Le macchine virtuali restano sul disco."
            ;;
        stato)
            if [[ -e /dev/kvm ]]; then
                echo "KVM:       disponibile"
            else
                echo "KVM:       assente (attiva SVM o VT-x nel BIOS)"
            fi
            gruppi=$(find /sys/kernel/iommu_groups -mindepth 1 -maxdepth 1 2>/dev/null | wc -l)
            echo "IOMMU:     ${gruppi} gruppi (0 = spento: serve solo per dare una GPU a una VM)"
            echo "libvirtd:  $(systemctl is-active libvirtd.service || true)"
            if grep -qw libvirt <<<"$(id -nG)"; then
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

# Ryzen X3D a due CCD: quali core preferire (cache, frequency o stato). Torna al valore iniziale al riavvio
[group("neferos")]
neferos-x3d AZIONE="stato":
    #!/usr/bin/bash
    set -euo pipefail
    file=$(compgen -G '/sys/bus/platform/drivers/amd_x3d_vcache/*/amd_x3d_mode' | head -n 1 || true)
    if [[ -z "$file" ]]; then
        echo "Driver amd_x3d_vcache non attivo: CPU diversa, oppure nel BIOS 'CPPC Dynamic Preferred Cores' non e' su Driver."
        exit 0
    fi
    case "{{ AZIONE }}" in
        cache | frequency)
            echo "{{ AZIONE }}" | sudo tee "$file" >/dev/null
            echo "Preferenza attuale: $(cat "$file")"
            ;;
        stato)
            echo "Preferenza attuale: $(cat "$file")"
            ;;
        *)
            echo "Uso: ujust neferos-x3d cache|frequency|stato" >&2
            exit 2
            ;;
    esac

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
    titolo "Memoria"
    free -h | sed -n '1,2p'
    titolo "Schede video"
    lspci -nnk | grep -A 3 -E 'VGA|3D controller|Display controller'
    titolo "Desktop"
    echo "Sessione: ${XDG_SESSION_TYPE:-sconosciuta}"
    plasmashell --version 2>/dev/null
    echo "Tema globale: $(kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage)"
    echo "Bordi: $(kreadconfig6 --file kwinrc --group org.kde.kdecoration2 --key library)"
    rpm -q kvantum plasma-workspace kwin
    titolo "Avvio sicuro"
    mokutil --sb-state 2>&1
    titolo "Servizi falliti"
    systemctl --failed --no-legend --plain
    systemctl --user --failed --no-legend --plain
    exit 0
