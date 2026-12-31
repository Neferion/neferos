"""Quanto pesa il sistema quando nessuno lo usa: accensione, memoria, processore, servizi, disco. Lo chiama giro.py --esame.

Vale anche per le immagini di Bazzite: lo stesso esame, sullo stesso PC virtuale, dice che cosa è nostro e che cosa c'era già.
"""
import base64
import re
import statistics
import time

# Memoria: la parte di ogni processo che è davvero sua, più la sua fetta di quella in comune (PSS). Sommata, è quella vera
MEMORIA = r"""
import collections, pathlib, re
conto, quanti = collections.Counter(), collections.Counter()
for p in pathlib.Path("/proc").glob("[0-9]*"):
    try:
        pss = int(re.search(r"^Pss:\s+(\d+)", (p / "smaps_rollup").read_text(), re.M)[1])
        riga = (p / "cmdline").read_bytes().split(b"\0"); nome = (p / "comm").read_text().strip()
        chi = pathlib.Path(riga[0].decode(errors="replace")).name if riga[0] else nome
        if re.match(r"python|bash|sh$|gjs|qml", chi) and len(riga) > 1:
            chi += " " + " ".join(pathlib.Path(a.decode(errors="replace")).name for a in riga[1:4] if a and not a.startswith(b"-"))[:60]
        gruppo = (p / "cgroup").read_text().strip().rsplit("/", 1)[-1]
    except (OSError, TypeError, IndexError):
        continue
    conto[chi, gruppo] += pss; quanti[chi, gruppo] += 1
print(f"in tutto {sum(conto.values()) / 1024:.0f} MB in {sum(quanti.values())} processi")
for (chi, gruppo), k in conto.most_common(45):
    print(f"{k / 1024:7.1f} MB  x{quanti[chi, gruppo]}  {chi}  [{gruppo}]")
"""
# Processore: chi lavora e chi si sveglia mentre non succede niente
FERMO = r"""
import pathlib, re, time, os
def leggi():
    tutti = {}
    for p in pathlib.Path("/proc").glob("[0-9]*"):
        try:
            s = (p / "stat").read_text(); nome = s[s.index("(") + 1:s.rindex(")")]; campi = s[s.rindex(")") + 2:].split()
            sveglie = sum(int(re.search(r"^voluntary_ctxt_switches:\s+(\d+)", (t / "status").read_text(), re.M)[1]) for t in (p / "task").iterdir())
            tutti[p.name] = (nome, int(campi[11]) + int(campi[12]), sveglie)
        except (OSError, TypeError, ValueError):
            pass
    return tutti
def cpu():
    v = [int(x) for x in open("/proc/stat").readline().split()[1:]]; return sum(v), v[3] + v[4]
def dischi():
    return sum(int(r.split()[9]) for r in open("/proc/diskstats") if re.search(r" (vda|nvme\dn1|sda) ", r)) // 2
a, ta, ia, da = leggi(), *cpu(), dischi(); inizio = time.time(); time.sleep(120); b, tb, ib, db = leggi(), *cpu(), dischi(); durata = time.time() - inizio
print(f"processore occupato: {100 * (1 - (ib - ia) / (tb - ta)):.2f}% di quattro core; scritti sul disco {db - da} kB in {durata:.0f} s")
righe = [((b[p][1] - a[p][1]) / os.sysconf("SC_CLK_TCK") / durata * 100, (b[p][2] - a[p][2]) / durata, b[p][0], p) for p in b if p in a and a[p][0] == b[p][0]]
for c, s, nome, p in sorted(righe, key=lambda r: (-r[0], -r[1]))[:22]:
    print(f"{c:6.2f}% di un core  {s:7.1f} risvegli al secondo  {nome} ({p})")
print("nati e morti nel frattempo:", len(set(b) - set(a)), "nuovi,", len(set(a) - set(b)), "finiti")
# Dei tre che si svegliano di piu', quale parte lo fa
def fili(p):
    d = {}
    for t in pathlib.Path("/proc", p, "task").iterdir():
        try: d[t.name] = ((t / "comm").read_text().strip(), int(re.search(r"^voluntary_ctxt_switches:\s+(\d+)", (t / "status").read_text(), re.M)[1]))
        except (OSError, TypeError): pass
    return d
tre = [p for c, s, nome, p in sorted(righe, key=lambda r: -r[1]) if not nome.startswith(("kworker", "rcu"))][:3]
prima = {p: fili(p) for p in tre}; time.sleep(20)
for p in tre:
    dopo = fili(p)
    print(b[p][0] + ":", ", ".join(f"{dopo[t][0]} {(dopo[t][1] - prima[p][t][1]) / 20:.1f}/s" for t in sorted(dopo, key=lambda t: prima[p].get(t, (0, 0))[1] - dopo[t][1])[:6] if t in prima[p]))
"""
IMPOSTAZIONI = r"""
cat /proc/cmdline
for v in vm.swappiness vm.max_map_count vm.vfs_cache_pressure vm.dirty_bytes vm.dirty_background_bytes vm.dirty_ratio vm.page-cluster vm.compaction_proactiveness vm.watermark_boost_factor vm.watermark_scale_factor \
    kernel.split_lock_mitigate kernel.nmi_watchdog kernel.sched_autogroup_enabled kernel.sched_cfs_bandwidth_slice_us fs.inotify.max_user_watches fs.inotify.max_user_instances fs.file-max net.core.default_qdisc net.ipv4.tcp_congestion_control \
    net.ipv4.tcp_mtu_probing kernel.unprivileged_userns_clone kernel.perf_event_paranoid; do printf '%s = %s\n' $v "$(sysctl -n $v 2>&1 | head -1)"; done
for f in /sys/kernel/mm/transparent_hugepage/{enabled,defrag,shmem_enabled} /sys/kernel/mm/lru_gen/{enabled,min_ttl_ms} /sys/module/zswap/parameters/enabled /sys/block/vda/queue/scheduler; do echo "$f: $(cat $f 2>/dev/null)"; done
zramctl; swapon --show; ls -la /dev/ntsync 2>&1; lsmod | grep -E 'ntsync|kvm|tcp_bbr'; ulimit -Hn; ulimit -Sn
systemctl show -P DefaultLimitNOFILE -P DefaultTimeoutStopUSec; tuned-adm active 2>&1 | head -2
for u in scx scx_loader ananicy-cpp irqbalance thermald power-profiles-daemon tuned tuned-ppd earlyoom systemd-oomd gamemoded; do printf '%s: %s %s\n' $u "$(systemctl is-enabled $u 2>&1 | tail -1)" "$(systemctl is-active $u 2>&1 | tail -1)"; done
"""
DISCO = r"""
echo "sistema: $(du -xsh /usr 2>/dev/null | cut -f1) in /usr, $(du -xsh /var 2>/dev/null | cut -f1) in /var, $(du -sh /var/lib/flatpak 2>/dev/null | cut -f1) di Flatpak, $(rpm -qa | wc -l) pacchetti"
rpm -qa --qf '%{SIZE} %{NAME}\n' | sort -rn | head -70 | awk '{printf "%7.0f MB  %s\n", $1/1048576, $2}'
echo; flatpak list --system --columns=application,size,origin 2>/dev/null | cat
echo; du -xm --max-depth=2 /usr 2>/dev/null | sort -rn | head -40
"""


