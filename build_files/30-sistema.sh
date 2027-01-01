#!/usr/bin/env bash
# Comandi nostri, avvio piu' leggero e nome del sistema. Uguale per KDE e per GNOME.
set -euo pipefail

chmod 0755 /usr/bin/{neferos-game,neferos-gaming-center,neferos-portale,gamemoderun} /usr/libexec/neferos-*
systemctl enable neferos-vcache.service neferos-accensione.service neferos-etichette.service

# Il profilo Prestazioni passa dal nostro, che e' il suo con un tetto a quello che aspetta di andare sul disco: vedi 75-neferos.conf
sed -i 's/^performance=throughput-performance-bazzite$/performance=throughput-performance-neferos/' /etc/tuned/ppd.conf

# Bazzite ha il correttore ortografico solo per l'inglese: chi scriveva in italiano vedeva sottolineata ogni parola
bash /ctx/riprova.sh dnf5 install -y --setopt=install_weak_deps=False hunspell-it

# Gaming Center e Portale: si compilano adesso, perche' nel sistema acceso /usr non si puo' scrivere.
# Python di solito controlla la data dei file, e qui e' sempre la stessa: gli si dice di non guardarla.
python3 -m compileall -q --invalidation-mode unchecked-hash /usr/share/neferos/gaming-center /usr/share/neferos/portale

echo 'import "/usr/share/ublue-os/just/95-neferos.just"' >>/usr/share/ublue-os/justfile

# Nei nuovi utenti Steam e il Portale di Bazzite non partono piu' da soli a ogni accesso: al primo si apre
# il Portale NeferOS, e poi basta.
# Restano nel menu, e "ujust neferos-avvio completo" li rimette all'avvio.
mkdir -p /usr/share/neferos/autostart
for voce in steam bazzite-portal; do
    if [[ -f "/etc/skel/.config/autostart/${voce}.desktop" ]]; then
        mv "/etc/skel/.config/autostart/${voce}.desktop" /usr/share/neferos/autostart/
    fi
done

# Il numero di versione si cambia solo in quel file: da li' lo prendono il Portale, il terminale e l'elenco dei sistemi all'avvio
versione=$(</usr/share/neferos/versione)
# Cambiamo solo il nome mostrato. ID resta "bazzite" perche' gli strumenti di Bazzite
# e le regole di avvio dipendono da quel valore.
sed -i "s/^PRETTY_NAME=.*/PRETTY_NAME=\"NeferOS ${versione} (base Bazzite)\"/" /usr/lib/os-release
# Chi cerca aiuto o segnala un problema deve arrivare qui: di quello che c'e' di nostro, a Bazzite non sanno niente
casa=https://github.com/Neferion/neferos
sed -i -E -e "s#^(HOME_URL)=.*#\\1=\"https://neferos.org\"#" -e "s#^(DOCUMENTATION_URL)=.*#\\1=\"${casa}/blob/main/docs/README.md\"#" \
    -e "s#^(SUPPORT_URL|BUG_REPORT_URL)=.*#\\1=\"${casa}/issues\"#" /usr/lib/os-release

# Nome del PC finche' la persona non ne sceglie uno, o se quello scelto e' troppo lungo per Distrobox
sed -i 's/^DEFAULT_HOSTNAME=.*/DEFAULT_HOSTNAME="neferos"/' /usr/lib/os-release
# Il giorno di questa immagine, al posto di quello della base: l'aggiornatore di Bazzite lo mostra come "Last Update"
sed -i -E "s/^(VERSION=\"[0-9]+\.)[0-9]{8}/\1$(date -u +%Y%m%d)/" /usr/lib/os-release
sed -i 's/hostnamectl set-hostname bazzite$/hostnamectl set-hostname neferos/' /usr/libexec/bazzite-hardware-setup

# Avviso di Bazzite per chi scrive in cinese, giapponese o coreano: compariva a tutti, in inglese.
# Gli altri avvisi restano, perche' possono riguardare cambiamenti importanti.
rm -f /usr/share/ublue-os/announcements/fcitx5-flatpak.msg.json
# In "Informazioni sul sistema" KDE aggiunge da solo il numero della base, che e' 45
if [[ -f /etc/xdg/kcm-about-distrorc ]]; then
    sed -i \
        -e "s/^Name=.*/Name=NeferOS ${versione}, base Bazzite/" \
        -e 's|^LogoPath=.*|LogoPath=/usr/share/pixmaps/neferos-logo.svg|' \
        -e 's|^Website=.*|Website=https://neferos.org|' \
        -e 's/^Variant=.*/Variant=KDE/' \
        /etc/xdg/kcm-about-distrorc
fi

# Saluto del terminale: logo e dati del sistema al posto di quello di Bazzite. Prende il nome
# del suo programma, cosi' funziona in bash e in fish e si nasconde ancora con
# "ujust toggle-user-motd".
ln -sfn neferos-saluto /usr/libexec/ublue-motd
# A ogni terminale Bazzite controlla anche se l'immagine e' una delle sue ufficiali: qui la
# risposta sarebbe sempre no, e il controllo farebbe solo aspettare.
rm -f /etc/profile.d/verify_motd.sh /usr/share/fish/vendor_conf.d/bazzite-verify-image.fish

