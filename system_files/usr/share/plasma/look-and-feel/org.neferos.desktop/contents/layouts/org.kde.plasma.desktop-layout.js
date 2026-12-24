// Disposizione iniziale del desktop: barra dei menu in alto, dock in basso.
// Plasma la esegue una volta sola, al primo accesso di un nuovo utente.

// --- Sfondo ---
var scrivanie = desktops();
for (var i = 0; i < scrivanie.length; i++) {
    scrivanie[i].wallpaperPlugin = "org.kde.image";
    scrivanie[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    scrivanie[i].writeConfig("Image", "file:///usr/share/wallpapers/NeferOS-Dune/");
}

// Margine fisso ai lati della barra, per non incollare logo e ora al bordo dello schermo
function margine(pannello) {
    var vuoto = pannello.addWidget("org.kde.plasma.panelspacer");
    vuoto.currentConfigGroup = ["General"];
    vuoto.writeConfig("expanding", false);
    vuoto.writeConfig("length", 8);
}

// --- Barra in alto ---
var barra = new Panel;
barra.location = "top";
barra.height = 2 * Math.round(gridUnit * 0.8);
barra.floating = false;

margine(barra);
var menu = barra.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
menu.writeConfig("icon", "neferos-symbolic");
menu.currentConfigGroup = ["Shortcuts"];
menu.writeConfig("global", "Alt+F1");

barra.addWidget("org.kde.plasma.appmenu");
barra.addWidget("org.kde.plasma.panelspacer");
barra.addWidget("org.kde.plasma.systemtray");

// Orologio su una riga sola: "gio 24 dic  00:47"
var orologio = barra.addWidget("org.kde.plasma.digitalclock");
orologio.currentConfigGroup = ["Appearance"];
orologio.writeConfig("showDate", true);
orologio.writeConfig("dateDisplayFormat", 1);
orologio.writeConfig("dateFormat", "custom");
orologio.writeConfig("customDateFormat", "ddd d MMM");
orologio.writeConfig("autoFontAndSize", false);
orologio.writeConfig("fontFamily", "Inter");
orologio.writeConfig("fontWeight", 500);
orologio.writeConfig("fontSize", 10);
margine(barra);

// --- Dock ---
var dock = new Panel;
dock.location = "bottom";
dock.alignment = "center";
dock.lengthMode = "fit";
dock.height = 2 * Math.round(gridUnit * 1.7);
dock.floating = true;
dock.hiding = "dodgewindows";

var app = dock.addWidget("org.kde.plasma.icontasks");
app.currentConfigGroup = ["General"];
app.writeConfig("launchers", [
    "preferred://filemanager",
    "preferred://browser",
    "applications:steam.desktop",
    "applications:net.lutris.Lutris.desktop",
    "applications:virt-manager.desktop",
    "applications:io.github.kolunmi.Bazaar.desktop",
    "applications:org.kde.konsole.desktop",
    "applications:systemsettings.desktop"
]);

dock.addWidget("org.kde.plasma.trash");
