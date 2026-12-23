#!/usr/bin/env bash
# Comandi nostri, avvio piu' leggero e nome del sistema.
set -euo pipefail

chmod 0755 /usr/bin/neferos-game /usr/libexec/neferos-vcache
systemctl enable neferos-vcache.service

echo 'import "/usr/share/ublue-os/just/95-neferos.just"' >>/usr/share/ublue-os/justfile

# Nei nuovi utenti Steam e il Portale di Bazzite non partono piu' da soli a ogni accesso.
# Restano nel menu, e "ujust neferos-avvio completo" li rimette all'avvio.
mkdir -p /usr/share/neferos/autostart
for voce in steam bazzite-portal; do
    if [[ -f "/etc/skel/.config/autostart/${voce}.desktop" ]]; then
        mv "/etc/skel/.config/autostart/${voce}.desktop" /usr/share/neferos/autostart/
    fi
done

# Cambiamo solo il nome mostrato. ID resta "bazzite" perche' gli strumenti di Bazzite
# e le regole di avvio dipendono da quel valore.
sed -i 's/^PRETTY_NAME=.*/PRETTY_NAME="NeferOS (base Bazzite)"/' /usr/lib/os-release
if [[ -f /etc/xdg/kcm-about-distrorc ]]; then
    sed -i \
        -e 's/^Name=.*/Name=NeferOS/' \
        -e 's|^LogoPath=.*|LogoPath=/usr/share/pixmaps/neferos-logo.svg|' \
        -e 's|^Website=.*|Website=https://github.com/Neferion/neferos|' \
        /etc/xdg/kcm-about-distrorc
fi

# Saluto del terminale: nome giusto e comandi nostri
install -m 0644 /usr/share/neferos/motd.md /usr/share/ublue-os/motd/template.md
