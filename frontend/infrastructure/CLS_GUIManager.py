from core.CLS_GenericManager            import CLS_GenericManager
from .widgets.CLS_GenericWidgetModule   import CLS_GenericWidgetModule
from domain.DUT.STRUCT.ST_Command       import ST_Command

class CLS_GUIManager(CLS_GenericManager):
    """Verwaltet Layout und Benutzerinteraktionen und enthält per Komposition Instanzen von CLS_GenericWidgetModule."""

    def __init__(self, on_event):
        super().__init__(on_event)
        self.clsGenericWidgetModule = CLS_GenericWidgetModule()

    def mExecuteCommand(self, stCommand: ST_Command): # ST_Command : eCommandType and stData
        """Führt einen Befehl aus."""
        pass
