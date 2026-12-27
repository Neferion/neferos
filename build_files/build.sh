#!/usr/bin/env bash
# Regola del progetto: il kernel di Bazzite non si tocca. E' firmato con una chiave
# che Easy Anti-Cheat riconosce. Qui ne prendiamo l'impronta prima e dopo le
# modifiche: se cambia anche di un byte, la build fallisce.
# Gli argomenti sono i passi da fare, in ordine. Senza argomenti fa la versione KDE.
set -euo pipefail
(($# > 0)) || set -- 10-virtualizzazione 20-aspetto 30-sistema 40-avvio 90-verifica
# Le prove caricano anche moduli di Bazzite: senza questo, Python ne riscriverebbe le copie compilate
export PYTHONDONTWRITEBYTECODE=1

impronta_kernel() {
    find /usr/lib/modules -type f \( -name vmlinuz -o -name '*.ko' -o -name '*.ko.*' \) -print0 |
        sort -z |
        xargs -0 sha256sum |
        sha256sum
}

inizio=$(date +%s)
prima=$(impronta_kernel)
# Stessa regola per le app di Bazzite: si aggiunge accanto, non si toglie e non si cambia
python3 -I /ctx/native.py prima

for passo in "$@"; do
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
python3 -I /ctx/native.py dopo

# Avanzi di dnf: servono solo durante la build.
rm -rf /run/dnf /run/selinux-policy /var/lib/dnf/repos /var/lib/rpm-state

# Quando l'immagine viene divisa in blocchi contano anche le date. Installare un
# pacchetto cambia la data di cartelle che ne contengono decine di altri, e chi aggiorna
# riscarica gigabyte di file identici. Le date toccate dalla build tornano a zero, come
# quasi tutte le altre. Sul PC non cambia niente: li' ostree le azzera comunque.
find /usr /etc /var /opt -xdev \( -newermt "@${inizio}" -o -type d -newermt @0 \) \
    -exec touch --no-dereference --date=@0 {} +
# L'indice dei font contiene quelle date: si rifa' adesso che sono a zero.
fc-cache --system-only --force
find /usr/lib/fontconfig -newermt @0 -exec touch --no-dereference --date=@0 {} +
