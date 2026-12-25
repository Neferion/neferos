(() => {
    const problemi = [], barra = Main.panel, voci = barra.statusArea;
    const guarda = (cosa, vero) => vero || problemi.push(cosa);
    const gestore = Main.extensionManager;
    for (const nome of global.settings.get_strv('enabled-extensions')) {
        const una = gestore.lookup(nome);
        guarda(`${nome} non accesa: ${una?.error || (una ? `stato ${una.state}` : 'manca')}`, una?.state === 1);
    }
    const nostra = gestore.lookup('neferos@neferion')?.stateObj;
    const ora = nostra?._foglio?.split(/[-.]/)[0];
    guarda(`colori: ${nostra?._foglio}`, nostra?._foglio === `${ora}-oro.css`);
    guarda('panoramica aperta', !Main.overview.visible && Main.sessionMode.hasOverview);
    guarda('ora non a destra', barra._rightBox.contains(voci.dateMenu.container));
    guarda('logo o nome app fuori posto', barra._leftBox.contains(voci.LogoMenu.container) && barra._leftBox.contains(voci['neferos-app'].container));
    guarda('pillola Panoramica ancora in vista', !voci.activities.container.visible);
    guarda(`barra alta ${barra.height}`, barra.height === 28);
    const riquadro = voci.quickSettings.menu.box.get_theme_node().get_background_color();
    guarda(`menu di colore ${riquadro.to_string()}`, ora === 'notte' ? riquadro.blue > riquadro.red + 15 : riquadro.red > 240 && riquadro.red > riquadro.blue);
    const dock = gestore.lookup('dash-to-dock@micxgx.gmail.com')?.stateObj;
    guarda('dock', !!dock && Main.layoutManager.uiGroup.get_children().some(a => a.name === 'dashtodockContainer'));
    const aspetto = new (imports.gi.Gio.Settings)({schema_id: 'org.gnome.desktop.interface'});
    const attesi = ora === 'notte' ? ['WhiteSur-dark', 'NeferOS-Notte'] : ['WhiteSur-light', 'NeferOS-Giorno'];
    guarda('temi di icone e app', aspetto.get_string('icon-theme') === attesi[0] && aspetto.get_string('gtk-theme') === attesi[1]);
    return problemi.length ? problemi.join('; ') : `tutto a posto, ${ora}`;
})()