# Quanto ci mettono la schermata di accesso ad arrivare e la scrivania ad aprirsi, in secondi dall'accensione del kernel
TEMPI = r"""
da() { systemctl "${@:3}" show -P "$2TimestampMonotonic" "$1"; }
echo "tempi $(da display-manager.service ActiveEnter) $(da graphical.target ActiveEnter)"
"""
SESSIONE = r"""
da() { systemctl "${@:3}" show -P "$2TimestampMonotonic" "$1"; }
echo "sessione $(( ($(da SERVIZIO ActiveEnter --user -M UTENTE@) - $(da user@1000.service ActiveEnter)) / 1000 )) ms"
"""
# Le impostazioni della memoria da mettere a confronto: come adesso, e come consiglia il kernel a chi scambia in memoria compressa
MEMORIE = (("come adesso", "sysctl -qw vm.swappiness=60 vm.page-cluster=3; echo 0 >/sys/kernel/mm/lru_gen/min_ttl_ms"),
           ("swappiness 180, una pagina alla volta", "sysctl -qw vm.swappiness=180 vm.page-cluster=0; echo 0 >/sys/kernel/mm/lru_gen/min_ttl_ms"),
           ("swappiness 100, una pagina alla volta", "sysctl -qw vm.swappiness=100 vm.page-cluster=0; echo 0 >/sys/kernel/mm/lru_gen/min_ttl_ms"),
           ("swappiness 60, una pagina alla volta", "sysctl -qw vm.swappiness=60 vm.page-cluster=0; echo 0 >/sys/kernel/mm/lru_gen/min_ttl_ms"),
           ("180, una pagina, e un secondo protetto", "sysctl -qw vm.swappiness=180 vm.page-cluster=0; echo 1000 >/sys/kernel/mm/lru_gen/min_ttl_ms"))


