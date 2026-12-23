#!/usr/bin/env bash
# Aspetto in stile macOS per KDE Plasma 6. Temi WhiteSur di Vince Liuice (GPL-3.0).
set -euo pipefail

# Commit fissati: la build di domani usa gli stessi file di quella di oggi.
KDE_COMMIT=cf4df59ce91004f7ea39358b1b8ff917d5c329f7
ICONE_COMMIT=73d8040da51a9ed74e47c7366e7e9ff437601a5c
CURSORI_COMMIT=e190baf618ed95ee217d2fd45589bd309b37672b

scarica() {
    local nome="$1" commit="$2" dir="/tmp/$1"
    git init -q "${dir}"
    git -C "${dir}" fetch -q --depth 1 "https://github.com/vinceliuice/${nome}.git" "${commit}"
    git -C "${dir}" checkout -q FETCH_HEAD
}

# Motore che disegna pulsanti, menu e finestre delle app Qt
dnf5 install -y kvantum

scarica WhiteSur-kde "${KDE_COMMIT}"
scarica WhiteSur-icon-theme "${ICONE_COMMIT}"
scarica WhiteSur-cursors "${CURSORI_COMMIT}"

export HOME=/tmp/casa
mkdir -p "${HOME}"

(cd /tmp/WhiteSur-kde && bash ./install.sh)
(cd /tmp/WhiteSur-icon-theme && bash ./install.sh --kde-plasma --dest /usr/share/icons)
(cd /tmp/WhiteSur-cursors && bash ./install.sh)

# Le varianti "Liquid" puntano a cursori, icone e temi che non esistono: via dalla lista.
rm -rf /usr/share/plasma/look-and-feel/com.github.vinceliuice.WhiteSurLiquid*
# Sfondi del tema: usiamo quello di Bazzite, in attesa del nostro.
rm -rf /usr/share/wallpapers/WhiteSur*

# L'opzione --kde-plasma lascia il logo Apple in diverse cartelle. Lo sostituiamo ovunque
# con il nostro simbolo.
simbolo=/ctx/system_files/usr/share/icons/hicolor/scalable/apps/neferos-symbolic.svg
find /usr/share/icons/WhiteSur* -name 'start-here*' -type f -exec cp "${simbolo}" {} \;
find /usr/share/icons/WhiteSur* \( -name 'folder-apple*' -o -name 'safari.svg' \) -delete
for tema in WhiteSur WhiteSur-light WhiteSur-dark; do
    find "/usr/share/icons/${tema}" -xtype l -delete
    gtk-update-icon-cache -f -t "/usr/share/icons/${tema}"
done

# I nostri file: tema globale, disposizione dei pannelli, comandi
cp -R /ctx/system_files/. /
gtk-update-icon-cache -f -t /usr/share/icons/hicolor

# Le decorazioni SVG hanno due motori. Il v2 e' nativo; il primo passa da QML.
tema=/usr/share/plasma/look-and-feel/org.neferos.desktop/contents/defaults
plugin=/usr/lib64/qt6/plugins/org.kde.kdecoration3
if [[ -e "${plugin}/org.kde.kwin.aurorae.v2.so" ]]; then
    sed -i 's/^library=.*/library=org.kde.kwin.aurorae.v2/' "${tema}"
fi

# Tema predefinito per i nuovi utenti. Bazzite e Fedora lo impostano in file diversi:
# aggiorniamo /etc/xdg e ogni altro file che contiene gia' la chiave.
mapfile -t globali < <(grep -rl --include=kdeglobals '^LookAndFeelPackage' /etc/xdg /usr/share/kde-settings 2>/dev/null || true)
globali+=(/etc/xdg/kdeglobals)
for file in "${globali[@]}"; do
    kwriteconfig6 --file "${file}" --group KDE --key LookAndFeelPackage org.neferos.desktop
done

# Finestre che si riducono "a lampada" verso il dock
kwriteconfig6 --file /etc/xdg/kwinrc --group Plugins --key magiclampEnabled true
kwriteconfig6 --file /etc/xdg/kwinrc --group Plugins --key squashEnabled false
chmod 0644 /etc/xdg/kdeglobals /etc/xdg/kwinrc
