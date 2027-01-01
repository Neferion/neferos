"""Una notifica del desktop con i suoi pulsanti, per quando la finestra non è davanti. Resta finché qualcuno risponde o la si ritira. KDE la tiene
sullo schermo; GNOME, se non è urgente, dopo qualche secondo la mette fra quelle sotto l'orologio, e i pulsanti si vedono solo lì."""

from gi.repository import Gio, GLib

CHI = ("org.freedesktop.Notifications", "/org/freedesktop/Notifications", "org.freedesktop.Notifications")


class Notifica:
    def __init__(self, programma, icona):
        self.programma, self.icona, self.rete = programma, icona, None
        self.numero, self.gettone, self.risposte, self.chiusa = 0, "", {}, None

    def manda(self, titolo, testo, risposte, chiusa, urgente=False):
        """risposte è {nome: (scritta, che cosa fare)}, e "default" è il clic sulla notifica. chiusa() se la mandano via senza rispondere."""
        if not self.rete:
            self.rete = Gio.bus_get_sync(Gio.BusType.SESSION)
            nome, percorso, interfaccia = CHI
            self.rete.signal_subscribe(nome, interfaccia, None, percorso, None, Gio.DBusSignalFlags.NONE, self._segnale)
        scritte = [pezzo for nome, (scritta, _fai) in risposte.items() for pezzo in (nome, scritta)]
        suggerimenti = {"desktop-entry": GLib.Variant("s", self.icona), "urgency": GLib.Variant("y", 2 if urgente else 1)}
        contenuto = GLib.Variant("(susssasa{sv}i)", (self.programma, self.numero, self.icona, titolo, testo, scritte, suggerimenti, 0))
        self.numero = self.rete.call_sync(*CHI, "Notify", contenuto, GLib.VariantType("(u)"), Gio.DBusCallFlags.NONE, 5000).unpack()[0]
        self.gettone, self.risposte, self.chiusa = "", risposte, chiusa

    def ritira(self):
        if self.numero:
            self.rete.call(*CHI, "CloseNotification", GLib.Variant("(u)", (self.numero,)), None, Gio.DBusCallFlags.NONE, 5000, None, None)
        self.numero = 0

    def _segnale(self, _rete, _da, _percorso, _interfaccia, segnale, parametri):
        numero, *resto = parametri.unpack()
        if not self.numero or numero != self.numero:
            return
        if segnale == "ActivationToken":
            self.gettone = resto[0]  # il permesso di venire davanti
        elif segnale == "ActionInvoked" and resto[0] in self.risposte:
            self.ritira()
            self.risposte[resto[0]][1]()
        elif segnale == "NotificationClosed":
            self.numero = 0
            self.chiusa()
