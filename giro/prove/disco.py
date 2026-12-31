"""Quanto si inceppa chi legge mentre qualcun altro scrive tanto: un gioco che carica mentre Steam ne scarica un altro. Con le impostazioni
di adesso Linux tiene in memoria fino a un quinto della RAM prima di scrivere davvero, e poi scrive tutto insieme. Si prova anche con un tetto."""

CODICE = r'''
import mmap, os, random, statistics, sys, threading, time
LEGGE, SCRIVE = "/var/home/prova-legge", "/var/home/prova-scrive"
if not os.path.exists(LEGGE):
    blocco = os.urandom(1 << 20)
    with open(LEGGE, "wb", 0) as f:
        for _ in range(3000): f.write(blocco)
        os.fsync(f.fileno())
os.sync(); open("/proc/sys/vm/drop_caches", "w").write("3")
fine, tempi, scritto = threading.Event(), [], {}
def scrive():
    blocco, inizio = os.urandom(1 << 20), time.time()
    with open(SCRIVE, "wb", 0) as f:
        for _ in range(4000): f.write(blocco)
        scritto["finge"] = time.time() - inizio
        os.fsync(f.fileno())
    scritto["davvero"] = time.time() - inizio
    fine.set()
spazio = mmap.mmap(-1, 131072)
f = os.open(LEGGE, os.O_RDONLY | os.O_DIRECT)
def leggi():
    inizio = time.perf_counter()
    os.preadv(f, [spazio], random.randrange(3000 * 8) * 131072)
    tempi.append((time.perf_counter() - inizio) * 1000)
for _ in range(400): leggi(); time.sleep(0.004)
calmo, tempi[:] = sorted(tempi), []
threading.Thread(target=scrive, daemon=True).start()
while not fine.is_set() and len(tempi) < 60000: leggi(); time.sleep(0.004)
os.unlink(SCRIVE); t = sorted(tempi)
print(f"da solo: 99% sotto {calmo[int(len(calmo) * .99)]:.1f} ms | mentre scrive: media {statistics.mean(t):.1f}, 99% sotto {t[int(len(t) * .99)]:.1f}, 99,9% sotto {t[int(len(t) * .999)]:.1f}, il peggiore {t[-1]:.0f} ms"
      f" | 4 GB: dice finito dopo {scritto.get('finge', 0):.1f} s, sul disco dopo {scritto.get('davvero', 0):.1f} s")
'''
COME = (("come adesso", "sysctl -qw vm.dirty_bytes=0 vm.dirty_background_bytes=0; sysctl -qw vm.dirty_ratio=20 vm.dirty_background_ratio=10"),
        ("256 MB, e 64 in secondo piano", "sysctl -qw vm.dirty_bytes=268435456 vm.dirty_background_bytes=67108864"),
        ("1 GB, e 256 MB in secondo piano", "sysctl -qw vm.dirty_bytes=1073741824 vm.dirty_background_bytes=268435456"))


def prova(pc, a):
    pc.persona("pkill -f bin/neferos-portale; true")
    pc.root("systemctl stop uupd.timer uupd.service; cat >/run/disco.py", CODICE)
    for giro in range(4):
        for nome, comando in COME:
            a.racconta(f"disco, giro {giro + 1}, {nome}", pc.root(f"{comando}; python3 /run/disco.py", tempo=900), False)
