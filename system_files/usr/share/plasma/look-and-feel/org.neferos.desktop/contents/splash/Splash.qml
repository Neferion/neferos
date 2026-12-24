/*
    Schermata di caricamento di NeferOS: l'anello del logo si chiude man mano che il desktop parte.

    SPDX-FileCopyrightText: 2026 Neferion & Claude AI
    SPDX-License-Identifier: Apache-2.0
*/

import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    id: root
    color: "#03071a"

    // Plasma aumenta questo numero a ogni passo dell'avvio: parte da 3, a 6 chiude la schermata
    property int stage
    readonly property int ultimoPasso: 5

    // Da 0 a 1: quanta parte dell'anello e' gia' disegnata
    property real avanzamento: Math.min(stage, ultimoPasso) / ultimoPasso
    Behavior on avanzamento {
        NumberAnimation {
            duration: Kirigami.Units.veryLongDuration * 2
            easing.type: Easing.InOutSine
        }
    }
    onAvanzamentoChanged: anello.requestPaint()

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
            anchors.fill: parent
            source: "images/diamante.svg"
            sourceSize: Qt.size(width, height)
        }
    }

    OpacityAnimator {
        target: logo
        running: true
        from: 0
        to: 1
        duration: Kirigami.Units.veryLongDuration * 2
        easing.type: Easing.InOutQuad
    }
}
