#!/usr/bin/env bash
# Controlli finali della NeferOS GNOME. Meglio una build rossa su GitHub che un desktop rotto sul tuo PC.
set -euo pipefail
source /ctx/verifica-comune.sh

estensioni=/usr/share/gnome-shell/extensions

# Ogni valore scritto da noi deve essere quello che trova chi accende per la prima volta. Se GNOME toglie una
# chiave o un'altra impostazione passa davanti, glib avvisa in mezzo a cento righe e va avanti: qui ci si ferma.
impostazioni() {
    python3 -I - <<'PY'
import glob, sys
import gi
from gi.repository import Gio, GLib
fonte, problemi = Gio.SettingsSchemaSource.get_default(), []
for file in sorted(glob.glob("/usr/share/glib-2.0/schemas/zz1-neferos*.gschema.override")):
    schema = None
    for riga in open(file, encoding="utf-8"):
        riga = riga.strip()
        if riga.startswith("["):
            schema = fonte.lookup(riga.strip("[]"), True)
            if not schema:
                problemi.append(f"manca {riga}")
        elif schema and "=" in riga and not riga.startswith("#"):
            nome, _, valore = riga.partition("=")
            if not schema.has_key(nome):
                problemi.append(f"manca {schema.get_id()} {nome}")
                continue
            chiave = schema.get_key(nome)
            if not chiave.get_default_value().equal(GLib.Variant.parse(chiave.get_value_type(), valore, None, None)):
                problemi.append(f"{schema.get_id()} {nome} vale {chiave.get_default_value().print_(False)}")
print(*problemi, sep="\n")
sys.exit(bool(problemi))
PY
}
impostazioni || errori=$((errori + 1))
controlla "impostazioni di partenza" impostazioni
# Le impostazioni delle estensioni senza schema e del terminale stanno in dconf
legge() { [[ "$(HOME=/nessuna DBUS_SESSION_BUS_ADDRESS=disabled: dconf read "$1")" == "$2" ]]; }
controlla "logo nella barra" legge /org/gnome/shell/extensions/Logo-menu/custom-icon-path "'/usr/share/icons/hicolor/scalable/apps/neferos-symbolic.svg'"
controlla "terminale: colori" legge /org/gnome/Ptyxis/Profiles/6e656665726f73000000000000000001/palette "'NeferOS'"
for tavolozza in NeferOS WhiteSur; do
    controlla "terminale: tavolozza ${tavolozza}" bash -c "[[ \$(grep -cE '^(Color[0-9]+|Background|Foreground)=#[0-9a-f]{6}\$' /usr/share/neferos/terminale/${tavolozza}.palette) == 36 ]]"
done
for cartella in Games GamingUtilities Containers; do
    nome=$(HOME=/nessuna DBUS_SESSION_BUS_ADDRESS=disabled: dconf read "/org/gnome/desktop/app-folders/folders/${cartella}/name")
    controlla "griglia: nome del gruppo ${cartella}" grep -q '^Name\[it\]=' "/usr/share/desktop-directories/${nome//\'/}"
done

# Le app fissate nel dock devono esistere. Firefox arriva dopo, come Flatpak.
while read -r app; do
    avvisa "app nel dock: ${app}" test -f "/usr/share/applications/${app}"
done < <(GSETTINGS_BACKEND=memory gsettings get org.gnome.shell favorite-apps | grep -oE "[A-Za-z0-9._-]+\.desktop" | grep -v firefox)

for tema in NeferOS-Notte NeferOS-Giorno WhiteSur-Scuro WhiteSur-Chiaro; do
    controlla "app GTK 3: tema ${tema}" grep -q '^@define-color window_bg_color' "/usr/share/themes/${tema}/gtk-3.0/gtk.css"
    controlla "app GTK 3: immagini del tema ${tema}" bash -c "
        cd /usr/share/themes/${tema}/gtk-3.0 &&
        grep -oE 'url\\([^)]+\\)' gtk.css | tr -d \"\\\"'\" | sed 's/^url(//; s/)\$//' | grep -v '^resource' | sort -u | xargs ls"
done
for tema in NeferOS-Notte WhiteSur-Scuro; do
    controlla "app GTK 3: tema ${tema} anche per Dischi" test -s "/usr/share/themes/${tema}/gtk-3.0/gtk-dark.css"
done
controlla "app GTK 3 da Flathub: i temi si trovano" bash -c '
    systemd-tmpfiles --dry-run --create neferos-temi-flatpak.conf >/dev/null &&
    while read -r _ _ _ _ _ _ tema; do test -s "${tema}/gtk.css" || exit 1; done < <(grep "^L+" /usr/lib/tmpfiles.d/neferos-temi-flatpak.conf)'
