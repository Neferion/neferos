"""La pagina Internet dell'installatore con un Wi-Fi vero, fatto dal kernel: la password sbagliata e quella giusta, una rete aperta da cui non si
esce, una che non si fa vedere, il Wi-Fi spento, nessuna scheda e poi il cavo che si attacca. Gira nella NeferOS installata perche' e' molto piu'
svelto della ISO: il desktop, NetworkManager e i permessi sono gli stessi. Tutta l'installazione la prova iso/prova.py."""
import json
import time
from pathlib import Path

QUI = Path(__file__).resolve().parents[2]
INSTALLATORE = QUI / "iso/live/shared/usr"
# Oltre alla scheda da cui passa la prova: quella da cui il router finto va su Internet, e il cavo che la persona attacca alla fine
PEZZI = ["-netdev", "user,id=fuori,net=10.0.3.0/24", "-device", "virtio-net-pci,netdev=fuori,mac=52:54:00:00:03:01",
         "-netdev", "user,id=cavo,net=10.0.4.0/24", "-device", "virtio-net-pci,netdev=cavo,id=presa,mac=52:54:00:00:04:01"]
PASSWORD = "diamante2026"

# Quattro radio: wlan0 e' quella del PC, le altre stanno in un posto a parte e fanno tre router
RETE = r"""
set -x
di() { grep -l "$1" /sys/class/net/*/address | cut -d/ -f5; }
qui=$(di 52:54:00:12:34:56) fuori=$(di 52:54:00:00:03:01)
modprobe mac80211_hwsim radios=4; sleep 2
ip netns add router
for n in 1 2 3; do nmcli dev set wlan$n managed no; iw phy "$(cat /sys/class/net/wlan$n/phy80211/name)" set netns name router; done
nmcli dev set "$fuori" managed no; ip link set "$fuori" netns router
# La scheda da cui passa la prova resta accesa, ma NetworkManager non la vede: per lui il cavo non c'e'
nmcli dev set "$qui" managed no; sleep 1; ip link set "$qui" up; ip addr replace 10.0.2.15/24 dev "$qui"
nsenter --net=/run/netns/router bash -x -c '
    ip link set lo up; ip addr add 10.0.3.15/24 dev '"$fuori"'; ip link set '"$fuori"' up; ip route add default via 10.0.3.2; sysctl -qw net.ipv4.ip_forward=1
    for n in 1 2 3; do ip addr add 192.168.7$n.1/24 dev wlan$n; done
    nft add table ip casa; nft "add chain ip casa dopo { type nat hook postrouting priority 100; }"; nft add rule ip casa dopo oifname '"$fuori"' masquerade
    nft "add chain ip casa passa { type filter hook forward priority 0; }"; nft add rule ip casa passa iifname wlan2 drop
    dnsmasq --conf-file=/dev/null --no-resolv --server=10.0.3.3 --bind-dynamic --except-interface=lo --interface=wlan1 --interface=wlan2 --interface=wlan3 \
        --dhcp-range=192.168.71.10,192.168.71.99,1h --dhcp-range=192.168.72.10,192.168.72.99,1h --dhcp-range=192.168.73.10,192.168.73.99,1h \
        --dhcp-leasefile=/run/router.dhcp --pid-file=/run/router.pid
'
chiave='key_mgmt=WPA-PSK proto=RSN pairwise=CCMP group=CCMP psk="PASSWORD"'
printf 'network={\nssid="CasaMia"\nmode=2\nfrequency=2437\n%s\n}\n' "$(tr ' ' '\n' <<<"$chiave")" >/run/wlan1.conf
printf 'network={\nssid="Ospiti del bar"\nmode=2\nfrequency=2412\nkey_mgmt=NONE\n}\n' >/run/wlan2.conf
printf 'network={\nssid="Segreta"\nmode=2\nfrequency=2462\nignore_broadcast_ssid=1\n%s\n}\n' "$(tr ' ' '\n' <<<"$chiave")" >/run/wlan3.conf
ip -br addr; nmcli dev; nsenter --net=/run/netns/router curl -sS -m 9 -o /dev/null -w 'il router esce: %{http_code}\n' http://fedoraproject.org/static/hotspot.txt
""".replace("PASSWORD", PASSWORD)
ROUTER = "nsenter --net=/run/netns/router "
ACCENDI = ROUTER + "wpa_supplicant -B -i {0} -D nl80211 -c /run/{0}.conf -P /run/{0}.pid -f /run/{0}.txt; sleep 2; " + ROUTER + "iw dev {0} info | grep -E 'ssid|type'; tail -5 /run/{0}.txt"
SPEGNI = "kill $(cat /run/{0}.pid); sleep 1"
# Un router spento resta nell'elenco finche' non si e' cercato qualche volta senza trovarlo
RICERCA = "; for n in 1 2 3 4; do nmcli dev wifi rescan; sleep 4; done; nmcli -t -f SSID,SECURITY,SIGNAL dev wifi list"
RETI = "nmcli -t -f NAME,TYPE,DEVICE con show; for f in /etc/NetworkManager/system-connections/*; do echo \"$f\"; grep -E '^(ssid|psk|psk-flags|permissions|key-mgmt|hidden)' \"$f\"; done; nmcli networking connectivity check"
CHIUDI = "pkill -f bin/neferos-portale; pkill -f libexec/neferos-internet; rm -f /tmp/neferos-internet.json /tmp/esito; true"


