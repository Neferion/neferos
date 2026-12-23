# Ingresso: "<modo ottale> <utente> <gruppo> <percorso>" da rpm.
# Uscita:   regole tmpfiles.d per le sole cartelle sotto /var/lib e /var/log.
# 040xxx in ottale = cartella; le ultime quattro cifre sono i permessi.
$1 ~ /^0?4[0-7][0-7][0-7][0-7]$/ && $4 ~ /^\/var\/(lib|log)\// && NF == 4 {
    printf "d %s %s %s %s - -\n", $4, substr($1, length($1) - 3), $2, $3
}
