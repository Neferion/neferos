# shellcheck shell=bash
# Italiano o inglese, per i comandi di NeferOS. Si carica con "source /usr/share/neferos/lingua.sh":
#   dico "italiano" "english"   scrive la frase nella lingua di chi usa il PC
#   lingua                      vale it oppure en
# L'italiano lo vede chi ha il sistema in italiano, tutti gli altri vedono l'inglese. Per i programmi in Python c'è
# gaming-center/lingua.py, che fa lo stesso con le frasi di inglese.json.
lingua=en
[[ "${LANGUAGE:-${LC_ALL:-${LC_MESSAGES:-${LANG:-}}}}" != it* ]] || lingua=it
dico() {
    if [[ "${lingua}" == it ]]; then printf '%s\n' "$1"; else printf '%s\n' "$2"; fi
}
