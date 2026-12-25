# vim: set ft=make :
# Qui i comandi che riguardano GNOME. Gli altri (macchine virtuali, V-Cache, avvio) sono gli stessi della
# versione KDE e li aggiunge la build.

# Aspetto NeferOS: notte, giorno, oppure tutto com'era all'inizio (barra e dock compresi)
[group("neferos")]
neferos-aspetto TEMA="notte":
    #!/usr/bin/bash
    set -euo pipefail
    case "{{ TEMA }}" in
        notte) schema=prefer-dark ;;
        giorno) schema=default ;;
        iniziale)
            echo "Barra, dock, icone, caratteri, colori, sfondo e profilo del terminale tornano quelli di NeferOS."
            read -rp "Continuo? [s/N] " risposta
            [[ "${risposta,,}" == "s" ]] || exit 0
            while read -r nome chiave; do
                gsettings reset "$nome" "$chiave"
            done < <(awk -F= '/^\[/ { gsub(/[][]/, ""); nome = $0 } /^[a-z]/ { print nome, $1 }' \
                /usr/share/glib-2.0/schemas/zz1-neferos*.gschema.override)
            gsettings reset org.gnome.shell disabled-extensions
            dconf reset -f /org/gnome/shell/extensions/Logo-menu/
            dconf reset /org/gnome/Ptyxis/default-profile-uuid
            dconf reset /org/gnome/Ptyxis/profile-uuids
            schema=prefer-dark
            ;;
        *)
            echo "Uso: ujust neferos-aspetto notte|giorno|iniziale" >&2
            exit 2
            ;;
    esac
    gsettings set org.gnome.desktop.interface color-scheme "$schema"
    /usr/libexec/neferos-aggiorna-utente --forza
    echo "Fatto. Le app gia' aperte cambiano del tutto quando le riapri."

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
    rpm -q --qf '%{NAME} %{VERSION}\n' gnome-shell mutter gnome-shell-extension-dash-to-dock
    for chiave in color-scheme accent-color gtk-theme icon-theme; do
        echo "$chiave: $(gsettings get org.gnome.desktop.interface "$chiave")"
    done
    # Risoluzione, scala, HDR e frequenza di ogni schermo
    gdctl show 2>/dev/null
    echo "Estensioni:"
    for nome in $(gnome-extensions list --enabled 2>/dev/null); do
        echo "  $nome: $(gnome-extensions info "$nome" 2>/dev/null | sed -n 's/^ *\(State\|Stato\): *//p')"
    done
    journalctl --user -b --no-pager -o cat -t gnome-shell 2>/dev/null | grep -c 'JS ERROR' | sed 's/^/Errori di GNOME Shell in questa accensione: /'
    titolo "Avvio sicuro"
    mokutil --sb-state 2>&1
    titolo "Servizi falliti"
    systemctl --failed --no-legend --plain
    systemctl --user --failed --no-legend --plain
    exit 0
