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
Timeout: 1 seconds
BootOrder: 0001,0002,000A,0000
Boot0000* Windows Boot Manager	HD(1,GPT)/\EFI\Microsoft\Boot\bootmgfw.efi57494e444f5753
Boot0001* Fedora	HD(1,GPT,3f1f9b5e-0000-4c1b-9f0e-000000000001,0x800,0x12c000)/\EFI\fedora\shimx64.efi
Boot0002* Windows Boot Manager	HD(1,GPT,3f1f9b5e-0000-4c1b-9f0e-000000000002,0x800,0x32000)/\EFI\Microsoft\Boot\bootmgfw.efi
Boot000A* Avvio	VenHw(99e275e7-75a0-4b37-a2e6-c5385e6c00cb)/\EFI\MICROSOFT\BOOT\BOOTMGFW.EFI
FINE
cat >"${prova}/efibootmgr" <<'FINE'
#!/usr/bin/bash
(($# > 0)) || { cat "${PROVA}/scheda"; exit; }
echo "$*" >>"${PROVA}/detto"
sed -i '/^BootNext:/d' "${PROVA}/scheda"
[[ "$2" != --bootnext ]] || sed -i "1i BootNext: $3" "${PROVA}/scheda"
FINE
chmod +x "${prova}/efibootmgr"

# Tre Windows. Il primo non c'e' piu', perche' la sua partizione non esiste: vale il secondo che la scheda madre proverebbe
[[ "$("${nostro}" c-e)" == 000A ]]
"${nostro}" prossimo
"${nostro}" prossimo no
[[ "$(<"${prova}/detto")" == $'--quiet --bootnext 000A\n--quiet --delete-bootnext' ]]
# Un aggiornamento del firmware prenota il prossimo avvio allo stesso modo: il suo non si tocca
sed -i '1i BootNext: 0005' "${prova}/scheda"
esito=0
"${nostro}" prossimo || esito=$?
"${nostro}" prossimo no
((esito == 3)) && grep -qx 'BootNext: 0005' "${prova}/scheda" && [[ "$(wc -l <"${prova}/detto")" == 2 ]]

"${nostro}" menu
desktop-file-validate "${voce}"
test -s "/usr/share/icons/hicolor/256x256/apps/$(sed -n 's/^Icon=//p' "${voce}").png"
echo NoDisplay=true >>"${voce}" # chi la nasconde non se la ritrova
"${nostro}" menu
grep -q '^NoDisplay=true' "${voce}"

# Resta solo quello cancellato
sed -i '/^Boot000[0A]/d' "${prova}/scheda"
"${nostro}" menu
[[ ! -e "${voce}" ]]
if "${nostro}" c-e; then exit 1; fi
