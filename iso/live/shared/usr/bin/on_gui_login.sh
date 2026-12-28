#!/usr/bin/bash
# Accoglie chi avvia NeferOS dalla chiavetta. I controlli sono quelli della ISO di Bazzite, da cui deriva: avvio UEFI,
# memoria, un altro Linux già installato, una scheda grafica che vuole un'altra ISO.

# finestra TESTO OPZIONI... Con il nome di liveinst sta sotto l'icona dell'installatore nel dock
finestra() {
    (exec -a liveinst yad --title="NeferOS" --window-icon=neferos-installa --center --on-top --borders=26 --width=560 \
        --timeout=0 --text-align=center --buttons-layout=center --text="$1"$'\n' "${@:2}")
}

if [[ ! -d /sys/firmware/efi ]]; then
    finestra "<big><b>Serve l'avvio UEFI</b></big>

Questo PC è partito in modalità CSM o Legacy, e così NeferOS non si può installare.
Entra nelle impostazioni UEFI/BIOS, spegni CSM o Legacy e riavvia dalla chiavetta." --no-escape --button="Spegni:0"
    systemctl poweroff
fi

memoria=$(awk '/^MemTotal/ {print $2}' /proc/meminfo)
if ((memoria < 5000000)); then
    finestra "<big><b>Poca memoria</b></big>

Per installare NeferOS servono almeno 8 GB. Qui ne vedo $(((memoria + 524288) / 1048576)), e l'installazione può fallire." \
        --button="Spegni:0" --button="Continua lo stesso:1" && systemctl poweroff
fi

# Un altro Linux sulla partizione di avvio: l'installatore di Bazzite, da cui viene questo, lì si ferma
efi="c12a7328-f81f-11d2-ba4b-00a0c93ec93b"
while read -r disco; do
    # shellcheck disable=SC2016
    altri=$(sudo unshare -m bash -c '
        cartella=$(mktemp -d); mount -o ro -t vfat "$1" "$cartella" 2>/dev/null || exit 0
        shopt -s nullglob nocaseglob
        for uno in "$cartella"/EFI/*/; do
            nome=$(basename "$uno"); [[ "${nome,,}" == @(boot|fedora|microsoft) ]] && continue
            grub=("$uno"grub*.efi); ((${#grub[@]})) && echo "$nome"
        done' _ "$disco" 2>/dev/null)
    [[ -z "$altri" ]] || finestra "<big><b>C'è già un altro Linux</b></big>

Sulla partizione di avvio ${disco} ho trovato: ${altri//$'\n'/, }.
Installare NeferOS su quel disco non funziona. Scegline un altro, oppure cancellalo tutto se non ti serve più." \
        --button="Ho capito:0"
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
case "${serve:-nessuna}:${questa}" in
supported:supported | legacy:legacy | nessuna:nessuna) ;;
supported:*) avviso="La tua scheda Nvidia vuole la ISO <b>nvidia</b>, quella per GTX 16xx e RTX." ;;
legacy:*) avviso="La tua scheda Nvidia vuole la ISO <b>nvidia-legacy</b>, quella per GTX 900 e GTX 10xx." ;;
nessuna:*) avviso="Questa ISO ha i driver Nvidia, ma qui non vedo una scheda Nvidia.
Per AMD, Intel e macchine virtuali serve quella senza <b>nvidia</b> nel nome." ;;
unsupported:*) avviso="Nvidia non aggiorna più i driver per questa scheda: NeferOS può non funzionare bene." ;;
*) avviso="Non riconosco la tua scheda Nvidia: non so dirti se NeferOS funzionerà." ;;
esac
if [[ -n "${avviso}" ]]; then
    finestra "<big><b>Controlla la scheda grafica</b></big>

${avviso}" --button="Spegni:0" --button="Continua lo stesso:1" && systemctl poweroff
fi

finestra "<big><b>Benvenuto in NeferOS</b></big>

Stai usando NeferOS dalla chiavetta: guardati pure intorno, non tocca niente sul PC.
Per giocare va installata: qui mancano Steam e i driver della scheda grafica." \
    --image=neferos-installa --image-on-top --no-escape \
    --button="Installa NeferOS:10" --button="Ripara l'avvio:20" --button="Guardo prima in giro:0"
case $? in
10) exec /usr/libexec/neferos-installa ;;
20) exec bootloader_restore ;;
esac
