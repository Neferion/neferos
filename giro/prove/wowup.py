"""WowUp con gli addon di Wago, su KDE: nella foto del giro c'era la sua icona in alto ma non la finestra."""
import time

# Le finestre che ci sono, dette da KWin
FINESTRE = """cat >/tmp/finestre.js <<'FINE'
for (const f of workspace.windowList()) print("FINESTRA", f.resourceClass, "|", f.caption, "|", JSON.stringify(f.frameGeometry), "ridotta", f.minimized, "nascosta", f.hidden, "salta", f.skipTaskbar);
FINE
n=$(gdbus call --session --dest org.kde.KWin --object-path /Scripting --method org.kde.kwin.Scripting.loadScript /tmp/finestre.js "f$RANDOM" | tr -dc 0-9)
inizio=$(date '+%F %T'); gdbus call --session --dest org.kde.KWin --object-path /Scripting/Script$n --method org.kde.kwin.Script.run >/dev/null; sleep 1
journalctl --user --since "$inizio" --no-pager -o cat | grep FINESTRA; gdbus call --session --dest org.kde.KWin --object-path /Scripting/Script$n --method org.kde.kwin.Script.stop >/dev/null"""
AVVIA = "python3 - <<'FINE'\nimport sys\nsys.path[:0] = ['/usr/share/neferos/portale', '/usr/share/neferos/gaming-center']\nimport sistema, time\nfrom catalogo import VOCI\nsistema.avvia(VOCI['wowup'])\ntime.sleep(8)\nFINE"


def prova(pc, a):
    pc.persona("pkill -f bin/neferos-portale; true")
    pc.apri("kde-inhibit --power --screenSaver sleep infinity")
    a.racconta("installazione", pc.python("import sistema\nfrom catalogo import VOCI\nsistema.installa(sistema.in_silenzio(), VOCI['wowup'])", 600))
    for volta in range(4):
        if volta == 3:
            pc.persona("rm -rf ~/.config/WowUp")
        pc.apri(AVVIA)
        for secondi in (12, 25, 45):
            pc.foto(f"wowup-{volta + 1}-dopo-{secondi}", 12 if secondi == 12 else 13 if secondi == 25 else 20)
        a.racconta(f"finestre, volta {volta + 1}", pc.persona(FINESTRE), False)
        if volta == 0:
            # Un clic sulla sua icona, la prima del vassoio
            for evento in ([{"type": "abs", "data": {"axis": "x", "value": int(1669 / 1920 * 32767)}}, {"type": "abs", "data": {"axis": "y", "value": int(13 / 1080 * 32767)}}],
                           [{"type": "btn", "data": {"down": True, "button": "left"}}], [{"type": "btn", "data": {"down": False, "button": "left"}}]):
                pc.qmp("input-send-event", events=evento)
                time.sleep(0.2)
            pc.foto("wowup-dopo-il-clic", 5)
            a.racconta("finestre, dopo il clic", pc.persona(FINESTRE), False)
        a.racconta(f"che cosa ha scritto, volta {volta + 1}", pc.persona("tail -n 25 ~/.config/WowUp/logs/*.log | cut -c1-220"), False)
        pc.persona("pkill -f 'mount_wowup'; pkill -i wowup; sleep 3; true")