for foglio in {neferos,whitesur}-{notte,giorno}{,-oro}; do
    controlla "scrivania: colori ${foglio}" grep -q '#uiGroup #panel' "${estensioni}/neferos@neferion/${foglio}.css"
done
controlla "sfondi nelle Impostazioni" python3 -I -c "
import os, xml.dom.minidom as x
f = [n.firstChild.data for t in ('filename', 'filename-dark') for n in x.parse('/usr/share/gnome-background-properties/neferos.xml').getElementsByTagName(t)]
assert len(f) == 5 and all(map(os.path.getsize, f))"
controlla "scritta nella schermata di accesso" test -s /usr/share/neferos/accesso.svg
controlla "logo in Impostazioni > Sistema > Informazioni" bash -c 'cd /usr/share && cmp neferos/informazioni-giorno.png pixmaps/fedora_logo_med.png && cmp neferos/informazioni-notte.png pixmaps/fedora_whitelogo_med.png'
controlla "impostazioni di partenza rifatte a ogni avvio" systemctl is-enabled neferos-dconf.service

for licenza in WhiteSur-icon-theme/COPYING WhiteSur-cursors/LICENSE; do
    controlla "licenza di ${licenza%%/*}" grep -q 'GNU GENERAL PUBLIC LICENSE' "/usr/share/licenses/${licenza}"
done

