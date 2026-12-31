/*
    La percentuale sull'icona della batteria. KDE la sa mostrare, ma di suo e' spenta, e l'interruttore sta nel menu dell'icona, dove quasi
    nessuno lo cerca. L'icona abita nel vassoio, che nella barra e' il vicino di casa dell'orologio: da qui la si accende la prima volta, e
    da allora vale quello che sceglie la persona, dal menu dell'icona o dal Portale. Dove non c'e' una batteria non si vede niente.

    SPDX-FileCopyrightText: 2026 Neferion & Claude AI
    SPDX-License-Identifier: Apache-2.0
*/

import QtQuick

import org.kde.plasma.plasmoid

Item {
    id: root

    // Le icone del vassoio arrivano un po' alla volta: quando c'e' quella della batteria, si comincia
    readonly property var vassoio: cerca(Plasmoid.containment, "org.kde.plasma.systemtray")
    readonly property var icona: cerca(vassoio, "org.kde.plasma.battery")
    readonly property string scelta: Plasmoid.configuration.percentuale
    readonly property bool mostrata: icona?.configuration.showPercentage ?? false

    function cerca(barra, nome) {
        for (const pezzo of barra?.applets ?? []) {
            if (pezzo.pluginName === nome) {
                return pezzo;
            }
        }
        return null;
    }

    function applica() {
        if (!icona) {
            return;
        }
        if (scelta === "") {
            Plasmoid.configuration.percentuale = "si";
        }
        icona.configuration.showPercentage = scelta !== "no";
    }

    onIconaChanged: applica()
    onSceltaChanged: applica()
    onMostrataChanged: {
        if (icona && scelta !== "" && mostrata !== (scelta === "si")) {
            Plasmoid.configuration.percentuale = mostrata ? "si" : "no";
        }
    }
}
