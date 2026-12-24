from application.CLS_DataManager              import CLS_DataManager
from infrastructure.CLS_CommunicationManager  import CLS_CommunicationManager
from infrastructure.CLS_GUIManager            import CLS_GUIManager

"""
Koordiniert Initialisierung, Ereignisse, Befehle und periodische Aktualisierungen
"""
class CLS_ApplicationManager:
    
    def __init__(self):
        self.clsCommunicationManager  = CLS_CommunicationManager(self.mOnEvent)
        self.clsDataManager           = CLS_DataManager(self.mOnEvent)
        self.clsGUIManager            = CLS_GUIManager(self.mOnEvent)

#######################################################################
# Coordinates events from Communication, Data, and GUI Managers
    def mOnEvent(self, eEventType):
        pass
