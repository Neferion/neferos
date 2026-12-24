/*
    Calendario dell'orologio di NeferOS: e' quello di Plasma, senza la parte degli eventi.

    SPDX-FileCopyrightText: 2026 Neferion & Claude AI
    SPDX-License-Identifier: Apache-2.0
*/

import QtQuick
import org.kde.plasma.workspace.calendar as PlasmaCalendar

PlasmaCalendar.MonthView {
    borderOpacity: 0.25
    firstDayOfWeek: Qt.locale().firstDayOfWeek
}
