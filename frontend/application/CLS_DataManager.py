from core.CLS_GenericManager    import CLS_GenericManager
from domain.DUT.STRUCT          import ST_Command


class CLS_DataManager(CLS_GenericManager):
    """Validiert, verarbeitet und speichert Wetterdaten für die GUI."""

    def __init__(self, on_event):
        super().__init__(on_event)

    def mExecuteCommand(self, stCommand): # ST_Command : eCommandType and stData
        """Führt einen Befehl aus."""
        pass
