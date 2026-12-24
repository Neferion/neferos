// Chi ha già un utente ha già il suo dock, e Plasma non rilegge la disposizione iniziale.
// Qui il Gaming Center si mette accanto a Lutris. Plasma esegue questo file una volta sola per
// utente: chi poi lo toglie dal dock non se lo ritrova.
const nostro = "applications:org.neferos.GamingCenter.desktop";
const vicino = "applications:net.lutris.Lutris.desktop";

for (const pannello of panels()) {
    for (const widget of pannello.widgets()) {
        if (widget.type !== "org.kde.plasma.icontasks") {
            continue;
        }
        widget.currentConfigGroup = ["General"];
        const fissate = String(widget.readConfig("launchers", "")).split(",").filter(voce => voce);
        const posto = fissate.indexOf(vicino);
        if (posto < 0 || fissate.includes(nostro)) {
            continue;
        }
        fissate.splice(posto + 1, 0, nostro);
        widget.writeConfig("launchers", fissate);
        widget.reloadConfig();
    }
}
