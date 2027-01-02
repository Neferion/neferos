#!/usr/bin/env bash
# Schermata di avvio e di spegnimento: l'eclisse che si accende, al posto della scritta di Bazzite. Uguale per KDE e per GNOME.
# I disegni li ha fatti sfondi/avvio.c nella prima parte della costruzione, e arrivano in /tema-avvio.
set -euo pipefail

tema=/usr/share/plymouth/themes/neferos
modulo=/usr/lib64/plymouth/script.so
impostazioni=/usr/share/plymouth/plymouthd.defaults

# Il nostro disegno e' un programmino, e lo legge un modulo di Plymouth che Bazzite non ha. Deve essere della stessa identica
# versione, se no Plymouth si chiude e all'avvio non si vede niente: se quella versione non si trova, tutto resta com'e'.
versione=$(rpm -q --qf '%{VERSION}-%{RELEASE}' plymouth)
pacchetto="plymouth-plugin-script-${versione}"
# Quando Fedora ne pubblica una piu' nuova toglie questa dagli elenchi, ma dal suo archivio non sparisce. Un file preso a mano dnf non lo
# controlla: si prende la copia firmata, e si guarda la firma con la chiave di Fedora che c'e' gia' nell'immagine
dall_archivio() {
    local chiave firma prov
    prov=$(mktemp -d)
    chiave=$(ls /{usr/share,etc}/pki/rpm-gpg/RPM-GPG-KEY-fedora-"$(rpm -E %fedora)"-x86_64 2>/dev/null | head -n 1)
    firma=$(gpg --show-keys --with-colons "${chiave:?}" 2>/dev/null | awk -F: '$1 == "fpr" {print tolower(substr($10, 33)); exit}')
    curl -fsSL --retry 3 -o "${prov}/${pacchetto}.rpm" \
        "https://kojipkgs.fedoraproject.org/packages/plymouth/${versione/-//}/data/signed/${firma:?}/x86_64/${pacchetto}.x86_64.rpm" &&
        rpmkeys --dbpath "${prov}/chiavi" --import "${chiave}" &&
        [[ "$(LC_ALL=C rpmkeys --dbpath "${prov}/chiavi" --checksig "${prov}/${pacchetto}.rpm")" == *': digests signatures OK' ]] &&
        dnf5 install -y --setopt=install_weak_deps=False "${prov}/${pacchetto}.rpm"
}
if ! dnf5 install -y --setopt=install_weak_deps=False "${pacchetto}" && ! (dall_archivio); then
    echo "::warning::schermata di avvio: non trovo ${pacchetto}, resta quella di Bazzite"
    exit 0
fi
[[ "$(rpm -q --qf '%{VERSION}-%{RELEASE}' plymouth plymouth-plugin-script)" == "${versione}${versione}" ]]

mkdir -p "${tema}"
cp -R /tema-avvio/. "${tema}/"
# DeviceScale: finche' non c'e' il driver video vero Plymouth ingrandisce tutto del doppio sugli schermi 4K, e va a scatti.
# Il nostro disegno ha gia' la sua misura per ogni schermo.
sed -i 's/^Theme=.*/Theme=neferos\nDeviceScale=1/' "${impostazioni}"

# All'inizio il disco non e' ancora aperto: quello che serve sta in un file a parte, l'initramfs. Quello di Bazzite non si rifa' e
# non si tocca. Il kernel accetta piu' archivi in fila, e il nostro si aggiunge in fondo.
radice=$(mktemp -d)
mkdir -p "${radice}${tema}" "${radice}${modulo%/*}"
cp -R "${tema}/." "${radice}${tema}/"
cp "${impostazioni}" "${radice}${impostazioni}"
install -m 0755 "${modulo}" "${radice}${modulo}"
chmod -R u=rwX,go=rX "${radice}"
find "${radice}" -exec touch --no-dereference --date=@0 {} +
# Il kernel legge questi archivi solo se cominciano a un multiplo di quattro
(cd "${radice}" && find . -mindepth 1 | LC_ALL=C sort | cpio --quiet --reproducible -o -H newc -R 0:0) | zstd -19 -T0 >"${radice}.cpio.zst"
for initramfs in /usr/lib/modules/*/initramfs.img; do
    lungo=$(stat -c %s "${initramfs}")
    prima=$(sha256sum <"${initramfs}")
    vuoto=$(((4 - lungo % 4) % 4))
    ((vuoto == 0)) || head -c "${vuoto}" /dev/zero >>"${initramfs}"
    cat "${radice}.cpio.zst" >>"${initramfs}"
    if [[ "$(head -c "${lungo}" "${initramfs}" | sha256sum)" != "${prima}" ]]; then
        echo "ERRORE: l'initramfs di Bazzite e' cambiato." >&2
        exit 1
    fi
    # Si rilegge quello che leggera' il kernel
    aggiunti=$(tail -c "+$((lungo + vuoto + 1))" "${initramfs}" | zstd -dc | cpio --quiet -t | grep -c "^${tema#/}/.*/.*\.bmp$")
    ((aggiunti == $(find "${tema}" -name '*.bmp' | wc -l)))
    echo "${initramfs}: $((lungo / 1000000)) MB di Bazzite, intatti, e $((($(stat -c %s "${initramfs}") - lungo) / 1000000)) MB nostri."
done
rm -r "${radice}" "${radice}.cpio.zst"

# Fra l'eclisse e la schermata di accesso, KDE lascia lo schermo nero per qualche secondo: prima chiude Plymouth, e solo dopo
# comincia a prepararsi. Qui invece Plymouth si fa da parte e il suo ultimo disegno resta finche' KWin non prende lo schermo.
# Le regole sono quelle del gdm.service di GNOME: se l'accesso non parte, plymouth-quit torna a fare il suo lavoro e si rivede il testo.
if [[ -f /usr/lib/systemd/system/plasmalogin.service ]]; then
    mkdir -p /usr/lib/systemd/system/plasmalogin.service.d
    cat >/usr/lib/systemd/system/plasmalogin.service.d/neferos.conf <<'EOF'
[Unit]
Conflicts=plymouth-quit.service
OnFailure=plymouth-quit.service
Wants=neferos-fine-avvio.service

[Service]
ExecStartPre=-/usr/bin/plymouth deactivate
EOF
    cat >/usr/lib/systemd/system/neferos-fine-avvio.service <<'EOF'
[Unit]
Description=Chiude la schermata di avvio quando c'è già quella di accesso
After=plasmalogin.service

[Service]
Type=oneshot
RemainAfterExit=yes
# Aspetta che KWin abbia lo schermo, al massimo mezzo minuto. Se Plymouth si chiude prima resta tutto nero, se dopo non se ne accorge nessuno
ExecStart=/usr/bin/bash -c 'for i in {1..150}; do pgrep -x kwin_wayland >/dev/null && break; sleep 0.2; done; sleep 4; exec plymouth quit --retain-splash'
SuccessExitStatus=1
EOF
    # Chi parte "quando la schermata di avvio e' finita" non deve aspettare anche questo passaggio: il servizio di Bazzite che monta
    # i dischi dei giochi arriverebbe cinque secondi dopo, e Steam che si apre da solo non troverebbe quelli installati li'
    mkdir -p /usr/lib/systemd/system/plymouth-quit-wait.service.d
    cat >/usr/lib/systemd/system/plymouth-quit-wait.service.d/neferos.conf <<'EOF'
[Service]
ExecStart=
ExecStart=/usr/bin/true
EOF
fi
