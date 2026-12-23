from core.CLS_GenericManager import CLS_GenericManager


class CLS_CommunicationManager(CLS_GenericManager):
    """Prüft den HTTP-Status und gibt Rohdaten unverändert an den Data Manager weiter."""

    def __init__(self, on_event):
        super().__init__(on_event)

    def mExecuteCommand(self, eCommandType, stData):
        """Führt einen Befehl aus."""
        pass
