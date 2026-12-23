from core.CLS_GenericManager      import CLS_GenericManager
from domain.DUT.STRUCT.ST_Command import ST_Command


class CLS_CommunicationManager(CLS_GenericManager):
    """Prüft den HTTP-Status und gibt Rohdaten unverändert an den Data Manager weiter."""

    def __init__(self, on_event):
        super().__init__(on_event)

    def mExecuteCommand(self, stCommand: ST_Command): # ST_Command : eCommandType and stData
        """Führt einen Befehl aus."""
        pass
