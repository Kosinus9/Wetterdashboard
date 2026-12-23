from nicegui import ui


class CLS_GenericWidgetModule:
    """Generischer grafischer Container für die Dashboard-Module."""

    def __init__(self):
        self._container = None

    def mCreateContainer(self) -> None:
        """Erstellt den grafischen Container des Moduls."""
        if self._container is None:
            self._container = ui.card()

    def mConfigureLayout(self, title, width, height):
        """Konfiguriert Titel und Abmessungen des Containers."""
        pass

    def mAddField(self, field_name, value):
        """Fügt dem Modul ein neues Anzeigefeld hinzu."""
        pass

    def mRemoveField(self, field_name):
        """Entfernt ein vorhandenes Anzeigefeld."""
        pass

    def mUpdateData(self, data):
        """Aktualisiert die Werte der vorhandenen Anzeigefelder."""
        pass
