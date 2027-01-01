/*
    Orologio di NeferOS: data e ora su una riga, grandi come i menu della barra. In una barra
    alta, come quella in stile Windows, la data va sotto l'ora.

    Quello di Plasma ricava la dimensione del testo dai millimetri del monitor: su un 4K
    o su un portatile diventa piu' grande di tutto il resto.

    SPDX-FileCopyrightText: 2026 Neferion & Claude AI
    SPDX-License-Identifier: Apache-2.0
*/

pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Layouts

import org.kde.kcmutils as KCMUtils
import org.kde.kirigami as Kirigami
import org.kde.plasma.clock
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root

    readonly property var lingua: Qt.locale()
    // Dove il mese si scrive prima del giorno, l'ordine si inverte
    readonly property string formatoData: {
        const breve = lingua.dateFormat(Locale.ShortFormat);
        return breve.indexOf("M") < breve.indexOf("d") ? "ddd MMM d" : "ddd d MMM";
    }
    readonly property string testoData: lingua.toString(orologio.dateTime, formatoData)
    readonly property string testoOra: lingua.toString(orologio.dateTime, lingua.timeFormat(Locale.ShortFormat))
    readonly property string testoGiorno: lingua.toString(orologio.dateTime, lingua.dateFormat(Locale.ShortFormat).replace(/y+/, "yyyy"))
    readonly property bool verticale: Plasmoid.formFactor === PlasmaCore.Types.Vertical

    preferredRepresentation: compactRepresentation
    toolTipMainText: lingua.toString(orologio.dateTime, "dddd")
    toolTipSubText: lingua.toString(orologio.dateTime, lingua.dateFormat(Locale.LongFormat))

    Clock {
        id: orologio
    }

    // Anche questo a parte: se un giorno Plasma cambia, l'orologio resta
    Loader {
        source: "Batteria.qml"
    }

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: i18nd("plasma_applet_org.kde.plasma.digitalclock", "Adjust Date and Time…")
            icon.name: "clock"
            onTriggered: KCMUtils.KCMLauncher.openSystemSettings("kcm_clock")
        }
    ]

    compactRepresentation: MouseArea {
        id: barra

        property bool eraAperto: false
        // In una barra alta, come quella sola in basso, la data sta sotto l'ora. Conta la barra intera: l'altezza che arriva qui e' gia'
        // senza i suoi margini, che sono larghi, e due righe possono entrarci un po'
        readonly property real barraIntera: Window.height
        readonly property bool dueRighe: !root.verticale && barraIntera >= Kirigami.Units.gridUnit * 2.2
        // Il margine a destra sta dentro l'orologio: cosi' risponde anche un clic nell'angolo dello schermo
        readonly property int margine: Kirigami.Units.largeSpacing

        Layout.minimumWidth: root.verticale ? 0 : testo.implicitWidth + Kirigami.Units.smallSpacing + margine
        Layout.maximumWidth: root.verticale ? Infinity : Layout.minimumWidth
        Layout.minimumHeight: root.verticale ? testo.implicitHeight + Kirigami.Units.smallSpacing * 2 : 0

        activeFocusOnTab: true
        hoverEnabled: true
        Accessible.name: testo.text
        Accessible.role: Accessible.Button
        Accessible.onPressAction: root.expanded = !root.expanded
        Keys.onReturnPressed: root.expanded = !root.expanded
        Keys.onSpacePressed: root.expanded = !root.expanded

        onPressed: eraAperto = root.expanded
        onClicked: root.expanded = !eraAperto

        PlasmaComponents.Label {
            id: testo
            anchors {
                verticalCenter: parent.verticalCenter
                right: root.verticale ? undefined : parent.right
                rightMargin: barra.margine
                horizontalCenter: root.verticale ? parent.horizontalCenter : undefined
            }
            text: root.verticale ? root.testoOra : barra.dueRighe ? root.testoOra + "\n" + root.testoGiorno : root.testoData + " " + root.testoOra
            textFormat: Text.PlainText
            horizontalAlignment: barra.dueRighe ? Text.AlignRight : Text.AlignHCenter
            // Due righe in tre quarti della barra: Inter ne prende una ogni 1,21 volte la misura delle lettere, e un punto sono 4/3 di pixel
            font.pointSize: barra.dueRighe ? Math.min(Kirigami.Theme.defaultFont.pointSize, Math.floor(barra.barraIntera * 0.76 / 2.42) * 0.75) : Kirigami.Theme.defaultFont.pointSize
            font.weight: barra.dueRighe ? Font.Normal : Font.Medium
            font.features: ({ "tnum": 1 })
        }
    }

    fullRepresentation: Item {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 18
        Layout.minimumHeight: Kirigami.Units.gridUnit * 19
        Layout.preferredWidth: Layout.minimumWidth
        Layout.preferredHeight: Layout.minimumHeight

        // Caricato a parte: se una nuova versione di Plasma lo rompe, l'ora resta al suo posto
        Loader {
            id: calendario
            anchors.fill: parent
            anchors.margins: Kirigami.Units.smallSpacing
            source: "Calendario.qml"
            onLoaded: item.today = Qt.binding(() => orologio.dateTime)
        }

        Connections {
            target: root
            function onExpandedChanged() {
                calendario.item?.resetToToday();
            }
        }
    }
}
