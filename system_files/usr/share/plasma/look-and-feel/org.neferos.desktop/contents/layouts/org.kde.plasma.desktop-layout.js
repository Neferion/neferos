// Disposizione iniziale del desktop: barra dei menu in alto, dock in basso.
// Plasma la esegue una volta sola, al primo accesso di un nuovo utente.

// --- Sfondo ---
var scrivanie = desktops();
for (var i = 0; i < scrivanie.length; i++) {
    scrivanie[i].wallpaperPlugin = "org.kde.image";
    scrivanie[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    scrivanie[i].writeConfig("Image", "file:///usr/share/wallpapers/NeferOS-Dune/");
}

// --- Barra in alto ---
var barra = new Panel;
barra.location = "top";
barra.height = 2 * Math.round(gridUnit * 0.8);
barra.floating = false;

// Margine a sinistra del logo, per non incollarlo al bordo. A destra ci pensa l'orologio.
var margine = barra.addWidget("org.kde.plasma.panelspacer");
margine.currentConfigGroup = ["General"];
margine.writeConfig("expanding", false);
margine.writeConfig("length", 8);

var menu = barra.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
menu.writeConfig("icon", "neferos-symbolic");
menu.currentConfigGroup = ["Shortcuts"];
menu.writeConfig("global", "Alt+F1");

barra.addWidget("org.kde.plasma.appmenu");
barra.addWidget("org.kde.plasma.panelspacer");
barra.addWidget("org.kde.plasma.systemtray");

// Data e ora su una riga: "gio 24 dic 00:47". L'orologio e' nostro, vedi il suo main.qml
barra.addWidget("org.neferos.orologio");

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
    "applications:org.neferos.GamingCenter.desktop",
    "applications:virt-manager.desktop",
    "applications:io.github.kolunmi.Bazaar.desktop",
    "applications:org.kde.konsole.desktop",
    "applications:systemsettings.desktop"
]);

// Il cestino e' nostro: quello di Plasma, in una barra, e' una sagoma bianca
dock.addWidget("org.neferos.cestino");
