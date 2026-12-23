from core.CLS_GenericManager import CLS_GenericManager


class CLS_CommunicationManager(CLS_GenericManager):
    """Prüft den HTTP-Status und gibt Rohdaten unverändert an den Data Manager weiter."""

    def execute_command(self, command_type, data):
        """Führt einen Befehl aus."""
        pass
