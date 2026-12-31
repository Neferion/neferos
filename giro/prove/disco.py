"""Quanto si inceppa chi legge mentre qualcun altro scrive tanto: un gioco che carica mentre Steam ne scarica un altro. Con le impostazioni
di adesso Linux tiene in memoria fino a un quinto della RAM prima di scrivere davvero, e due quinti con il profilo Prestazioni, poi scrive
tutto insieme. Si prova con un tetto, su btrfs compresso, che e' quello che mette il nostro installatore.

Il disco e' un secondo disco, scritto davvero e non nella memoria del computer di GitHub, e va come un SSD SATA: cosi' la velocita' non balla."""
import subprocess

DISCO = "/mnt/giro/misura.raw"
PEZZI = ("-drive", f"if=none,id=misura,format=raw,file={DISCO},cache=none,aio=native,throttling.bps-total=500000000,throttling.iops-total=60000",
         "-device", "virtio-blk-pci,drive=misura,serial=misura")
subprocess.run(f"[ -e {DISCO} ] || {{ dd if=/dev/zero of={DISCO} bs=4M count=4500 oflag=direct status=none; dd if={DISCO} of=/dev/null bs=4M count=1000 iflag=direct 2>&1 | tail -1; }}", shell=True)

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
        for _ in range(5000): f.write(meta)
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
for _ in range(200): leggi()
da_solo, tempi = statistics.mean(tempi), []
threading.Thread(target=scrive, daemon=True).start()
while not fine.is_set() and len(tempi) < 60000: leggi(); time.sleep(0.004)
os.unlink(SCRIVE); t = sorted(tempi)
print(f"legge: da solo {da_solo:.1f} ms, media {statistics.mean(t):.1f} ms, 95% sotto {t[int(len(t) * .95)]:.0f}, il peggiore {t[-1]:.0f} | sopra i 100 ms: {sum(x > 100 for x in t)} volte su {len(t)}"
      f" | 5 GB: dice finito dopo {scritto.get('finge', 0):.1f} s, sul disco dopo {scritto.get('davvero', 0):.1f} s")
'''
COME = (("come adesso", "sysctl -qw vm.dirty_ratio=20 vm.dirty_background_ratio=10"),
        ("come adesso, profilo Prestazioni", "sysctl -qw vm.dirty_ratio=40 vm.dirty_background_ratio=10"),
        ("256 MB, e 64 in secondo piano", "sysctl -qw vm.dirty_bytes=268435456 vm.dirty_background_bytes=67108864"),
        ("512 MB, e 128 in secondo piano", "sysctl -qw vm.dirty_bytes=536870912 vm.dirty_background_bytes=134217728"))
# Con un SSD SATA cosi', su ext4 il tetto non serve: il peggio passa da 250 a 200 ms, ma in media si aspetta di piu', 56 ms invece di 44
FORMATO = {"btrfs": "mkfs.btrfs -qf {d} && udevadm settle && mount -t btrfs -o compress=zstd:1,discard=async {d} /run/misura"}


def prova(pc, a):
    pc.persona("pkill -f bin/neferos-portale; true")
    pc.root("systemctl stop uupd.timer uupd.service; cat >/run/disco.py; mkdir -p /run/misura", CODICE)
    disco = "/dev/disk/by-id/virtio-misura"
    for nome_disco, comando in FORMATO.items():
        a.racconta(f"il disco {nome_disco}", pc.root(comando.format(d=disco) + " && findmnt /run/misura", tempo=300))
        if pc.root("mountpoint -q /run/misura")[0]:
            continue
        for giro in range(6):
            # Ogni volta si comincia da un'altra: la prima della fila non deve avere un vantaggio
            for nome, come in COME[giro % 4:] + COME[:giro % 4]:
                a.racconta(f"{nome_disco}, giro {giro + 1}, {nome}", pc.root(f"{come}; python3 /run/disco.py /run/misura", tempo=900), False)
        pc.root("umount /run/misura; blkdiscard -f " + disco + "; true", tempo=300)
