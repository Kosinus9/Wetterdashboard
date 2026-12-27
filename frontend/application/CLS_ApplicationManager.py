from pathlib                                                import Path
from application.CLS_DataManager                            import CLS_DataManager
from infrastructure.CLS_CommunicationManager                import CLS_CommunicationManager
from infrastructure.CLS_GUIManager                          import CLS_GUIManager
from infrastructure.CLS_Logger                              import CLS_Logger
from domain.DUT.STRUCT.ST_Command                           import ST_Command
from domain.DUT.STRUCT.ST_Event                             import ST_Event
from domain.DUT.ENUM.E_Source                               import E_Source
from domain.DUT.ENUM.E_DataCommandType                      import E_DataCommandType
from domain.DUT.ENUM.E_DataEventType                        import E_DataEventType
from domain.DUT.ENUM.E_GUICommandType                       import E_GUICommandType
from domain.DUT.ENUM.E_GUIEventType                         import E_GUIEventType
from domain.DUT.ENUM.E_CommunicationCommandType             import E_CommunicationCommandType
from domain.DUT.ENUM.E_CommunicationEventType               import E_CommunicationEventType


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
# Koordiniert die Ereignisse der drei Manager.
    def mOnEvent(self, stEvent: ST_Event) -> None:
        match stEvent.eEventType:
            # Ereignisse des Communication Managers
            case E_CommunicationEventType.INITIALIZED:
                if stEvent.eSource == E_Source.COMMUNICATION_MANAGER:
                    stCommand = ST_Command(eCommandType = E_CommunicationCommandType.CHECK_CONNECTION, data = None)
                    self.clsCommunicationManager.mExecuteCommand(stCommand)

            case E_CommunicationEventType.CONNECTION_ESTABLISHED:
                if stEvent.eSource == E_Source.COMMUNICATION_MANAGER:
                    self._clsLogger.mLog(source  = "CLS_ApplicationManager.mOnEvent",
                                         level   = "INFO",
                                         message = "Verbindung zum Backend hergestellt")

            case E_CommunicationEventType.CITY_FOUND:
                if stEvent.eSource == E_Source.COMMUNICATION_MANAGER:
                    for eCommandType in (E_CommunicationCommandType.GET_CURRENT_WEATHER,
                                         E_CommunicationCommandType.GET_HOURLY_FORECAST):
                        stCommand = ST_Command(eCommandType = eCommandType, data = stEvent.data)
                        self.clsCommunicationManager.mExecuteCommand(stCommand)

            case (E_CommunicationEventType.CURRENT_WEATHER_AVAILABLE |
                  E_CommunicationEventType.HOURLY_FORECAST_RECEIVED):
                if stEvent.eSource == E_Source.COMMUNICATION_MANAGER:
                    stCommand = ST_Command(eCommandType = E_DataCommandType.LOAD_RAW_DATA, 
                                           data = stEvent.data)
                    self.clsDataManager.mExecuteCommand(stCommand)

            case E_CommunicationEventType.ERROR_OCCURRED:
                if stEvent.eSource == E_Source.COMMUNICATION_MANAGER:
                    stCommand = ST_Command(eCommandType = E_GUICommandType.DISPLAY_ERROR, data = stEvent.data)
                    self.clsGUIManager.mExecuteCommand(stCommand)

############################### Ereignisse des Data Managers##############################################
            case E_DataEventType.INITIALIZED:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    self._clsLogger.mLog(source  = "CLS_ApplicationManager.mOnEvent",
                                         level   = "INFO",
                                         message = "Data Manager initialisiert und bereit für Cache Abfragen")

            case E_DataEventType.CACHE_HIT | E_DataEventType.WEATHER_DATA_READY:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    self.mTransferWeatherData()
                    stCommand = ST_Command(eCommandType = E_GUICommandType.UPDATE_GUI, data = stEvent.data)
                    self.clsGUIManager.mExecuteCommand(stCommand)

            case E_DataEventType.CACHE_MISS | E_DataEventType.CACHE_OLD:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    stCommand = ST_Command(eCommandType = E_CommunicationCommandType.SEARCH_CITY,
                                           data = stEvent.data)
                    self.clsCommunicationManager.mExecuteCommand(stCommand)

            case E_DataEventType.RAW_DATA_LOADED:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    stCommand = ST_Command(eCommandType = E_DataCommandType.PROCESS_DATA, data = None)
                    self.clsDataManager.mExecuteCommand(stCommand)
   
            case E_DataEventType.ERROR_OCCURRED:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    stCommand = ST_Command(eCommandType = E_GUICommandType.DISPLAY_ERROR, data = stEvent.data)
                    self.clsGUIManager.mExecuteCommand(stCommand)
                   
# python -m unittest discover -s tests/integration -v
# python -m unittest discover -s tests -p "test_*.py" -v
############################## Ereignisse des GUI Managers#############################
            case E_GUIEventType.INITIALIZED:
                if stEvent.eSource == E_Source.GUI_MANAGER:
                    self._clsLogger.mLog(source  = "CLS_ApplicationManager.mOnEvent",
                                         level   = "INFO",
                                         message = "Dashboard initialisiert und bereit für die Stadtsuche")

            case E_GUIEventType.CITY_SEARCH:
                if stEvent.eSource == E_Source.GUI_MANAGER:
                    stCommand = ST_Command(eCommandType = E_DataCommandType.CHECK_CACHE, data = stEvent.data)
                    self.clsDataManager.mExecuteCommand(stCommand)

            case E_GUIEventType.GUI_UPDATED:
                if stEvent.eSource == E_Source.GUI_MANAGER:
                    self._clsLogger.mLog(source  = "CLS_ApplicationManager.mOnEvent",
                                         level   = "INFO",
                                         message = "Dashboard aktualisiert")

            case E_GUIEventType.ERROR_OCCURRED:
                if stEvent.eSource == E_Source.GUI_MANAGER:
                    self._clsLogger.mLog(source  = "CLS_ApplicationManager.mOnEvent",
                                         level   = "ERROR",
                                         message = f"GUI-Fehler: {stEvent.data}")

#######################################################################
#
    def mInitialize(self) -> None:
        stcommandGuiManager            = ST_Command(eCommandType = E_GUICommandType.INITIALIZE, data = None)
        stcommandDataManager           = ST_Command(eCommandType = E_DataCommandType.INITIALIZE, data = None)
        stcommandCommunicationManager  = ST_Command(eCommandType = E_CommunicationCommandType.INITIALIZE, data = None)

        self.clsGUIManager.mExecuteCommand(stcommandGuiManager)
        self.clsDataManager.mExecuteCommand(stcommandDataManager)
        self.clsCommunicationManager.mExecuteCommand(stcommandCommunicationManager)

#######################################################################
# Überträgt die Wetterdaten vom Data Manager zum GUI Manager
    def mTransferWeatherData(self) -> None:
        self.clsGUIManager.P_ReadWeatherData = self.clsDataManager.P_WriteWeatherData
