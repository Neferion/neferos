#!/usr/bin/env bash
# Regola del progetto: il kernel di Bazzite non si tocca. E' firmato con una chiave
# che Easy Anti-Cheat riconosce. Qui ne prendiamo l'impronta prima e dopo le
# modifiche: se cambia anche di un byte, la build fallisce.
set -euo pipefail

impronta_kernel() {
    find /usr/lib/modules -type f \( -name vmlinuz -o -name '*.ko' -o -name '*.ko.*' \) -print0 |
        sort -z |
        xargs -0 sha256sum |
        sha256sum
}

prima=$(impronta_kernel)

for passo in 10-virtualizzazione 20-aspetto 30-sistema 90-verifica; do
    echo "::group::${passo}"
    bash "/ctx/${passo}.sh"
    echo "::endgroup::"
done

dopo=$(impronta_kernel)
if [[ "${prima}" != "${dopo}" ]]; then
    echo "ERRORE: kernel o moduli sono cambiati durante la build." >&2
    exit 1
fi
echo "Kernel e moduli identici a quelli di Bazzite."
