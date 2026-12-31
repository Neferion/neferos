#!/usr/bin/env bash
# Accende GNOME Shell su uno schermo finto, come al primo accesso di un utente nuovo, e guarda se barra, dock, colori
# ed estensioni sono al loro posto, di notte e di giorno, con NeferOS e con WhiteSur, e poi si torna. Dura una ventina di secondi.
# Con un nome di file come argomento ci scrive anche la foto della scrivania.
set -euo pipefail

prova=$(mktemp -d)
# Un servizio del desktop puo' scrivere un'ultima cosa proprio mentre si pulisce: si riprova, e non e' un guasto
trap 'rm -rf "${prova}" || { sleep 2; rm -rf "${prova}"; } || true' EXIT
export HOME="${prova}" XDG_RUNTIME_DIR="${prova}/run" XDG_SESSION_TYPE=wayland XDG_CURRENT_DESKTOP=GNOME LANG=C.UTF-8
export PROVA="${prova}" FOTO="${1:-}"
unset XDG_CONFIG_HOME XDG_DATA_HOME XDG_CACHE_HOME XDG_STATE_HOME DBUS_SESSION_BUS_ADDRESS
mkdir -m 0700 "${XDG_RUNTIME_DIR}"
xdg-user-dirs-update

cat >"${prova}/sessione.sh" <<'FINE'
# Nella build non c'e' il bus di sistema: GNOME Shell si accontenta di questo
export DBUS_SYSTEM_BUS_ADDRESS="${DBUS_SESSION_BUS_ADDRESS}"
# E non c'e' una scheda video. Nelle immagini Nvidia il driver, senza la sua scheda, fa cadere Xwayland e con lui
# la sessione: qui disegna Mesa con il processore, e le app X11 non servono.
export __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/50_mesa.json
gnome-shell --headless --virtual-monitor 1920x1080 --unsafe-mode --no-x11 >"${PROVA}/registro" 2>&1 &
shell=$!
chiedi() {
    gdbus call --session --dest org.gnome.Shell --object-path /org/gnome/Shell --method org.gnome.Shell.Eval "$1" 2>/dev/null
}
pronta=no
for _ in $(seq 90); do
    sleep 1
    kill -0 "${shell}" 2>/dev/null || break
    [[ "$(chiedi 'Main.layoutManager._startingUp ? "si" : "no"')" == *no* ]] && pronta=si && break
done
if [[ "${pronta}" == no ]]; then
    echo "GNOME Shell non si e' accesa. Le ultime righe del registro:"
    tail -n 40 "${PROVA}/registro"
    exit 1
fi
# Le estensioni finiscono di accendersi quando la scrivania si vede gia': si riguarda finche' non e' tutto a posto
guarda() {
    for _ in $(seq 60); do
        sleep 1
        chiedi "$(</ctx/gnome/prova-scrivania.js)" >"${PROVA}/$1"
        ! grep -q 'tutto a posto' "${PROVA}/$1" || break
    done
    cat "${PROVA}/$1"
}
tema() { gsettings set org.gnome.desktop.interface "$@"; sleep 2; }
guarda "neferos notte"
# Le icone sul desktop: messe dal Portale, che lo dice all'estensione, e devono essere le stesse. Poi via tutte
elenco() {
    chiedi "$(</ctx/gnome/prova-icone.js)" >/dev/null
    cat "${PROVA}/icone-scrivania"
}
python3 /ctx/portale.py icone >"${PROVA}/icone-portale" 2>&1 || echo "qualcosa non va" >>"${PROVA}/icone-portale"
sleep 1
elenco >"${PROVA}/icone-messe"
python3 /ctx/portale.py icone-via >/dev/null 2>&1
sleep 1
elenco >"${PROVA}/icone-tolte"
[[ -z "${FOTO}" ]] || gdbus call --session --dest org.gnome.Shell.Screenshot --object-path /org/gnome/Shell/Screenshot \
    --method org.gnome.Shell.Screenshot.Screenshot false false "${FOTO}"
# Come chi spegne "Stile scuro" nelle impostazioni rapide
tema color-scheme default
guarda "neferos giorno"
# L'altro stile: il blu lo mette neferos-aggiorna-utente, chiamato dall'estensione
tema gtk-theme WhiteSur-Chiaro
guarda "whitesur giorno"
tema color-scheme prefer-dark
guarda "whitesur notte"
tema gtk-theme NeferOS-Notte
guarda "neferos notte, ritorno"
kill "${shell}"
wait "${shell}" || true
FINE

timeout 300 dbus-run-session -- bash "${prova}/sessione.sh" 2>"${prova}/altro" || { tail -n 20 "${prova}/altro"; exit 1; }
esito=0
for ora in "neferos notte" "neferos giorno" "whitesur giorno" "whitesur notte" "neferos notte, ritorno"; do
    if [[ "$(<"${prova}/${ora}")" == *"tutto a posto, ${ora%,*}"* ]]; then
        echo "[ok]     scrivania accesa: ${ora}"
    else
        echo "[ERRORE] scrivania accesa: ${ora}" >&2
        esito=1
    fi
done
if [[ -s "${prova}/icone-messe" && ! -s "${prova}/icone-tolte" ]] && diff "${prova}/icone-portale" "${prova}/icone-messe"; then
    echo "[ok]     icone sul desktop: quelle del Portale, e si tolgono"
else
    echo "[ERRORE] icone sul desktop. Rimaste: $(tr '\n' ' ' <"${prova}/icone-tolte")" >&2
    esito=1
fi
if grep -n -A 6 -E 'JS ERROR|already disposed' "${prova}/registro" | grep 'neferos@neferion'; then
    echo "[ERRORE] l'estensione di NeferOS ha dato errori" >&2
    esito=1
fi
exit "${esito}"
