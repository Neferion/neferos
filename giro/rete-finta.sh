#!/bin/bash
# Un Wi-Fi fatto dal kernel, senza nessuna scheda e nessun router: lo usano il giro (prove/internet.py) e la prova della ISO.
#     rete-finta.sh prepara PASSWORD FUORI [QUI]    le radio: wlan0 e' quella del PC, le altre stanno in un posto a parte e fanno tre router
#     rete-finta.sh accendi|spegni wlan1...         wlan1 e' CasaMia, wlan2 «Ospiti del bar», aperta, e wlan3 Segreta, che non si fa vedere
# FUORI e' l'indirizzo della scheda da cui i router vanno su Internet. QUI quello della scheda da cui passa la prova, se NetworkManager non deve
# sapere che c'e': da lontano senza quella non ci si arriverebbe piu'
set -x
router() { nsenter --net=/run/netns/router "$@"; }
quale() { grep -l "$1" /sys/class/net/*/address | cut -d/ -f5; }

# La chiavetta ha il kernel di Fedora, che questo modulo lo tiene da parte
modulo() {
    local k v r; k=$(uname -r) v=${k%%-*} r=${k#*-} r=${r%.*}
    mkdir -p /run/hwsim
    (cd /run/hwsim && curl -sSfL "https://kojipkgs.fedoraproject.org/packages/kernel/$v/$r/x86_64/kernel-modules-internal-$k.rpm" | rpm2cpio | cpio -idm --quiet '*mac80211_hwsim*')
    modprobe mac80211; insmod "$(find /run/hwsim -name 'mac80211_hwsim.ko*')" radios=4
}

prepara() {
    local password=$1 fuori qui=${3:+$(quale "$3")} n
    fuori=$(quale "$2")
    modprobe mac80211_hwsim radios=4 || modulo; sleep 2
    ip netns add router
    for n in 1 2 3; do nmcli dev set wlan$n managed no; iw phy "$(cat /sys/class/net/wlan$n/phy80211/name)" set netns name router; done
    nmcli dev set "$fuori" managed no; ip link set "$fuori" netns router
    if [ "$qui" ]; then
        # NetworkManager riparte perche' altrimenti si ricorda che da li' si usciva, e direbbe che Internet c'e' anche senza nessuna rete
        mkdir -p /run/NetworkManager/conf.d; printf '[keyfile]\nunmanaged-devices=interface-name:%s\n' "$qui" >/run/NetworkManager/conf.d/90-prova.conf
        sysctl -qw "net.ipv6.conf.$qui.disable_ipv6=1"; systemctl restart NetworkManager; sleep 4
        ip link set "$qui" up; ip addr replace 10.0.2.15/24 dev "$qui"; ip route del default dev "$qui"; ip route
    fi
    router ip link set lo up
    router ip addr add 10.0.3.15/24 dev "$fuori"; router ip link set "$fuori" up; router ip route add default via 10.0.3.2; router sysctl -qw net.ipv4.ip_forward=1
    for n in 1 2 3; do router ip addr add 192.168.7$n.1/24 dev wlan$n; done
    router nft "add table ip casa; add chain ip casa dopo { type nat hook postrouting priority 100; }; add rule ip casa dopo oifname $fuori masquerade"
    # Dal bar non si esce: ci pensa chi prova a farci comparire la pagina per entrare
    router nft "add table ip bar; add chain ip bar passa { type filter hook forward priority 0; }; add rule ip bar passa iifname wlan2 drop"
    router dnsmasq --conf-file=/dev/null --no-resolv --server=10.0.3.3 --bind-dynamic --except-interface=lo --interface=wlan1 --interface=wlan2 --interface=wlan3 \
        --dhcp-range=192.168.71.10,192.168.71.99,1h --dhcp-range=192.168.72.10,192.168.72.99,1h --dhcp-range=192.168.73.10,192.168.73.99,1h \
        --dhcp-leasefile=/run/router.dhcp --pid-file=/run/router.pid
    local chiave="key_mgmt=WPA-PSK\nproto=RSN\npairwise=CCMP\ngroup=CCMP\npsk=\"$password\""
    printf "network={\nssid=\"CasaMia\"\nmode=2\nfrequency=2437\n$chiave\n}\n" >/run/wlan1.conf
    printf 'network={\nssid="Ospiti del bar"\nmode=2\nfrequency=2412\nkey_mgmt=NONE\n}\n' >/run/wlan2.conf
    printf "network={\nssid=\"Segreta\"\nmode=2\nfrequency=2462\nignore_broadcast_ssid=1\n$chiave\n}\n" >/run/wlan3.conf
    ip -br addr; nmcli dev; router curl -sS -m 9 -o /dev/null -w 'il router esce: %{http_code}\n' http://fedoraproject.org/static/hotspot.txt
}

fai=$1; shift
case $fai in
prepara) prepara "$@" ;;
accendi) for n; do router wpa_supplicant -B -i "$n" -D nl80211 -c "/run/$n.conf" -P "/run/$n.pid" -f "/run/$n.txt"; sleep 2; router iw dev "$n" info | grep -E 'ssid|type'; tail -5 "/run/$n.txt"; done ;;
spegni) for n; do kill "$(cat "/run/$n.pid")"; done; sleep 1 ;;
esac
