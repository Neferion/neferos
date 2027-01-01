#!/usr/bin/bash
# Accoglie chi avvia NeferOS dalla chiavetta. I controlli sono quelli della ISO di Bazzite, da cui deriva: avvio UEFI,
# memoria, un altro Linux già installato, una scheda grafica che vuole un'altra ISO.
# La chiavetta parte in italiano. Ogni finestra ha il pulsante per passare all'inglese, e in inglese quello per tornare.
source /usr/share/neferos/lingua.sh

# riquadro OPZIONI... Con il nome di liveinst sta sotto l'icona dell'installatore nel dock
riquadro() {
    (exec -a liveinst yad --title="NeferOS" --window-icon=neferos-installa --center --on-top --borders=26 --width=560 \
        --timeout=0 --text-align=center "$@")
}

# finestra TESTO OPZIONI... Con l'altra lingua riparte la scrivania, e queste finestre si riaprono da capo
finestra() {
    local altra=en tastiera=us attesa="One moment: the desktop is restarting in English." esito
    [[ "${lingua}" == it ]] || altra=it tastiera=it attesa="Un momento: la scrivania riparte in italiano."
    riquadro --buttons-layout=center --text="$1"$'\n' "${@:2}" --button="$(dico English Italiano):30"
    esito=$?
    ((esito == 30)) || return "${esito}"
    # GNOME tiene la tastiera fra le impostazioni di chi lo usa
    [[ "${XDG_CURRENT_DESKTOP:-}" != *GNOME* ]] || gsettings set org.gnome.desktop.input-sources sources "[('xkb', '${tastiera}')]"
    riquadro --no-buttons --text="<big><b>${attesa}</b></big>" &
    sleep 1.5
    sudo /usr/libexec/neferos-lingua "${altra}"
    exit
}

if [[ ! -d /sys/firmware/efi ]]; then
    finestra "$(dico "<big><b>Serve l'avvio UEFI</b></big>

Questo PC è partito in modalità CSM o Legacy, e così NeferOS non si può installare.
Entra nelle impostazioni UEFI/BIOS, spegni CSM o Legacy e riavvia dalla chiavetta." "<big><b>UEFI boot is required</b></big>

This PC started in CSM or Legacy mode, and NeferOS can't be installed that way.
Open the UEFI/BIOS settings, turn off CSM or Legacy, then restart from the USB drive.")" --no-escape --button="$(dico Spegni "Shut down"):0"
    systemctl poweroff
fi

memoria=$(awk '/^MemTotal/ {print $2}' /proc/meminfo)
if ((memoria < 5000000)); then
    giga=$(((memoria + 524288) / 1048576))
    finestra "$(dico "<big><b>Poca memoria</b></big>

Per installare NeferOS servono almeno 8 GB. Qui ne vedo ${giga}, e l'installazione può fallire." "<big><b>Not enough memory</b></big>

Installing NeferOS takes at least 8 GB. This PC has ${giga}, and the installation may fail.")" \
        --button="$(dico Spegni "Shut down"):0" --button="$(dico "Continua lo stesso" "Continue anyway"):1" && systemctl poweroff
fi