def pressione(pc, racconta, programma):
    """Un gioco finto con un browser finto dietro, e meno memoria di quella che vorrebbero. Tre giri a rotazione per ogni impostazione."""
    with open(programma, "rb") as f:
        codice = base64.b64encode(f.read()).decode()
    pc.root("base64 -d >/run/pressione; chmod 0755 /run/pressione; systemctl stop uupd.timer uupd.service; "
            # Quando la memoria manca per davvero chiude il programma piu' grosso, cioe' proprio quello che misura
            "systemctl stop systemd-oomd.socket systemd-oomd.service", codice)
    for giro in range(3):
        for nome, comando in MEMORIE:
            # Si parte sempre da capo: niente nello scambio, niente file in memoria
            pc.root("swapoff -a; sync; echo 3 >/proc/sys/vm/drop_caches; systemctl start dev-zram0.swap || swapon -a", tempo=200)
            racconta(f"memoria, giro {giro + 1}, {nome}", pc.root(f"{comando}; /run/pressione 5400 1800 4200 60 || echo finito male; free -m | tail -2; zramctl --output NAME,DATA,COMPR | tail -1", tempo=300), False)


SENZA_DISCHI = "grep -v '[.]device$'"


def accensioni(pc, gnome, utente, racconta, entra, aspetta, quante=6):
    """Lo riaccende piu' volte: una sola dipende troppo da che cosa stava facendo in quel momento il computer che lo ospita."""
    trovati = []
    for n in range(quante):
        pc.root("systemctl reboot")
        time.sleep(12)
        aspetta(pc, "systemctl is-active --quiet graphical.target", 420, "la fine dell'accensione")
        time.sleep(12)
        trovati.append([int(n) / 1e6 for n in re.search(r"tempi (\d+) (\d+)", pc.root(TEMPI)[1]).groups()])
        print(f"    accensione {n + 1}: schermata di accesso a {trovati[-1][0]:.1f} s, finita a {trovati[-1][1]:.1f} s", flush=True)
    print("ACCENSIONE, mediana di", quante, ": schermata di accesso", f"{statistics.median(t[0] for t in trovati):.1f} s, tutto finito {statistics.median(t[1] for t in trovati):.1f} s")
    racconta("chi ci mette di piu', ultima accensione", pc.root(f"systemd-analyze blame --no-pager | {SENZA_DISCHI} | head -45"), False)
    racconta("che cosa aspetta che cosa", pc.root("systemd-analyze critical-chain --no-pager | tail -n +4 | head -40; systemd-analyze critical-chain --no-pager systemd-tmpfiles-setup.service display-manager.service | tail -n +4 | head -60"), False)
    entra(pc)
    racconta("la scrivania", pc.root(SESSIONE.replace("SERVIZIO", "org.gnome.Shell@user.service" if gnome else "plasma-plasmashell.service").replace("UTENTE", utente)), False)


