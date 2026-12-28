#!/usr/bin/env bash
# "Riavvia in Windows" con una scheda madre finta: trova la voce giusta, la mette e la toglie dal prossimo avvio, e nel menu
# dei programmi compare solo se Windows c'e'. Lo lancia verifica-comune.sh.
set -euo pipefail
prova=$(mktemp -d)
trap 'rm -r "${prova}"' EXIT
export PATH="${prova}:${PATH}" XDG_DATA_HOME="${prova}/dati" PROVA="${prova}"
nostro=/usr/libexec/neferos-windows
voce="${XDG_DATA_HOME}/applications/org.neferos.Windows.desktop"

cat >"${prova}/scheda" <<'FINE'
BootCurrent: 0001
BootOrder: 0001,000A,0000
Boot0000* Windows Boot Manager	HD(1,GPT)
Boot0001* Fedora	HD(1,GPT)
Boot000A* Windows Boot Manager	HD(2,GPT)/File(\EFI\MICROSOFT\BOOT\BOOTMGFW.EFI)
FINE
cat >"${prova}/efibootmgr" <<'FINE'
#!/usr/bin/bash
if (($# > 0)); then echo "$*" >>"${PROVA}/detto"; else cat "${PROVA}/scheda"; fi
FINE
chmod +x "${prova}/efibootmgr"

# Due Windows: vale quello che la scheda madre prova per primo
[[ "$("${nostro}" c-e)" == 000A ]]
"${nostro}" prossimo
"${nostro}" prossimo no
[[ "$(<"${prova}/detto")" == $'--quiet --bootnext 000A\n--quiet --delete-bootnext' ]]

"${nostro}" menu
desktop-file-validate "${voce}"
test -s "/usr/share/icons/hicolor/scalable/apps/$(sed -n 's/^Icon=//p' "${voce}").svg"
echo NoDisplay=true >>"${voce}" # chi la nasconde non se la ritrova
"${nostro}" menu
grep -q '^NoDisplay=true' "${voce}"

sed -i '/Windows/d' "${prova}/scheda"
"${nostro}" menu
[[ ! -e "${voce}" ]]
if "${nostro}" c-e; then exit 1; fi
