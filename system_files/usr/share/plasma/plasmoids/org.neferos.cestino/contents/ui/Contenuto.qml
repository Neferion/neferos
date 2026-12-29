/*
    Quello che c'e' nel cestino, con la cartella che Plasma usa per la scrivania: la stessa conferma prima
    di svuotare, le stesse regole per buttare.

    SPDX-FileCopyrightText: 2026 Neferion & Claude AI
    SPDX-License-Identifier: Apache-2.0
*/

import QtQuick

import org.kde.private.desktopcontainment.folder as Plasma

Item {
    id: contenuto

    property int quanti: 0

    function apri() {
        Plasma.AppLauncher.openUrl("trash:/");
    }

    function svuota() {
        cartella.action("emptyTrash").trigger();
    }

    function butta(cose) {
        cartella.dropCwd(cose);
    }

    Plasma.FolderModel {
        id: cartella

        function conta() {
            contenuto.quanti = rowCount();
        }

        url: "trash:/"
        showHiddenFiles: true
        onListingCompleted: conta()
        onRowsInserted: conta()
        onRowsRemoved: conta()
        onModelReset: conta()
    }
}
