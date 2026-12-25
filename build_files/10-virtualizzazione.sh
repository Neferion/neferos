#!/usr/bin/env bash
# QEMU/KVM, libvirt e virt-manager come pacchetti di sistema.
# Bazzite "liscia" offre solo la versione Flatpak, che non gestisce il passthrough.
set -euo pipefail

# Stesso passaggio che fa Bazzite DX prima di installare QEMU.
if rpm -q mesa-libOpenCL &>/dev/null; then
    dnf5 remove -y mesa-libOpenCL
fi

# Va messo prima dell'installazione: cosi' i servizi nascono spenti e si accendono
# solo con "ujust neferos-virt on".
install -D -m 0644 /ctx/system_files/usr/lib/systemd/system-preset/20-neferos.preset \
    /usr/lib/systemd/system-preset/20-neferos.preset

# Solo i pezzi che servono a QEMU/KVM. Il pacchetto "libvirt" aggiungerebbe anche Xen, LXC,
# VirtualBox, iSCSI, Gluster e Ceph, ognuno con i propri servizi.
# swtpm serve per il TPM virtuale richiesto da Windows 11.
bash /ctx/riprova.sh dnf5 install -y --setopt=install_weak_deps=False \
    qemu-kvm \
    libvirt-client \
    libvirt-daemon-common \
    libvirt-daemon-config-network \
    libvirt-daemon-config-nwfilter \
    libvirt-daemon-driver-interface \
    libvirt-daemon-driver-network \
    libvirt-daemon-driver-nodedev \
    libvirt-daemon-driver-nwfilter \
    libvirt-daemon-driver-qemu \
    libvirt-daemon-driver-secret \
    libvirt-daemon-driver-storage-core \
    libvirt-daemon-lock \
    libvirt-daemon-log \
    libvirt-daemon-plugin-lockd \
    libvirt-daemon-proxy \
    virt-manager \
    virt-viewer \
    edk2-ovmf \
    swtpm \
    swtpm-tools \
    virtiofsd

# In un sistema bootc /var non viene aggiornata quando si passa a un'altra immagine:
# senza queste regole le cartelle di libvirt mancherebbero su chi arriva da Bazzite.
# Permessi e proprietari vengono letti dai pacchetti, non scritti a mano.
regole=/usr/lib/tmpfiles.d/neferos-virtualizzazione.conf
mapfile -t pacchetti < <(rpm -qa --qf '%{NAME}\n' | grep -E '^(libvirt|swtpm)' | sort -u)
rpm -q --qf '[%{FILEMODES:octal} %{FILEUSERNAME} %{FILEGROUPNAME} %{FILENAMES}\n]' "${pacchetti[@]}" |
    awk -f /ctx/tmpfiles.awk |
    sort -u >"${regole}"

if [[ ! -s "${regole}" ]]; then
    echo "ERRORE: nessuna cartella trovata per ${regole}" >&2
    exit 1
fi
cat "${regole}"
