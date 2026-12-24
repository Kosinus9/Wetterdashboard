from pathlib                                  import Path
from application.CLS_DataManager              import CLS_DataManager
from infrastructure.CLS_CommunicationManager  import CLS_CommunicationManager
from infrastructure.CLS_GUIManager            import CLS_GUIManager
from infrastructure.CLS_Logger                import CLS_Logger

"""
Koordiniert Initialisierung, Ereignisse, Befehle und periodische Aktualisierungen
"""
class CLS_ApplicationManager:
    
    def __init__(self):
        clsLogFile                    = Path(__file__).resolve().parent.parent / "logs" / "frontend.log"
        self._clsLogger               = CLS_Logger(str(clsLogFile))
        self.clsCommunicationManager  = CLS_CommunicationManager(self.mOnEvent, self._clsLogger)
        self.clsDataManager           = CLS_DataManager(self.mOnEvent, self._clsLogger)
        self.clsGUIManager            = CLS_GUIManager(self.mOnEvent, self._clsLogger)

#######################################################################
# Coordinates events from Communication, Data, and GUI Managers
    def mOnEvent(self, eEventType):
        pass
