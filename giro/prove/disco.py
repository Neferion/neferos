"""Quanto si inceppa chi legge mentre qualcun altro scrive tanto: un gioco che carica mentre Steam ne scarica un altro. Con le impostazioni
di adesso Linux tiene in memoria fino a un quinto della RAM prima di scrivere davvero, e poi scrive tutto insieme. Si prova con un tetto, su
ext4 e su btrfs compresso, che e' quello che mette il nostro installatore."""

CODICE = r'''
import mmap, os, random, statistics, sys, threading, time
dove = sys.argv[1]
LEGGE, SCRIVE = dove + "/prova-legge", dove + "/prova-scrive"
meta = os.urandom(1 << 19) + bytes(1 << 19)  # si comprime a meta', come i file veri di un gioco che non e' gia' compresso
if not os.path.exists(LEGGE):
    blocco = os.urandom(1 << 20)
    with open(LEGGE, "wb", 0) as f:
        for _ in range(2000): f.write(blocco)
        os.fsync(f.fileno())
os.sync(); open("/proc/sys/vm/drop_caches", "w").write("3")
fine, tempi, scritto = threading.Event(), [], {}
def scrive():
    inizio = time.time()
    with open(SCRIVE, "wb", 0) as f:
        for _ in range(4000): f.write(meta)
        scritto["finge"] = time.time() - inizio
        os.fsync(f.fileno())
    scritto["davvero"] = time.time() - inizio
    fine.set()
spazio = mmap.mmap(-1, 131072)
f = os.open(LEGGE, os.O_RDONLY | os.O_DIRECT)
def leggi():
    inizio = time.perf_counter()
    os.preadv(f, [spazio], random.randrange(2000 * 8) * 131072)
    tempi.append((time.perf_counter() - inizio) * 1000)
threading.Thread(target=scrive, daemon=True).start()
while not fine.is_set() and len(tempi) < 60000: leggi(); time.sleep(0.004)
os.unlink(SCRIVE); t = sorted(tempi)
print(f"legge: media {statistics.mean(t):.1f} ms, 99% sotto {t[int(len(t) * .99)]:.0f}, il peggiore {t[-1]:.0f} | sopra i 100 ms: {sum(x > 100 for x in t)} volte su {len(t)}"
      f" | 4 GB: dice finito dopo {scritto.get('finge', 0):.1f} s, sul disco dopo {scritto.get('davvero', 0):.1f} s")
'''
COME = (("come adesso", "sysctl -qw vm.dirty_ratio=20 vm.dirty_background_ratio=10"),
        ("256 MB, e 64 in secondo piano", "sysctl -qw vm.dirty_bytes=268435456 vm.dirty_background_bytes=67108864"),
        ("512 MB, e 128 in secondo piano", "sysctl -qw vm.dirty_bytes=536870912 vm.dirty_background_bytes=134217728"))


def prova(pc, a):
    pc.persona("pkill -f bin/neferos-portale; true")
    pc.root("systemctl stop uupd.timer uupd.service; cat >/run/disco.py", CODICE)
    a.racconta("un disco btrfs come quello dell'installatore", pc.root(
        "fallocate -l 14G /var/btrfs.img && d=$(losetup --find --show --direct-io=on /var/btrfs.img) && mkfs.btrfs -q $d && mkdir -p /run/btrfs && mount -o compress=zstd:1,discard=async $d /run/btrfs && findmnt /run/btrfs", tempo=300))
    for giro in range(4):
        for dove, nome_disco in (("/var/home", "ext4"), ("/run/btrfs", "btrfs")):
            for nome, comando in COME:
                a.racconta(f"{nome_disco}, giro {giro + 1}, {nome}", pc.root(f"{comando}; python3 /run/disco.py {dove}", tempo=900), False)
