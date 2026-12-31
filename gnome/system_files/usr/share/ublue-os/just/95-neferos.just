# vim: set ft=make :
# Qui i comandi che riguardano GNOME. Gli altri (macchine virtuali, V-Cache, avvio) sono gli stessi della
# versione KDE e li aggiunge la build.

alias neferos-look := neferos-aspetto
alias neferos-startup := neferos-avvio
alias neferos-report := neferos-rapporto

# Aspetto: notte, giorno o iniziale, neferos o whitesur | Look: night, day or initial, neferos or whitesur
[group("neferos")]
neferos-aspetto TEMA="notte" STILE="neferos":
    #!/usr/bin/bash
    set -euo pipefail
    source /usr/share/neferos/lingua.sh
    stile="{{ STILE }}"
    case "{{ TEMA }}:${stile,,}" in
        notte:neferos | night:neferos) schema=prefer-dark tema=NeferOS-Notte ;;
        giorno:neferos | day:neferos) schema=default tema=NeferOS-Giorno ;;
        notte:whitesur | night:whitesur) schema=prefer-dark tema=WhiteSur-Scuro ;;
        giorno:whitesur | day:whitesur) schema=default tema=WhiteSur-Chiaro ;;
        iniziale:* | initial:*)
            dico "Barra, dock, icone, caratteri, colori, sfondo e profilo del terminale tornano quelli di NeferOS." \
                "Bar, dock, icons, fonts, colors, wallpaper and terminal profile go back to the NeferOS ones."
            read -rp "$(dico "Continuo? [s/N]" "Go on? [y/N]") " risposta
            [[ "${risposta,,}" == [sy]* ]] || exit 0
            while read -r nome chiave; do
                gsettings reset "$nome" "$chiave"
            done < <(awk -F= '/^\[/ { gsub(/[][]/, ""); nome = $0 } /^[a-z]/ { print nome, $1 }' \
                /usr/share/glib-2.0/schemas/zz1-neferos*.gschema.override)
            gsettings reset org.gnome.shell disabled-extensions
            dconf reset -f /org/gnome/shell/extensions/Logo-menu/
            dconf reset /org/gnome/Ptyxis/default-profile-uuid
            dconf reset /org/gnome/Ptyxis/profile-uuids
            schema=prefer-dark tema=NeferOS-Notte
            ;;
        *)
            dico "Uso: ujust neferos-aspetto notte|giorno|iniziale neferos|whitesur" "Usage: ujust neferos-look night|day|initial neferos|whitesur" >&2
            exit 2
            ;;
    esac
    gsettings set org.gnome.desktop.interface gtk-theme "$tema"
    gsettings set org.gnome.desktop.interface color-scheme "$schema"
    /usr/libexec/neferos-aggiorna-utente --subito
    /usr/libexec/neferos-aggiorna-utente --forza
    dico "Fatto. Le app gia' aperte cambiano del tutto quando le riapri." "Done. Apps that are already open change completely when you reopen them."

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
    rpm -q --qf '%{NAME} %{VERSION}\n' gnome-shell mutter gnome-shell-extension-dash-to-dock
    for chiave in color-scheme accent-color gtk-theme icon-theme; do
        echo "$chiave: $(gsettings get org.gnome.desktop.interface "$chiave")"
    done
    # Risoluzione, scala, HDR e frequenza di ogni schermo
    gdctl show 2>/dev/null
    dico Estensioni: Extensions:
    for nome in $(gnome-extensions list --enabled 2>/dev/null); do
        echo "  $nome: $(gnome-extensions info "$nome" 2>/dev/null | sed -n 's/^ *\(State\|Stato\): *//p')"
    done
    journalctl --user -b --no-pager -o cat -t gnome-shell 2>/dev/null | grep -c 'JS ERROR' | sed "s/^/$(dico "Errori di GNOME Shell in questa accensione:" "GNOME Shell errors in this session:") /"
    titolo "Secure Boot"
    mokutil --sb-state 2>&1
    titolo "$(dico "Servizi falliti" "Failed services")"
    systemctl --failed --no-legend --plain
    systemctl --user --failed --no-legend --plain
    exit 0
