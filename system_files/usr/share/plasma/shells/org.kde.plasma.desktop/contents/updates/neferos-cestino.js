// Il cestino del dock diventa quello di NeferOS, che mostra la sua icona invece di una sagoma bianca.
// Come per il Gaming Center, Plasma esegue questo file una volta sola per utente. Si tocca solo quello
// in fondo al dock, dove lo mette NeferOS: chi lo ha spostato o aggiunto altrove lo ritrova dov'era.
for (const pannello of panels()) {
    const pezzi = pannello.widgets();
    const ultimo = pezzi[pezzi.length - 1];
    if (ultimo?.type === "org.kde.plasma.trash" && pezzi.some(pezzo => pezzo.type === "org.kde.plasma.icontasks")) {
        ultimo.remove();
        pannello.addWidget("org.neferos.cestino");
    }
}