controlla "allineamento degli utenti: impronta" grep -qE '^[0-9a-f]{16}$' /usr/share/neferos/impronta
controlla "allineamento degli utenti: servizio" systemctl --global is-enabled neferos-aggiorna-utente.service
# Prova vera su una cartella vuota. Il bus della sessione c'e' ma non risponde, com'e' davvero a quell'ora: chi lo
# aspetta blocca l'accesso. Poi si sceglie un altro colore in risalto, e si prova con un gtk.css scritto a mano.
allinea() {
    local casa esito=0 muto volte n
    casa=$(mktemp -d)
    python3 -I -c "
import socket, time
s = socket.socket(socket.AF_UNIX); s.bind('${casa}/bus'); s.listen(9); time.sleep(60)" &
    muto=$!
    until [[ -S "${casa}/bus" ]]; do sleep 0.1; done
    fai() {
        env -u XDG_CONFIG_HOME -u XDG_DATA_HOME -u XDG_STATE_HOME HOME="${casa}" DBUS_SESSION_BUS_ADDRESS="unix:path=${casa}/bus" \
            timeout 5 /usr/libexec/neferos-aggiorna-utente "$@"
    }
    fai || esito=1
    [[ "$(<"${casa}/.config/gtk-4.0/gtk.css")" == *neferos-oro.css* ]] || esito=2
    test -s "${casa}/.local/share/org.gnome.Ptyxis/palettes/NeferOS.palette" || esito=3
    printf '[org/gnome/desktop/interface]\naccent-color="red"\n' >"${casa}/scelta"
    mkdir -p "${casa}/scelte" "${casa}/.config/dconf" && mv "${casa}/scelta" "${casa}/scelte/"
    dconf compile "${casa}/.config/dconf/user" "${casa}/scelte" || esito=4
    fai || esito=5
    [[ "$(<"${casa}/.config/gtk-4.0/gtk.css")" != *neferos-oro.css* ]] || esito=6
    # L'altro stile: colori suoi, e il blu solo a chi lo ha come colore in risalto
    stile_gnome() {
        printf '[org/gnome/desktop/interface]\ngtk-theme="%s"\naccent-color="%s"\n' "$1" "$2" >"${casa}/scelte/scelta"
        dconf compile "${casa}/.config/dconf/user" "${casa}/scelte" || esito=15
        fai || esito=16
        cmp -s "/usr/share/neferos/gtk/$3-colori.css" "${casa}/.config/gtk-4.0/neferos-colori.css" || esito=17
        [[ "$(grep -c neferos-oro.css "${casa}/.config/gtk-4.0/gtk.css")" == "$4" ]] || esito=18
    }
    stile_gnome WhiteSur-Chiaro blue whitesur 1
    stile_gnome WhiteSur-Scuro yellow whitesur 0
    stile_gnome NeferOS-Notte yellow neferos 1
    stile_gnome NeferOS-Notte red neferos 0
    echo "/* mio */" >"${casa}/.config/gtk-4.0/gtk.css"
    fai --forza || esito=7
    [[ "$(<"${casa}/.config/gtk-4.0/gtk.css")" == "/* mio */" ]] || esito=8
    # Lo stesso con un file fatto di soli "@import", e con uno collegato da un'altra cartella. Quello di KDE invece si aggiorna
    local css=${casa}/.config/gtk-4.0/gtk.css
    echo "@import 'personale.css';" >"${css}"
    fai --forza || esito=19
    [[ "$(<"${css}")" == "@import 'personale.css';" ]] || esito=20
    echo "@import 'colors.css';" >"${casa}/miei.css"
    ln -sf "${casa}/miei.css" "${css}"
    fai --forza || esito=21
    [[ -L "${css}" && "$(<"${casa}/miei.css")" == "@import 'colors.css';" ]] || esito=22
    rm "${css}"
    echo "@import 'colors.css';" >"${css}"
    fai --forza || esito=23
    grep -q neferos-colori "${css}" || esito=24
    # Se un pezzo non si riesce a scrivere si riprova agli accessi dopo, tre volte al massimo
    for volte in 2 3; do
        rm -r "${casa}/.config/gtk-4.0" "${casa}/.local/state/neferos/impronta"
        : >"${casa}/.config/gtk-4.0"
        for ((n = 0; n < volte; n++)); do fai 2>/dev/null || esito=25; done
        rm "${casa}/.config/gtk-4.0"
        fai || esito=26
        [[ "${volte}" == 3 || -s "${css}" ]] || esito=27
        [[ "${volte}" == 2 || ! -e "${css}" ]] || esito=28
        mkdir -p "${casa}/.config/gtk-4.0"
    done
    # Chi arriva da Bazzite: ha toccato un'estensione e il dock, e ha aperto il terminale. Al secondo accesso, se nel
    # frattempo ha tolto le nostre, si rispetta la sua scelta.
    local vecchie="'hotedge@jonathan.jdoda.ca', 'caffeine@patapon.info'" nostre="'neferos@neferion', 'dash-to-dock@micxgx.gmail.com'"
    arriva() {
        printf '[org/gnome/shell]\nenabled-extensions=[%s]\nfavorite-apps=["steam.desktop", "net.lutris.Lutris.desktop"]\n' "$1" >"${casa}/scelte/scelta"
        printf '[org/gnome/Ptyxis]\ndefault-profile-uuid="%s"\nprofile-uuids=["%s"]\n' abc123 abc123 >>"${casa}/scelte/scelta"
        dconf compile "${casa}/.config/dconf/user" "${casa}/scelte" || esito=9
        fai || esito=10
    }
    ha() { grep -qF "$1" <<<"$(HOME="${casa}" DBUS_SESSION_BUS_ADDRESS=disabled: dconf dump /)" || esito=$2; }
    rm -r "${casa}/.local/state"
    arriva "${vecchie}"
    ha "enabled-extensions=[${nostre}, 'caffeine@patapon.info']" 11
    ha "favorite-apps=['steam.desktop', 'org.neferos.GamingCenter.desktop', 'net.lutris.Lutris.desktop']" 12
    ha "default-profile-uuid='6e656665726f73000000000000000001'" 13
    arriva "${vecchie}"
    ha "enabled-extensions=[${vecchie}]" 14
    kill "${muto}"
    rm -r "${casa}"
    ((esito == 0)) || echo "allineamento: punto ${esito}" >&2
    return "${esito}"
}
allineati=true
allinea || allineati=false
controlla "allineamento degli utenti: prova" "${allineati}"

# Il Gaming Center e' quello della versione KDE: qui si provano le parti che su GNOME cambiano, con un programma finto
apre_i_programmi() {
    local casa esito=0
    casa=$(mktemp -d)
    mkdir -p "${casa}/applications"
    # shellcheck disable=SC2016
    printf '#!/usr/bin/bash\necho "$1 $XDG_ACTIVATION_TOKEN" >"%s/aperto"\n' "${casa}" >"${casa}/finto"
    chmod 0755 "${casa}/finto"
    printf '[Desktop Entry]\nType=Application\nName=Finto\nExec=%s %%u\n' "${casa}/finto" >"${casa}/applications/finto.desktop"
    XDG_DATA_HOME="${casa}" HOME="${casa}" python3 -I -c "
import os, sys, time; sys.path.insert(0, '/usr/share/neferos/gaming-center')
import gnome, sistema
icone = sistema.DATI / 'icons/hicolor'
icone.mkdir(parents=True)
os.utime(icone, (0, 0))
sistema.installa(None, type('Finta', (), {'tipo': 'nessuno'}))
assert icone.stat().st_mtime, 'le icone nuove non si vedrebbero nel dock'
sistema._apri('finto', 'steam://prova', 'gettone-1')
try:
    sistema._apri('questo-non-esiste')
except sistema.Problema:
    pass
else:
    raise SystemExit('un programma che manca deve dirlo')
time.sleep(1)" || esito=1
    [[ "$(cat "${casa}/aperto")" == "steam://prova gettone-1" ]] || esito=2
    rm -r "${casa}"
    return "${esito}"
}
controlla "Gaming Center: apre i programmi e aggiorna le icone" apre_i_programmi

