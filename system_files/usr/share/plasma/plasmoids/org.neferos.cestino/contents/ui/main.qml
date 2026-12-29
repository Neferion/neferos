/*
    Cestino di NeferOS: quello di Plasma, in una barra, e' una sagoma bianca. Questo fa le stesse cose e
    nel dock mostra l'icona vera, vuota o piena, grande come quelle accanto. I testi sono quelli di Plasma.

    SPDX-FileCopyrightText: 2026 Neferion & Claude AI
    SPDX-License-Identifier: Apache-2.0
*/

pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Layouts

import org.kde.draganddrop as DragDrop
import org.kde.kcmutils as KCMUtils
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root

    readonly property string testi: "plasma_applet_org.kde.plasma.trash"
    readonly property int quanti: contenuto.item?.quanti ?? 0

    function apri() {
        // Senza il suo pezzo il cestino si apre lo stesso, ma il sistema chiede prima con che cosa
        if (contenuto.item)
            contenuto.item.apri();
        else
            Qt.openUrlExternally("trash:/");
    }

    Plasmoid.title: i18ndc(testi, "@title the name of the Trash widget", "Trash")
    Plasmoid.icon: quanti > 0 ? "user-trash-full" : "user-trash"
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    // Come i programmi del dock usa tutta l'altezza: i margini della barra lo lascerebbero grande un terzo
    Plasmoid.constraintHints: Plasmoid.CanFillArea
    toolTipSubText: quanti > 0 ? i18ndcp(testi, "@info:status The trash contains this many items in it", "One item", "%1 items", quanti)
                               : i18ndc(testi, "@info:status The trash is empty", "Empty")

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: i18ndc(root.testi, "@action:inmenu Open the trash", "Open")
            icon.name: "document-open-symbolic"
            onTriggered: root.apri()
        },
        PlasmaCore.Action {
            text: i18ndc(root.testi, "@action:inmenu Empty the trash", "Empty")
            icon.name: "trash-empty-symbolic"
            enabled: root.quanti > 0
            onTriggered: contenuto.item.svuota()
        },
        PlasmaCore.Action {
            text: i18ndc(root.testi, "@action:inmenu", "Trash Settings…")
            icon.name: "configure-symbolic"
            onTriggered: KCMUtils.KCMLauncher.openSystemSettings("kcm_trash")
        }
    ]
    Component.onCompleted: Plasmoid.removeInternalAction("configure")

    // Caricato a parte: se una nuova versione di Plasma lo rompe, il cestino resta al suo posto nel dock
    Loader {
        id: contenuto
        source: "Contenuto.qml"
    }

    preferredRepresentation: fullRepresentation
    fullRepresentation: MouseArea {
        id: area

        // Lo stesso spazio di ogni programma nel dock, e la stessa misura
        Layout.minimumWidth: Plasmoid.formFactor === PlasmaCore.Types.Horizontal ? height : 0
        Layout.minimumHeight: Plasmoid.formFactor === PlasmaCore.Types.Vertical ? width : 0

        activeFocusOnTab: true
        hoverEnabled: true
        Accessible.name: Plasmoid.title
        Accessible.description: root.toolTipSubText
        Accessible.role: Accessible.Button
        Accessible.onPressAction: root.apri()
        Keys.onReturnPressed: root.apri()
        Keys.onEnterPressed: root.apri()
        Keys.onSpacePressed: root.apri()
        onClicked: root.apri()

        DragDrop.DropArea {
            id: sopra

            property bool pronto: false

            anchors.fill: parent
            preventStealing: true
            onDragEnter: event => pronto = contenuto.item !== null && event.mimeData.hasUrls
            onDragLeave: pronto = false
            onDrop: event => {
                pronto = false;
                if (event.mimeData.hasUrls)
                    contenuto.item?.butta(event);
            }

            Kirigami.Icon {
                anchors.centerIn: parent
                width: Math.round(Math.min(parent.width, parent.height) * 8 / 9)
                height: width
                roundToIconSize: false
                source: Plasmoid.icon
                active: area.containsMouse || sopra.pronto
            }
        }

        PlasmaCore.ToolTipArea {
            anchors.fill: parent
            mainText: Plasmoid.title
            subText: root.toolTipSubText
        }
    }
}