# Un altro Linux sulla partizione di avvio: l'installatore di Bazzite, da cui viene questo, lì si ferma. Conta solo per quel disco, e
# quindi si dice qual è. Con due dischi uguali il modello non basta: aiuta quello che c'è sopra
descrivi() {
    local modello spazio dentro
    modello=$(lsblk -dno MODEL "$1" | xargs)
    spazio=$(lsblk -dbno SIZE "$1" | awk '{g = $1 / 1e9; if (g >= 1000) printf "%.1f TB", g / 1000; else printf "%.0f GB", g}')
    dentro=$(lsblk -bPno LABEL,FSTYPE,SIZE,TYPE "$1" | awk -F'"' '$8 == "part" && $6 > 1e9 {g = $6 / 1e9; printf "%s%s %.0f GB", n++ ? ", " : "", $2 ? "«" $2 "»" : $4 ? $4 : "?", g}' |
        sed 's/&/\&amp;/g; s/</\&lt;/g')
    echo "<b>${modello:-disco}, ${spazio/./,}</b> (${1#/dev/})${dentro:+$'\n'$(dico "Sopra ci sono anche" "It also holds"): ${dentro}}"
}
efi="c12a7328-f81f-11d2-ba4b-00a0c93ec93b"
while read -r partizione; do
    # shellcheck disable=SC2016
    altri=$(sudo unshare -m bash -c '
        cartella=$(mktemp -d); mount -o ro -t vfat "$1" "$cartella" 2>/dev/null || exit 0
        shopt -s nullglob nocaseglob
        for uno in "$cartella"/EFI/*/; do
            nome=$(basename "$uno"); [[ "${nome,,}" == @(boot|fedora|microsoft) ]] && continue
            grub=("$uno"grub*.efi); ((${#grub[@]})) && echo "$nome"
        done' _ "${partizione}" 2>/dev/null)
    altri=${altri//$'\n'/, }
    [[ -n "${altri}" ]] || continue
    disco=$(descrivi "/dev/$(lsblk -dno PKNAME "${partizione}")")
    finestra "$(dico "<big><b>Su un disco c'è un altro Linux</b></big>

${disco}
Il suo avvio si chiama: ${altri}.

Metti NeferOS su un altro disco? Allora non devi fare niente, vai avanti.
Se invece la vuoi proprio su questo, va usato tutto intero: quello che c'è sopra si cancella." "<big><b>One disk has another Linux</b></big>

${disco}
Its startup entry is called: ${altri}.

Installing NeferOS on a different disk? Then there is nothing to do, just continue.
If you want it on this one, it has to use the whole disk: everything on it gets erased.")" \
        --button="$(dico "Ho capito" "Got it"):0"
done < <(lsblk -rno PATH -Q "PARTTYPE == \"${efi}\"" 2>/dev/null)

# Ogni ISO ha i driver per le sue schede
immagine=$(sudo podman images --format '{{ index .Names 0 }}' 'neferos*' 2>/dev/null | head -1)
case "${immagine}" in
*-nvidia-legacy:*) questa=legacy ;;
*-nvidia:*) questa=supported ;;
*) questa=nessuna ;;
esac
serve=$(timeout 15 /usr/libexec/bazzite-detect-nvidia-support-status 2>/dev/null)
avviso=""
# Ci pensano neferos-edizione e neferos-aggiorna, alla fine dell'installazione
comunque="
$(dico "Puoi anche andare avanti: l'edizione giusta arriva mentre si installa, se c'è Internet, o con il primo aggiornamento." \
    "You can also go on: the right edition arrives while installing, if there is Internet, or with the first update.")"
case "${serve:-nessuna}:${questa}" in
supported:supported | legacy:legacy | nessuna:nessuna) ;;
supported:*) avviso=$(dico "La tua scheda Nvidia vuole la ISO <b>nvidia</b>, quella per GTX 16xx e RTX." \
    "Your Nvidia card needs the <b>nvidia</b> ISO, the one for GTX 16xx and RTX.")${comunque} ;;
legacy:*) avviso=$(dico "La tua scheda Nvidia vuole la ISO <b>nvidia-legacy</b>, quella per GTX 900 e GTX 10xx." \
    "Your Nvidia card needs the <b>nvidia-legacy</b> ISO, the one for GTX 900 and GTX 10xx.")${comunque} ;;
nessuna:*) avviso=$(dico "Questa ISO ha i driver Nvidia, ma qui non vedo una scheda Nvidia.
Per AMD, Intel e macchine virtuali serve quella senza <b>nvidia</b> nel nome." "This ISO has the Nvidia drivers, but I see no Nvidia card here.
AMD, Intel and virtual machines need the one without <b>nvidia</b> in its name.")${comunque} ;;
unsupported:*) avviso=$(dico "Nvidia non aggiorna più i driver per questa scheda: NeferOS può non funzionare bene." \
    "Nvidia no longer updates the drivers for this card: NeferOS may not work well.") ;;
*) avviso=$(dico "Non riconosco la tua scheda Nvidia: non so dirti se NeferOS funzionerà." \
    "I don't recognize your Nvidia card: I can't tell you whether NeferOS will work.") ;;
esac
if [[ -n "${avviso}" ]]; then
    finestra "<big><b>$(dico "Controlla la scheda grafica" "Check the graphics card")</b></big>

${avviso}" --button="$(dico Spegni "Shut down"):0" --button="$(dico "Continua lo stesso" "Continue anyway"):1" && systemctl poweroff
fi

finestra "$(dico "<big><b>Benvenuto in NeferOS</b></big>

Stai usando NeferOS dalla chiavetta: guardati pure intorno, non tocca niente sul PC.
Per giocare va installata: qui mancano Steam e i driver della scheda grafica." "<big><b>Welcome to NeferOS</b></big>

You are using NeferOS from the USB drive: feel free to look around, it changes nothing on this PC.
To play games, install it: Steam and the graphics card drivers are not included here.")" \
    --image=neferos-installa --image-on-top --no-escape \
    --button="$(dico "Installa NeferOS" "Install NeferOS"):10" --button="$(dico "Ripara l'avvio" "Repair startup"):20" \
    --button="$(dico "Guardo prima in giro" "Look around first"):0"
case $? in
10) exec /usr/libexec/neferos-installa ;;
20) exec bootloader_restore ;;
esac
