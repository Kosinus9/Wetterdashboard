from abc import ABC, abstractmethod


class CLS_GenericManager(ABC):
    """Gemeinsame Basis für Kommunikation, Datenverwaltung und GUI."""

    def report_event(self, event):
        """Meldet ein Ereignis über on_event an den Application Manager."""
        pass

    def report_error(self):
        """Meldet einen Fehler an den Application Manager."""
        pass

    @abstractmethod
    def execute_command(self, command_type, data):
        """Führt einen Befehl aus."""
        pass
