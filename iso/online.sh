#!/usr/bin/env bash
# Il posto fisso delle ISO, https://iso.neferos.org.
#
#   iso/online.sh metti FILE.iso NOME ESECUZIONE   ci mette una ISO già provata
#   iso/online.sh pulisci                          toglie quelle che il sito non indica più
#
# NOME è quello dell'immagine (neferos-nvidia), ESECUZIONE il numero di quella che l'ha costruita. Il posto è un «bucket» di
# Cloudflare R2, che parla la lingua di Amazon S3: servono R2_ENDPOINT, AWS_ACCESS_KEY_ID e AWS_SECRET_ACCESS_KEY.
# Senza le chiavi, «metti» racconta che cosa farebbe e si ferma lì.
#
# Accanto a ogni ISO c'è NOME.json, con il nome del file, il peso e l'impronta: da lì il sito sa che cosa far scaricare. Quella
# vecchia si toglie dopo aver rifatto il sito, così nessuno trova un pulsante che porta nel vuoto.
set -euo pipefail

secchio="${R2_BUCKET:-neferos-iso}" casa="${ISO_CASA:-https://iso.neferos.org}"
# Le somme di controllo nuove di Amazon qui non servono: l'impronta la mettiamo noi, e alla fine si ricontrolla il peso
export AWS_DEFAULT_REGION=auto AWS_REQUEST_CHECKSUM_CALCULATION=when_required AWS_RESPONSE_CHECKSUM_VALIDATION=when_required
r2() { aws --endpoint-url "${R2_ENDPOINT}" "$@"; }
racconta() { tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"; }

# Le chiavi si incollano a mano: uno spazio, un a capo o il nome del bucket in fondo all'indirizzo non devono fermare tutto
senza_spazi() { tr -d '[:space:]' <<<"$1"; }
AWS_ACCESS_KEY_ID="$(senza_spazi "${AWS_ACCESS_KEY_ID:-}")" AWS_SECRET_ACCESS_KEY="$(senza_spazi "${AWS_SECRET_ACCESS_KEY:-}")"
R2_ENDPOINT="$(senza_spazi "${R2_ENDPOINT:-}")"
if [[ "${R2_ENDPOINT}" =~ ^(https?://)?([^/]+) ]]; then R2_ENDPOINT="${BASH_REMATCH[1]:-https://}${BASH_REMATCH[2]}"; fi
export AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY
if ((${#AWS_ACCESS_KEY_ID} == 64 && ${#AWS_SECRET_ACCESS_KEY} == 32)); then
    echo "::error::Le due chiavi di R2 sono scambiate: quella corta va in R2_ACCESS_KEY_ID, quella lunga in R2_SECRET_ACCESS_KEY"
    exit 1
fi

# La versione è quella scritta dentro la ISO, nel sistema che parte dalla chiavetta: il progetto intanto può essere andato avanti
versione_dentro() {
    local disco sistema
    disco="$(mktemp -d)" sistema="$(mktemp -d)"
    sudo mount -o loop,ro "$1" "${disco}"
    sudo mount -o loop,ro "$(find "${disco}" -name squashfs.img | head -1)" "${sistema}"
    cat "${sistema}/usr/share/neferos/versione"
    # A volte il disco risulta ancora occupato per un attimo: si stacca appena si libera
    sudo umount --lazy "${sistema}" "${disco}"
}

metti() {
    local iso="$1" nome="$2" esecuzione="$3" versione giorno file byte impronta risposta
    versione="${VERSIONE:-$(versione_dentro "${iso}")}"
    [[ "${versione}" =~ ^[0-9]+\.[0-9A-Za-z.\ ]+$ ]]
    # neferos-nvidia-latest-20261230.iso diventa neferos-nvidia-1.0-rc-1-20261230.iso
    giorno="$(basename "${iso}" | grep -oE '[0-9]{8}' | tail -1)"
    file="${nome}-$(tr 'A-Z ' 'a-z-' <<<"${versione}")-${giorno}.iso"
    byte="$(stat -c %s "${iso}")" impronta="$(sha256sum "${iso}" | cut -d' ' -f1)"
    printf '### %s\n\nNeferOS %s, %sB, SHA-256 %s\n\n' "${file}" "${versione}" "$(numfmt --to=si --format=%.1f "${byte}")" "${impronta}" | racconta

    if [[ -z "${AWS_ACCESS_KEY_ID:-}" || -z "${AWS_SECRET_ACCESS_KEY:-}" || -z "${R2_ENDPOINT:-}" ]]; then
        echo "::warning::Le chiavi di R2 non ci sono: la ISO resta su GitHub. Vedi docs/progetto.md, «Le ISO»."
        return
    fi

    aws configure set default.s3.multipart_chunksize 64MB
    r2 s3 cp --no-progress "${iso}" "s3://${secchio}/${file}" --content-type application/x-iso9660-image \
        --content-disposition "attachment; filename=\"${file}\"" --cache-control 'public, max-age=31536000, immutable'
    [[ "$(r2 s3api head-object --bucket "${secchio}" --key "${file}" --query ContentLength --output text)" == "${byte}" ]]
    jq -n --arg file "${file}" --argjson byte "${byte}" --arg sha256 "${impronta}" --arg versione "${versione}" \
        --arg giorno "${giorno:0:4}-${giorno:4:2}-${giorno:6:2}" --argjson esecuzione "${esecuzione}" '$ARGS.named' |
        r2 s3 cp - "s3://${secchio}/${nome}.json" --content-type application/json --cache-control no-cache

    # Da fuori, come la vede chi scarica. Se l'indirizzo non è ancora collegato lo dice, senza buttare il lavoro già fatto
    risposta="$(curl -sSIL --retry 3 --max-time 60 "${casa}/${file}" 2>&1 | tr -d '\r' || true)"
    if grep -qi "^content-length: ${byte}$" <<<"${risposta}"; then
        echo "Si scarica da ${casa}/${file}" | racconta
    else
        echo "::warning::${file} è al suo posto, ma ${casa} non la fa ancora scaricare: $(head -1 <<<"${risposta}")"
        return
    fi
    # Gli ultimi 64 kB, chiesti da soli: se tornano uguali il file è intero, e un download interrotto riprende da dov'era
    local coda=65536
    if [[ "$(curl -sS --retry 3 --max-time 60 --max-filesize "${coda}" -r "$((byte - coda))-" "${casa}/${file}" 2>/dev/null | sha256sum)" == "$(tail -c "${coda}" "${iso}" | sha256sum)" ]]; then
        echo "Un download interrotto riprende da dov'era" | racconta
    else
        echo "::warning::${casa} non fa riprendere a metà ${file}: in Cloudflare manca la regola che salta la cache per iso.neferos.org"
    fi
}

pulisci() {
    local elenco scheda file quando indicate=''
    elenco="$(r2 s3api list-objects-v2 --bucket "${secchio}" --query 'Contents[].[Key,LastModified]' --output text)"
    # Se una scheda non si legge ci si ferma: senza sapere quali servono, non si toglie niente
    while read -r scheda _; do
        [[ "${scheda}" == *.json ]] || continue
        file="$(r2 s3 cp --quiet "s3://${secchio}/${scheda}" - | jq -er .file)"
        indicate+="${file}"$'\n'
    done <<<"${elenco}"
    [[ -n "${indicate}" ]] || { echo "::error::In ${secchio} non c'è nemmeno una scheda: non tolgo niente"; return 1; }
    while read -r file quando; do
        [[ "${file}" == *.iso ]] || continue
        if grep -qxF "${file}" <<<"${indicate}"; then continue; fi
        # Una appena arrivata può essere di un'altra esecuzione, che la sua scheda la scrive fra un attimo
        (($(date +%s) - $(date -d "${quando}" +%s) >= ${ETA_MINIMA:-3600})) || continue
        r2 s3 rm "s3://${secchio}/${file}"
        echo "Tolta ${file}, che il sito non indica più" | racconta
    done <<<"${elenco}"
}

case "${1:-}" in
    metti) shift; metti "$@" ;;
    pulisci) pulisci ;;
    *) sed -n '2,/^set /{/^set /d;s/^# \{0,1\}//;p}' "$0"; exit 2 ;;
esac