controlla "Gestione attività: voce nel menu" desktop-file-validate /usr/share/applications/org.neferos.Attivita.desktop
controlla "Gestione attività: icona" test -s /usr/share/icons/hicolor/256x256/apps/org.neferos.Attivita.png
# Un flatpak finto scrive che cosa gli viene chiesto: senza Mission Center la installa e poi la apre, con le
# preferenze di chi arriva da Windows; chi ha gia' le sue se le tiene
attivita() {
    local prova esito=0 preferenze app=io.missioncenter.MissionCenter
    prova=$(mktemp -d)
    preferenze="${prova}/.var/app/${app}/config/glib-2.0/settings/keyfile"
    mkdir "${prova}/bin"
    printf '#!/usr/bin/bash\necho "$*" >>"%s/chiesto"\n' "${prova}" | tee "${prova}/bin/flatpak" >"${prova}/bin/notify-send"
    chmod 0755 "${prova}"/bin/*
    apre() { env -u XDG_DATA_HOME HOME="${prova}" XDG_RUNTIME_DIR="${prova}" PATH="${prova}/bin:${PATH}" /usr/libexec/neferos-attivita; }
    apre || esito=1
    grep -q "^install .*${app}$" "${prova}/chiesto" && grep -qx "run ${app}" "${prova}/chiesto" || esito=2
    grep -qx "window-selected-page='apps-page'" "${preferenze}" || esito=3
    rm "${prova}/chiesto"
    mkdir -p "${prova}/.local/share/flatpak/app/${app}/current"
    echo "le mie" >"${preferenze}"
    apre || esito=4
    [[ "$(<"${prova}/chiesto")" == "run ${app}" && "$(<"${preferenze}")" == "le mie" ]] || esito=5
    rm -r "${prova}"
    return "${esito}"
}
controlla "Gestione attività: apre la finestra giusta" attivita
# E' la scorciatoia di Bazzite, e resta sua
controlla "Gestione attività: Ctrl+Maiusc+Esc c'è già" legge /org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom2/binding "'<Control><Shift>Escape'"

saluto() {
    local testo casa
    casa=$(mktemp -d)
    printf '[org/gnome/desktop/interface]\ncolor-scheme="%s"\n' "$1" >"${casa}/scelta"
    mkdir -p "${casa}/scelte" "${casa}/.config/dconf" && mv "${casa}/scelta" "${casa}/scelte/"
    dconf compile "${casa}/.config/dconf/user" "${casa}/scelte"
    testo=$(env -u XDG_CONFIG_HOME HOME="${casa}" LANGUAGE="$4" DBUS_SESSION_BUS_ADDRESS=disabled: /usr/libexec/neferos-info --pipe false 2>&1) || return 1
    rm -r "${casa}"
    grep -qF "$3" <<<"${testo}" && grep -q 'm@' <<<"${testo}" && grep -qF "$2" <<<"${testo}" &&
        grep -q 'GNOME [0-9]' <<<"${testo}" && ! grep -qi 'error' <<<"${testo}"
}
controlla "logo e dati nel terminale, notte" saluto prefer-dark '38;2;240;180;85' "NeferOS ${versione}, base Bazzite" it
controlla "logo e dati nel terminale, giorno" saluto prefer-light '38;2;150;88;16' "NeferOS ${versione}, base Bazzite" it
controlla "logo e dati nel terminale, in inglese" saluto prefer-dark '38;2;240;180;85' "NeferOS ${versione}, based on Bazzite" en
for ricetta in aspetto virt x3d avvio; do
    controlla "comando ujust neferos-${ricetta}" just --unstable --justfile /usr/share/ublue-os/justfile --show "neferos-${ricetta}"
done

# La prova piu' importante: GNOME Shell si accende davvero, su uno schermo finto, con le estensioni e l'aspetto
bash /ctx/gnome/prova-scrivania.sh || errori=$((errori + 1))

tira_le_somme
