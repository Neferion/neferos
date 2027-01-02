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
        notte:neferos | night:neferos | notte:whitesur | night:whitesur) ora=notte ;;
        giorno:neferos | day:neferos | giorno:whitesur | day:whitesur) ora=giorno ;;
        iniziale:* | initial:*)
            dico "Barra, dock, icone, caratteri, colori, sfondo e profilo del terminale tornano quelli di NeferOS." \
                "Bar, dock, icons, fonts, colors, wallpaper and terminal profile go back to the NeferOS ones."
            read -rp "$(dico "Continuo? [s/N]" "Go on? [y/N]") " risposta
            [[ "${risposta,,}" == [sy]* ]] || exit 0
            # Un gruppo alla volta e l'aspetto per ultimo: cambiate una per una mentre GNOME Shell si ridisegna, lo possono bloccare
            python3 -B - <<'FINE'
    import configparser, glob
    from gi.repository import Gio
    nostre = configparser.RawConfigParser()
    nostre.optionxform = str
    nostre.read(glob.glob("/usr/share/glib-2.0/schemas/zz1-neferos*.gschema.override"))
    for nome in sorted(nostre.sections(), key=lambda n: n.endswith(".interface")):
        gruppo = Gio.Settings.new(nome)
        gruppo.delay()
        for chiave in nostre[nome]:
            gruppo.reset(chiave)
        gruppo.apply()
    Gio.Settings.sync()
    FINE
            gsettings reset org.gnome.shell disabled-extensions
            dconf reset -f /org/gnome/shell/extensions/Logo-menu/
            dconf reset /org/gnome/Ptyxis/default-profile-uuid
            dconf reset /org/gnome/Ptyxis/profile-uuids
            ora=notte stile=neferos
            ;;
        *)
            dico "Uso: ujust neferos-aspetto notte|giorno|iniziale neferos|whitesur" "Usage: ujust neferos-look night|day|initial neferos|whitesur" >&2
            exit 2
            ;;
    esac
    # Come il Portale: vedi metti_tema in pc.py
    PYTHONPATH=/usr/share/neferos/portale:/usr/share/neferos/gaming-center python3 -B -c \
        'import sys, pc; pc.metti_tema(*sys.argv[1:])' "${stile,,}" "$ora"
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
    gdctl show 2>/dev/null | grep -v 'Serial:'  # il rapporto finisce su GitHub: il numero di serie dello schermo non serve a nessuno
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
