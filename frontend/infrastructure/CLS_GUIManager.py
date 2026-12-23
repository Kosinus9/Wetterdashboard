from core.CLS_GenericManager          import CLS_GenericManager
from .widgets.CLS_GenericWidgetModule import CLS_GenericWidgetModule


class CLS_GUIManager(CLS_GenericManager):
    """Verwaltet Layout und Benutzerinteraktionen und enthält per Komposition Instanzen von CLS_GenericWidgetModule."""

    def mExecuteCommand(self, command_type, data):
        """Führt einen Befehl aus."""
        pass
