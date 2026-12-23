#!/usr/bin/env bash
# Comandi nostri e nome del sistema.
set -euo pipefail

chmod 0755 /usr/bin/neferos-game

echo 'import "/usr/share/ublue-os/just/95-neferos.just"' >>/usr/share/ublue-os/justfile

# Cambiamo solo il nome mostrato. ID resta "bazzite" perche' gli strumenti di Bazzite
# e le regole di avvio dipendono da quel valore.
sed -i 's/^PRETTY_NAME=.*/PRETTY_NAME="NeferOS (base Bazzite)"/' /usr/lib/os-release
if [[ -f /etc/xdg/kcm-about-distrorc ]]; then
    sed -i 's/^Name=.*/Name=NeferOS/' /etc/xdg/kcm-about-distrorc
fi
