#!/usr/bin/env bash
# riprova.sh COMANDO...: lo ripete se non riesce. Mentre Fedora aggiorna i suoi server, per qualche
# minuto gli elenchi dei pacchetti non combaciano e dnf si ferma: basta aspettare e riprovare.
for attesa in 60 120 240 0; do
    "$@" && exit
    esito=$?
    ((attesa > 0)) || exit "${esito}"
    echo "::warning::non riuscito, riprovo fra ${attesa} secondi: $1 $2"
    sleep "${attesa}"
done