def pagina(pc, nome, lingua="", aspetta=6):
    """Apre la pagina, e si segna con che numero esce."""
    pc.apri(f"{'LANGUAGE=' + lingua + ' ' if lingua else ''}/usr/libexec/neferos-internet >/tmp/internet.txt 2>&1; echo $? >/tmp/esito")
    pc.fuori_dai_piedi()
    pc.foto(nome, aspetta)


def esito(pc):
    return pc.persona("cat /tmp/esito /tmp/neferos-internet.json /tmp/internet.txt 2>/dev/null; true")[1]


def prova(pc, a):
    pc.qmp("set_link", name="presa", up=False)
    pc.persona(CHIUDI)
    pc.apri("gnome-session-inhibit --inhibit idle sleep infinity" if a.GNOME else "kde-inhibit --power --screenSaver sleep infinity")
    # /usr si puo' solo leggere: ci si appoggia sopra un foglio, che sparisce spegnendo
    a.racconta("i file dell'installatore", pc.root("mkdir -p /run/foglio/{sopra,lavoro} && mount -t overlay -o lowerdir=/usr,upperdir=/run/foglio/sopra,workdir=/run/foglio/lavoro foglio /usr && "
                                                   "mkdir -p /usr/share/neferos/installatore /usr/share/anaconda"))
    for file in ("libexec/neferos-internet", "libexec/neferos-aggiorna", "libexec/neferos-edizione", "share/neferos/installatore/inglese.json"):
        a.racconta(file, pc.root(f"cat >/usr/{file}; chmod 755 /usr/{file}; restorecon /usr/{file}", (INSTALLATORE / file).read_text()))
    # Come se la ISO fosse di qualche giorno fa: le manca un pezzo su cinque
    a.racconta("la versione della ISO", pc.root("""echo 'bootc --source-imgref=containers-storage:x --target-imgref=ghcr.io/neferion/neferos:testing' >/usr/share/anaconda/interactive-defaults.ks
        skopeo inspect --raw docker://ghcr.io/neferion/neferos:testing | python3 -c 'import json, sys; print(json.dumps({"app": 0, "pezzi": {s["digest"][7:]: [["x"], 0, s["size"], 0] for n, s in enumerate(json.load(sys.stdin)["layers"]) if n % 5}}))' \\
            >/usr/share/neferos/installazione.json; wc -c /usr/share/neferos/installazione.json"""))
    a.racconta("quanto c'è da scaricare", pc.persona("time /usr/libexec/neferos-aggiorna --quanto", 240))
    pc.root("cat >/run/rete.sh", RETE)
    # Dalla chiavetta SELinux guarda e basta
    pc.root("setenforce 0; systemd-run --no-block --unit=rete-finta -p Type=oneshot -p RemainAfterExit=yes bash /run/rete.sh; sleep 20", tempo=60)
    time.sleep(5)
    a.racconta("la rete finta", pc.root("journalctl -u rete-finta --no-pager -o cat | tail -40"))

    a.racconta("CasaMia", pc.root(ACCENDI.format("wlan1")))
    pagina(pc, "scegli", aspetta=14)
    pc.clic(960, 518)
    pc.foto("password", 3)
    pc.scrivi("sbagliata")
    pc.tasti("ret")
    pc.foto("mi-collego", 3)
    pc.foto("password-sbagliata", 25)
    a.racconta("dopo la password sbagliata", pc.root(RETI))
    pc.scrivi(PASSWORD)
    pc.foto("password-giusta", 1)
    pc.tasti("ret")
    pc.foto("collegato", 14)
    salvate = a.racconta("dopo quella giusta", pc.root(RETI))
    if salvate.count("CasaMia:") != 1 or f"psk={PASSWORD}" not in salvate or "sbagliata" in salvate or not salvate.endswith("full"):
        a.difetti.append("CasaMia: la rete salvata non è quella giusta")
    pc.foto("collegato-e-contato", 30)
    pc.tasti("ret")
    time.sleep(2)
    detto = esito(pc)
    print("esce con", detto, flush=True)
    if not detto.startswith("0") or '"aggiorna": true' not in detto or '"sistema"' not in detto:
        a.difetti.append(f"la pagina, collegata, finisce così: {detto}")
    pagina(pc, "gia-collegato-in-inglese", "en", 20)
    pc.clic(675, 804)
    time.sleep(2)
    if not esito(pc).startswith("10"):
        a.difetti.append(f"Annulla non annulla: {esito(pc)}")

    a.racconta("via CasaMia, c'è il bar", pc.root("nmcli con delete CasaMia; " + SPEGNI.format("wlan1") + "; " + ACCENDI.format("wlan2") + RICERCA))
    pc.persona(CHIUDI)
    pagina(pc, "bar", aspetta=22)
    pc.clic(960, 518)
    pc.foto("bar-non-si-esce", 20)
    a.racconta("al bar", pc.root(RETI))
    pc.tasti("ret")
    time.sleep(2)
    if not esito(pc).startswith("0") or '"aggiorna": false' not in esito(pc):
        a.difetti.append(f"dal bar, senza Internet, finisce così: {esito(pc)}")

    a.racconta("una rete che non si fa vedere", pc.root("nmcli con delete 'Ospiti del bar'; " + SPEGNI.format("wlan2") + "; " + ACCENDI.format("wlan3") + RICERCA))
    pc.persona(CHIUDI)
    pagina(pc, "nessuna-rete", aspetta=25)
    pc.clic(960, 518)
    pc.foto("altra-rete", 3)
    for lettera in "Segreta":
        pc.tasti(*(("shift", lettera.lower()) if lettera.isupper() else (lettera,)))
    pc.tasti("tab")
    pc.scrivi(PASSWORD)
    pc.foto("altra-rete-scritta", 1)
    pc.tasti("ret")
    pc.foto("altra-rete-collegata", 25)
    if "Segreta:" not in a.racconta("la segreta", pc.root(RETI)):
        a.difetti.append("la rete nascosta non si collega")
    pc.persona(CHIUDI)

    a.racconta("Wi-Fi spento", pc.root("nmcli con delete Segreta; nmcli radio wifi off; sleep 2; nmcli radio"))
    pagina(pc, "wifi-spento")
    pc.clic(960, 620)
    pc.foto("wifi-acceso", 8)
    a.racconta("dopo averlo acceso", pc.root("nmcli radio wifi | grep -x enabled"))
    pc.persona(CHIUDI)

    a.racconta("senza scheda Wi-Fi", pc.root("for n in 1 2 3; do kill $(cat /run/wlan$n.pid) 2>/dev/null; done; modprobe -r mac80211_hwsim; sleep 2; nmcli dev"))
    pagina(pc, "senza-niente")
    pc.qmp("set_link", name="presa", up=True)
    pc.foto("attaccato-il-cavo", 15)
    pc.tasti("ret")
    time.sleep(2)
    print("col cavo esce con", esito(pc), flush=True)
    if '"aggiorna": true' not in esito(pc):
        a.difetti.append(f"col cavo finisce così: {esito(pc)}")