# La versione del desktop si scrive qui: chiederla a ogni apertura rallenterebbe il terminale.
if [[ -d /usr/share/plasma ]] && rpm -q plasma-workspace &>/dev/null; then
    desktop=$(rpm -q --qf 'KDE Plasma %{VERSION}' plasma-workspace)
else
    desktop=$(rpm -q --qf 'GNOME %{VERSION}' gnome-shell)
fi
sed -i -e "s/@DESKTOP@/${desktop}/" -e "s/@VERSIONE@/${versione}/" /usr/share/neferos/fastfetch-notte.jsonc
# Di giorno lo sfondo e' chiaro: stesse voci, con gli ori piu' scuri
sed -e 's/logo-notte/logo-giorno/' -e 's/38;2;240;180;85/38;2;150;88;16/' -e 's/38;2;255;231;176/38;2;104;60;8/' \
    -e 's/38;2;194;122;34/38;2;170;104;22/' /usr/share/neferos/fastfetch-notte.jsonc >/usr/share/neferos/fastfetch-giorno.jsonc
# E tutte e due anche in inglese
for tema in notte giorno; do
    sed -e 's/"Sistema"/"System"/' -e 's/, base Bazzite/, based on Bazzite/' -e 's/"Acceso da"/"Up for"/' -e 's/{days} g /{days} d /' \
        -e 's/"Pacchetti"/"Packages"/' -e 's/} di sistema,/} system,/' -e 's/"Schermo"/"Display"/' -e 's/} a {refresh-rate}/} at {refresh-rate}/' \
        -e 's/"Finestre"/"Compositor"/' -e 's/"Terminale"/"Terminal"/' -e 's/"Processore"/"Processor"/' -e 's/"Scheda video"/"Graphics"/' \
        -e 's/"Memoria"/"Memory"/' -e 's/"Disco"/"Disk"/' -e 's/} su {/} of {/' "/usr/share/neferos/fastfetch-${tema}.jsonc" >"/usr/share/neferos/fastfetch-${tema}-en.jsonc"
done

# "fastfetch" e "neofetch" mostrano la stessa schermata
for file in /etc/profile.d/bazzite-neofetch.sh /usr/share/fish/vendor_conf.d/bazzite-neofetch.fish; do
    printf "alias %s='/usr/libexec/neferos-info'\n" neofetch fastfetch >"${file}"
done

# Menu: nomi e descrizioni in italiano per le voci che li hanno solo in inglese
voce() {
    local file="/usr/share/applications/$1.desktop" chiave="$2" testo="$3"
    # Se Bazzite toglie o rinomina una voce, il menu resta buono lo stesso: si avvisa e basta
    if ! grep -q "^${chiave}=" "${file}" 2>/dev/null; then
        echo "::warning::menu: in ${file##*/} manca ${chiave}"
        return
    fi
    sed -i -e "/^${chiave}\[it\]=/d" -e "0,/^${chiave}=/s|^${chiave}=.*|&\n${chiave}[it]=${testo}|" "${file}"
}
voce bazzite-documentation Name "Guida di Bazzite"
voce bazzite-documentation Comment "Apre la documentazione di Bazzite, in inglese"
voce bazzite-steam-bpm Name "Steam a tutto schermo"
voce io.github.rfrench3.bazzite-updater Name "Aggiornamento del sistema"
voce io.github.rfrench3.bazzite-updater Comment "Aggiorna il sistema e le applicazioni"
voce waydroid-container-restart Name "Riavvia Waydroid"
voce Waydroid Comment "Esegue app Android in un ambiente separato"
voce input-remapper-gtk Comment "Cambia i tasti di tastiera, mouse e controller"
voce btrfs-assistant Comment "Gestisce istantanee e spazio dei dischi Btrfs"
voce cardwire-gui Comment "Blocca la scheda video che non serve, per risparmiare energia"
voce discourse Name "Forum di Universal Blue"
voce discourse Comment "Il forum di chi usa Bazzite, in inglese"

# Il Gestore macchine virtuali passa da un nostro programma, che se serve chiede di accenderle
sed -i 's|^Exec=virt-manager\b|Exec=/usr/libexec/neferos-macchine|' /usr/share/applications/virt-manager.desktop

# Chi ha gia' un utente trova temi e programmi nuovi al primo accesso dopo l'aggiornamento: un
# piccolo servizio confronta questa impronta con l'ultima che ha visto (neferos-aggiorna-utente).
# Va calcolata per ultima, e dipende solo dai file: due build uguali danno la stessa.
cartelle=()
for cartella in /usr/share/{applications,plasma,aurorae,color-schemes,Kvantum,konsole,neferos} \
    /usr/share/themes/{NeferOS,WhiteSur}-* /usr/share/icons/{hicolor,WhiteSur*,NeferOSWhiteSur*} /usr/libexec/neferos-{aggiorna-utente,tema}; do
    [[ ! -e "${cartella}" ]] || cartelle+=("${cartella}")
done
find "${cartelle[@]}" -type f -print0 |
    sort -z | xargs -0 sha256sum | sha256sum | cut -c 1-16 >/tmp/impronta
install -m 0644 /tmp/impronta /usr/share/neferos/impronta
systemctl --global enable neferos-aggiorna-utente.service neferos-programmi.timer neferos-guida.path neferos-windows.service
