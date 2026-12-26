from pathlib                                                import Path
from application.CLS_DataManager                            import CLS_DataManager
from infrastructure.CLS_CommunicationManager                import CLS_CommunicationManager
from infrastructure.CLS_GUIManager                          import CLS_GUIManager
from infrastructure.CLS_Logger                              import CLS_Logger
from domain.DUT.STRUCT.ST_Command                           import ST_Command
from domain.DUT.STRUCT.ST_Event                             import ST_Event
from domain.DUT.ENUM.E_EventType                            import E_EventType
from domain.DUT.ENUM.E_Source                               import E_Source
from domain.DUT.ENUM.E_CommandType                          import E_CommandType


"""
Koordiniert Initialisierung, Ereignisse, Befehle und periodische Aktualisierungen

#######################################################################
#
def mTemplate(self) -> None:
    pass
    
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
    def mOnEvent(self, stEvent: ST_Event) -> None:
        match stEvent.eEventType:
            case E_EventType.CURRENT_WEATHER_RECEIVED:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    stCommand = ST_Command(eCommandType = E_CommandType.PROCESS_WEATHER_DATA, data = None )
                    self.clsDataManager.mExecuteCommand(stCommand)
        
            case E_EventType.CITY_SEARCH:
                if stEvent.eSource == E_Source.GUI_MANAGER:
                     stCommand = ST_Command(eCommandType = E_CommandType.CHECK_CACHE, data =stEvent.data)
                     self.clsDataManager.mExecuteCommand(stCommand)

            case E_EventType.CACHE_HIT :
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    self.mTransferWeatherData()

            case E_EventType.CACHE_MISS| E_EventType.CACHE_OLD :
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    stCommand = ST_Command(eCommandType = E_CommandType.SEARCH_CITY, data = stEvent.data )
                    pass # communication manager

#######################################################################
#
    def mInitialize(self) -> None:
        stcommandGuiManager            = ST_Command(eCommandType = E_CommandType.INITIALIZE, data = None)
        stcommandDataManager           = ST_Command(eCommandType = E_CommandType.INITIALIZE, data = None)
        stcommandCommunicationManager  = ST_Command(eCommandType = E_CommandType.INITIALIZE, data = None)

        self.clsGUIManager.mExecuteCommand(stcommandGuiManager)
        self.clsDataManager.mExecuteCommand(stcommandDataManager)
        self.clsCommunicationManager.mExecuteCommand(stcommandCommunicationManager)

#######################################################################
# Überträgt die Wetterdaten vom Data Manager zum GUI Manager
    def mTransferWeatherData(self) -> None:
        self.clsGUIManager.P_ReadWeatherData = self.clsDataManager.P_WriteWeatherData
        