def esame(pc, gnome, utente, racconta, entra, aspetta):
    # L'aggiornamento di ogni giorno non deve partire proprio adesso
    pc.root("systemctl stop uupd.timer uupd.service")
    chiudi = "pkill -f 'bin/neferos-portale|yafti'; true"
    pc.persona(chiudi)
    # Come lo trova una persona che ha appena fatto l'accesso e guarda la scrivania: si lascia finire quello che parte da solo
    time.sleep(240)
    pc.persona(chiudi)
    pc.foto("fermo")
    for titolo, comando in (
            ("accensione", f"systemd-analyze; systemd-analyze critical-chain --no-pager | head -40; systemd-analyze blame --no-pager | {SENZA_DISCHI} | head -40"),
            ("accensione, la sessione", f"runuser -u {utente} -- env XDG_RUNTIME_DIR=/run/user/1000 bash -c 'systemd-analyze --user; systemd-analyze --user blame --no-pager | head -40'"),
            ("memoria", "free -m; sync; echo 3 >/proc/sys/vm/drop_caches; free -m"),
            ("memoria, chi la usa", f"python3 -I - <<'FINE'\n{MEMORIA}\nFINE"),
            ("fermo per due minuti", f"python3 -I - <<'FINE'\n{FERMO}\nFINE"),
            ("servizi accesi", f"systemctl list-units --type=service --state=running --no-legend --no-pager --plain; echo; systemctl --user -M {utente}@ list-units --type=service --state=running --no-legend --no-pager --plain"),
            ("servizi che partono da soli", "systemctl list-unit-files --state=enabled --no-legend --no-pager; echo; ls /etc/xdg/autostart /usr/share/autostart 2>/dev/null"),
            ("appuntamenti", f"systemctl list-timers --all --no-pager; systemctl --user -M {utente}@ list-timers --all --no-pager"),
            ("impostazioni", IMPOSTAZIONI),
            ("disco", DISCO)):
        racconta(titolo, pc.root(comando, tempo=300), False)
    inizio = time.time()
    pc.root("systemctl reboot")
    while pc.root("true", tempo=5)[0] == 0 and time.time() - inizio < 200:
        time.sleep(1)
    racconta("spegnimento", (0, f"la porta si è chiusa dopo {time.time() - inizio:.0f} s"))
    aspetta(pc, "systemctl is-active --quiet graphical.target", 420, "la riaccensione")
    racconta("lo spegnimento di prima", pc.root("journalctl -b -1 --no-pager -o short-monotonic | grep -iE 'stop job|timed out|Killing process|SIGKILL' | tail -20; "
                                                "journalctl -b -1 --no-pager -o short-monotonic | grep -E 'Stopped|Stopping|Reached target.*(Shutdown|Reboot)|Shutting down' | tail -5"), False)
    accensioni(pc, gnome, utente, racconta, entra, aspetta)


# Pezzi che partono sempre, anche per chi non li usa: quanto si guadagna se non partono. Le prove si sommano, una sull'altra
PROVE = (
    ("come adesso", "true"),
    ("senza Input Remapper", "systemctl disable --now input-remapper.service; ln -sf /dev/null /etc/udev/rules.d/99-input-remapper.rules"),
    ("e senza Cardwire", "systemctl disable --now cardwired.service"),
    ("e senza la tastiera di Plasma", "[ ! -e /usr/bin/plasma-keyboard ] || { mkdir -p /etc/xdg; kwriteconfig6 --file /etc/xdg/kwinrc --group Wayland --key InputMethod ''; "
                                      "runuser -u UTENTE -- kwriteconfig6 --file kwinrc --group Wayland --key InputMethod ''; }"),
    ("e senza systemd-nsresourced", "systemctl mask systemd-nsresourced.socket systemd-nsresourced.service"),
)
QUANTA = r"""free -m | awk 'NR == 2 {print "memoria usata " $3 " MB"}'; python3 -I - <<'FINE'
import pathlib, re
somma = 0
for p in pathlib.Path("/proc").glob("[0-9]*/smaps_rollup"):
    try: somma += int(re.search(r"^Pss:\s+(\d+)", p.read_text(), re.M)[1])
    except (OSError, TypeError): pass  # processi del kernel, o finiti nel frattempo
print("somma dei processi", somma // 1024, "MB")
FINE"""


def prove(pc, gnome, utente, racconta, entra, aspetta):
    pc.root("systemctl disable uupd.timer; systemctl stop uupd.timer uupd.service")
    for nome, comando in PROVE:
        racconta(f"PROVA: {nome}", pc.root(comando.replace("UTENTE", utente)), False)
        accensioni(pc, gnome, utente, racconta, entra, aspetta, 5)
        pc.persona("pkill -f 'bin/neferos-portale|yafti'; true")
        time.sleep(100)
        racconta(f"{nome}: a riposo", pc.root("sync; echo 3 >/proc/sys/vm/drop_caches; " + QUANTA), False)
