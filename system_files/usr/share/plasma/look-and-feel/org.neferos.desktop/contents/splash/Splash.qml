/*
    Schermata di caricamento di NeferOS: l'anello del logo si chiude, poi il diamante respira
    finche' il desktop non e' pronto.

    SPDX-FileCopyrightText: 2026 Neferion & Claude AI
    SPDX-License-Identifier: Apache-2.0
*/

import QtQuick
import QtQuick.Window
import org.kde.kirigami as Kirigami

Rectangle {
    id: root
    color: "#03071a"

    // Plasma scrive qui il passo dell'avvio. L'anello non lo segue: gli ultimi passi arrivano
    // un attimo prima della chiusura e resterebbe sempre aperto.
    property int stage

    // Da 0 a 1: quanta parte dell'anello e' gia' disegnata
    property real avanzamento: 0
    onAvanzamentoChanged: anello.requestPaint()

    property bool partita: false
    function parti() {
        if (partita) {
            return;
        }
        partita = true;
        entrata.start();
    }

    // Si parte dal primo fotogramma sullo schermo, non da quando il programma si carica
    Connections {
        target: root.Window.window
        enabled: !root.partita
        function onFrameSwapped() {
            root.parti();
        }
    }
    Timer {
        interval: 500
        running: !root.partita
        onTriggered: root.parti()
    }

    SequentialAnimation {
        id: entrata

        ParallelAnimation {
            NumberAnimation {
                target: logo
                property: "opacity"
                to: 1
                duration: Kirigami.Units.veryLongDuration
                easing.type: Easing.OutQuad
            }
            NumberAnimation {
                target: root
                property: "avanzamento"
                to: 1
                duration: Kirigami.Units.veryLongDuration * 2
                easing.type: Easing.InOutSine
            }
        }
        ScriptAction {
            // Con le animazioni spente nelle impostazioni il diamante resta fermo
            script: respiro.running = Kirigami.Units.longDuration > 1
        }
    }

    Item {
        id: logo
        anchors.centerIn: parent
        width: Kirigami.Units.gridUnit * 8
        height: width
        opacity: 0

        // Le misure sono quelle di neferos-logo.svg, disegnato su 256 punti
        readonly property real scala: width / 256

        Canvas {
            id: anello
            anchors.fill: parent

            onPaint: {
                const ctx = getContext("2d");
                const centro = 128 * logo.scala;
                const raggio = 100 * logo.scala;
                const inizio = -50 * Math.PI / 180; // dove brilla il diamante nello sfondo Eclisse

                ctx.reset();
                ctx.lineWidth = 24 * logo.scala;

                ctx.strokeStyle = "rgba(255, 231, 176, 0.10)";
                ctx.beginPath();
                ctx.arc(centro, centro, raggio, 0, 2 * Math.PI);
                ctx.stroke();

                const oro = ctx.createLinearGradient(60 * logo.scala, 30 * logo.scala, 196 * logo.scala, 226 * logo.scala);
                oro.addColorStop(0, "#ffe7b0");
                oro.addColorStop(0.5, "#f0b455");
                oro.addColorStop(1, "#c27a22");
                ctx.strokeStyle = oro;
                ctx.beginPath();
                ctx.arc(centro, centro, raggio, inizio, inizio + 2 * Math.PI * root.avanzamento);
                ctx.stroke();
            }
        }

        Image {
            id: diamante
            anchors.fill: parent
            source: "images/diamante.svg"
            sourceSize: Qt.size(width, height)
        }
    }

    SequentialAnimation {
        id: respiro
        loops: Animation.Infinite

        OpacityAnimator {
            target: diamante
            from: 1
            to: 0.45
            duration: Kirigami.Units.veryLongDuration * 2
            easing.type: Easing.InOutSine
        }
        OpacityAnimator {
            target: diamante
            from: 0.45
            to: 1
            duration: Kirigami.Units.veryLongDuration * 2
            easing.type: Easing.InOutSine
        }
    }
}
