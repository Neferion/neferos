#!/usr/bin/env bash
# disco.sh IMMAGINE DISCO CHIAVE.pub [aggiorna]
# Mette un'immagine di NeferOS su un disco virtuale, ci crea una persona e ci lascia aperta una porta per giro.py. Va lanciato da root.
# Con "aggiorna" ci copia sopra i file che ci sono adesso nel progetto: così si prova una correzione prima di pubblicarla.
set -euo pipefail
immagine=$1 disco=$2 chiave=$3 aggiorna=${4:-}
# La lingua del sistema: LINGUA=en_US per averlo in inglese
lingua=${LINGUA:-it_IT}
progetto=$(realpath "$(dirname "$0")/..")
. "$(dirname "$0")/persona.sh"

rm -f "${disco}"
truncate -s 100G "${disco}"
# Di solito il sistema acceso si fida solo di quello che c'era nell'immagine: con i file cambiati bisogna dirgli di guardare la cartella
# Con il nostro installatore /boot e' una partizione, scritta in fstab. Qui no, e systemd ci metterebbe la partizione EFI, che si smonta da sola
# dopo due minuti: capitava a meta' di un aggiornamento, e allo spegnimento la versione nuova non trovava piu' /boot e andava persa
opzioni=(--karg systemd.gpt_auto=0)
# La seconda la mette Bazzite al primo avvio, e per metterla rifa' la versione da capo: i file cambiati qui andrebbero persi
[[ "${aggiorna}" != aggiorna ]] || opzioni+=(--karg ostree.prepare-root.composefs=0 --karg bluetooth.disable_ertm=1)
podman run --rm --privileged --pid=host --ipc=host --security-opt label=disable \
    -v /var/lib/containers:/var/lib/containers -v /dev:/dev -v "$(dirname "${disco}"):/lavoro" "${immagine}" \
    bootc install to-disk --generic-image --via-loopback --skip-fetch-check --filesystem ext4 --wipe "${opzioni[@]}" "/lavoro/$(basename "${disco}")"

giro=$(losetup --find --show --partscan "${disco}")
dentro=$(mktemp -d)
trap 'cd /; umount -R "${dentro}" 2>/dev/null || true; losetup -d "${giro}"' EXIT
udevadm settle
# La partizione del sistema e' la piu' grande
mount "$(lsblk -lnbo SIZE,PATH,TYPE "${giro}" | awk '$3 == "part" {print $1, $2}' | sort -n | tail -n 1 | cut -d' ' -f2)" "${dentro}"
sistema=$(echo "${dentro}"/ostree/deploy/*/deploy/*.0)
mount --bind "${sistema%/deploy/*}/var" "${sistema}/var"
for cosa in dev proc sys; do mount --rbind "/${cosa}" "${sistema}/${cosa}"; done
mount -t tmpfs tmpfs "${sistema}/run"

# Un'immagine vecchia, per esempio testing-20270101-e91bb36, segue comunque il suo canale: cosi' c'e' un aggiornamento vero da provare
etichetta=${immagine##*:}
sed -i "s/:${etichetta}\$/:${etichetta%%-*}/" "${sistema}.origin"

# I file del sistema sono gli stessi del deposito di ostree: scrivendoci sopra si cambierebbero anche li', e la versione che arriva con un
# aggiornamento li prenderebbe cambiati, mischiati con i suoi. Per questo prima si tolgono
if [[ "${aggiorna}" == aggiorna ]]; then
    cartelle=("${progetto}/system_files")
    if [[ "${immagine}" == *gnome* ]]; then
        # Da quelli della KDE si prendono solo i file che le due versioni hanno in comune
        while read -r file; do
            [[ -z "${file}" || "${file}" == \#* ]] || { mkdir -p "${sistema}/$(dirname "${file}")"; cp -RT --remove-destination "${progetto}/system_files/${file}" "${sistema}/${file}"; }
        done <"${progetto}/gnome/condivisi.txt"
        cartelle=("${progetto}/gnome/system_files")
    fi
    # Nella versione GNOME i comandi ujust li mette insieme la costruzione: quelli dell'immagine restano
    comandi=${sistema}/usr/share/ublue-os/just/95-neferos.just
    cp "${comandi}" "${dentro}/comandi.just"
    for cartella in "${cartelle[@]}"; do cp -R --remove-destination "${cartella}/." "${sistema}/"; done
    [[ "${immagine}" != *gnome* ]] || cp "${dentro}/comandi.just" "${comandi}"
    rm "${dentro}/comandi.just"
    desktop=$([[ "${immagine}" == *gnome* ]] && echo GNOME || echo "KDE Plasma")
    sed -i -e "s/@DESKTOP@/${desktop}/" -e "s/@VERSIONE@/$(<"${sistema}/usr/share/neferos/versione")/" "${sistema}/usr/share/neferos/fastfetch-notte.jsonc"
    chroot "${sistema}" bash -c 'chmod 0755 /usr/bin/neferos-* /usr/libexec/neferos-*; rm -rf /usr/share/neferos/*/__pycache__
        touch /usr/share/neferos/di-adesso; glib-compile-schemas /usr/share/glib-2.0/schemas; # "reenable" toglie anche i collegamenti della versione di prima, che potevano stare altrove
        systemctl reenable neferos-accensione.service neferos-etichette.service neferos-vcache.service
        [ ! -e /usr/bin/plasmashell ] || systemctl --global enable neferos-tema.path'
fi

# Come la lascia l'installatore: una persona amministratrice, con la tastiera italiana
chroot "${sistema}" bash -euc '
    useradd -m -c Neferion -G wheel -s /bin/bash "$1"; chpasswd <<<"$1:$2"
    printf "LANG=\"%s.UTF-8\"\n" "$3" >/etc/locale.conf; printf "KEYMAP=\"it\"\nXKBLAYOUT=\"it\"\n" >/etc/vconsole.conf
    mkdir -p /etc/X11/xorg.conf.d
    printf "Section \"InputClass\"\n        Identifier \"system-keyboard\"\n        MatchIsKeyboard \"on\"\n        Option \"XkbLayout\" \"it\"\nEndSection\n" >/etc/X11/xorg.conf.d/00-keyboard.conf
    ln -sf ../usr/share/zoneinfo/Europe/Rome /etc/localtime; echo neferos >/etc/hostname
    systemctl enable sshd.service; mkdir -p -m 0700 /var/roothome/.ssh' _ "${UTENTE}" "${PASSWORD}" "${lingua}"
install -m 0600 "${chiave}" "${sistema}/var/roothome/.ssh/authorized_keys"
# L'aggiornamento di ogni giorno potrebbe partire a meta' di una prova, e al riavvio si proverebbe un'altra versione. Quello a mano resta
install -D -m 0644 /dev/stdin "${sistema}/etc/systemd/system/uupd.service.d/zz-giro.conf" <<<$'[Unit]\nConditionPathExists=/non/adesso'
# Se GNOME cade, o lo si fa cadere perche' e' fermo, scrive anche quale programma JavaScript stava girando
install -D -m 0644 /dev/stdin "${sistema}/etc/environment.d/90-giro.conf" <<<"SHELL_DEBUG=backtrace-segfaults"
# Qui SELinux non c'è: le etichette si scrivono a mano, come fa l'installatore. Su /usr/share intera, perché la schermata di accesso di GNOME
# non può leggere un file senza la sua, e resta nera
chroot "${sistema}" setfiles -F /etc/selinux/targeted/contexts/files/file_contexts /etc /var /usr/share /usr/libexec /usr/bin /usr/lib/systemd /usr/lib/sysctl.d /usr/lib/tuned /usr/lib/environment.d
sync
