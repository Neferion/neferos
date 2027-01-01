// La barra come su Windows: una sola, in basso, con il menu a sinistra e l'ora a destra. La mette il Portale (barra.py) al posto della barra in alto e
// del dock, e le app fissate gliele da' lui: sono quelle che c'erano prima.
const barra = new Panel;
barra.location = "bottom";
barra.lengthMode = "fill";
barra.height = 2 * Math.ceil(gridUnit * 1.25);
barra.floating = false;

const menu = barra.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
menu.writeConfig("icon", "neferos-symbolic");
menu.currentConfigGroup = ["Shortcuts"];
menu.writeConfig("global", "Alt+F1");

barra.addWidget("org.kde.plasma.icontasks");
barra.addWidget("org.kde.plasma.marginsseparator");
barra.addWidget("org.kde.plasma.systemtray");
// Il nostro orologio, che in una barra alta mette la data sotto l'ora
barra.addWidget("org.neferos.orologio");
barra.addWidget("org.kde.plasma.showdesktop");
