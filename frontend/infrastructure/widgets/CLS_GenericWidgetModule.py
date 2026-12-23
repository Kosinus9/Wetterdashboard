from nicegui import ui


class CLS_GenericWidgetModule:
    """Generischer grafischer Container für die Dashboard-Module."""

    def __init__(self):
        """Bereitet die Referenzen vor, ohne UI-Elemente zu erzeugen."""
        self._container = None                  # Referenz auf die NiceGUI-Karte
        self._title = None                      # Referenz auf das Titelelement
#######################################################################
    def mCreateContainer(self) -> None:
        """Erstellt den grafischen Container des Moduls."""
        if self._container is None:             # Verhindert doppelte Karten bei erneutem Aufruf
            self._container = ui.card()         # Erstellt die Karte als Container für das Modul
#######################################################################
    def mConfigureLayout(
                            self,
                            title:  str,
                            width:  str,
                            height: str
                            ) -> None:
        """Konfiguriert den Titel und die Abmessungen des Containers."""  

        self.mCreateContainer()                 # Stellt sicher, dass die Karte vor der Gestaltung existiert
        self._container.style(                  # Setzt Breite und Höhe der Karte als CSS-Werte
                                f"width: {width}; height: {height};"
                                )

        if self._title is None:                 # Legt den Titel nur beim ersten Aufruf an
            with self._container:               # Macht die Karte zum Ziel für neue UI-Elemente
                self._title = ui.label(title)   # Erstellt das Textlabel und speichert die Referenz
        else:
            self._title.set_text(title)         # Ändert nur den Text des vorhandenen Labels
#######################################################################
    def mAddField(self, field_name, value):
        """Fügt dem Modul ein neues Anzeigefeld hinzu."""
        pass
#######################################################################
    def mRemoveField(self, field_name):
        """Entfernt ein vorhandenes Anzeigefeld."""
        pass
#######################################################################
    def mUpdateData(self, data):
        """Aktualisiert die Werte der vorhandenen Anzeigefelder."""
        pass
