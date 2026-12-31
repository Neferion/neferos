(() => {
    // Scrive in un file le icone che stanno sul desktop: nome, scritta e disegno. Quello che manca si vede dal confronto con il Portale
    const {GLib, Shell, St} = imports.gi, tema = new St.IconTheme();
    const strato = Main.extensionManager.lookup('neferos@neferion').stateObj._icone._strato;
    const righe = strato.get_children().map(i => {
        const c_e = tema.has_icon(i.figura.icon_name) && (!i._cosa.app || Shell.AppSystem.get_default().lookup_app(i._cosa.app));
        return `${i.id}|${i.accessible_name}|${c_e ? i.figura.icon_name : `manca ${i.figura.icon_name}`}\n`;
    });
    GLib.file_set_contents(`${GLib.getenv('PROVA')}/icone-scrivania`, strato.visible ? righe.join('') : '');
})()
