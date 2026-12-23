#!/usr/bin/env bash
# QEMU/KVM, libvirt e virt-manager come pacchetti di sistema.
# Bazzite "liscia" offre solo la versione Flatpak, che non gestisce il passthrough.
set -euo pipefail

# Stesso passaggio che fa Bazzite DX prima di installare QEMU.
if rpm -q mesa-libOpenCL &>/dev/null; then
    dnf5 remove -y mesa-libOpenCL
fi

# swtpm serve per il TPM virtuale richiesto da Windows 11.
dnf5 install -y --setopt=install_weak_deps=False \
    qemu-kvm \
    libvirt \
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
