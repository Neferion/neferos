"""I profili di energia: ognuno deve portare il suo profilo di tuned, e in tutti ci deve essere il nostro tetto a quello che aspetta di andare sul
disco. In fondo, da dove li prende."""

CAMBIA = "busctl set-property net.hadess.PowerProfiles /net/hadess/PowerProfiles net.hadess.PowerProfiles ActiveProfile s"


def prova(pc, a):
    a.racconta("come li conosce", pc.root("grep -vE '^(#|$)' /etc/tuned/ppd.conf; echo; echo DI PARTENZA; grep performance= /usr/etc/tuned/ppd.conf; ls -laZ /etc/tuned /usr/etc/tuned; "
                                          "cat /etc/tuned/active_profile /etc/tuned/ppd_base_profile; ls /usr/lib/tuned/profiles | grep -E 'bazzite|neferos'"), False)
    a.racconta("i profili", pc.root(
        f"esito=0; for p in balanced performance power-saver balanced; do {CAMBIA} $p; sleep 4; "
        "echo \"$p: $(tuned-adm active | sed 's/.*: //'), $(sysctl -n vm.dirty_bytes vm.dirty_background_bytes | paste -sd' ')\"; "
        "[ \"$(sysctl -n vm.dirty_bytes)\" = 268435456 ] || esito=1; done; exit $esito"))
    a.racconta("che cosa dicono", pc.root("journalctl -b -u tuned -u tuned-ppd --no-pager -o short-monotonic | tail -40; busctl tree net.hadess.PowerProfiles; systemctl status tuned-ppd --no-pager | head -5; "
                                         "grep -rl 'performance' /etc/tuned /run/tuned 2>/dev/null"), False)
