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
                    # TODO: Folgeschritt nach der Initialisierung festlegen.
                    pass

            case E_CommunicationEventType.CONNECTION_ESTABLISHED:
                if stEvent.eSource == E_Source.COMMUNICATION_MANAGER:
                    # TODO: Folgeschritt nach dem Verbindungsaufbau festlegen.
                    pass

            case E_CommunicationEventType.CITY_FOUND:
                if stEvent.eSource == E_Source.COMMUNICATION_MANAGER:
                    # TODO: Folgeschritt nach erfolgreicher Stadtsuche festlegen.
                    pass

            case E_CommunicationEventType.CURRENT_WEATHER_AVAILABLE:
                if stEvent.eSource == E_Source.COMMUNICATION_MANAGER:
                    stCommand = ST_Command(eCommandType = E_DataCommandType.LOAD_RAW_DATA, 
                                           data = stEvent.data)
                    self.clsDataManager.mExecuteCommand(stCommand)

            case E_CommunicationEventType.HOURLY_FORECAST_RECEIVED:
                if stEvent.eSource == E_Source.COMMUNICATION_MANAGER:
                    # TODO: Verarbeitung der stündlichen Vorhersage festlegen.
                    pass

            case E_CommunicationEventType.ERROR_OCCURRED:
                if stEvent.eSource == E_Source.COMMUNICATION_MANAGER:
                    # TODO: Reaktion auf den gemeldeten Fehler festlegen.
                    pass

############################### Ereignisse des Data Managers##############################################
            case E_DataEventType.INITIALIZED:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    # TODO: Folgeschritt nach der Initialisierung festlegen.
                    pass

            case E_DataEventType.CACHE_HIT:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    self.mTransferWeatherData()

            case E_DataEventType.CACHE_MISS:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    stCommand = ST_Command(eCommandType = E_CommunicationCommandType.SEARCH_CITY,
                                           data = stEvent.data)
                    # TODO: Kommando ausführen, sobald der Communication Manager SEARCH_CITY unterstützt.
                    pass

            case E_DataEventType.CACHE_OLD:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    stCommand = ST_Command(eCommandType = E_CommunicationCommandType.SEARCH_CITY,
                                           data = stEvent.data)
                    # TODO: Kommando ausführen, sobald der Communication Manager SEARCH_CITY unterstützt.
                    pass

            case E_DataEventType.RAW_DATA_LOADED:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    stCommand = ST_Command(eCommandType = E_DataCommandType.PROCESS_DATA,
                                           data = None)
                    self.clsDataManager.mExecuteCommand(stCommand)

            case E_DataEventType.WEATHER_DATA_READY:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    # TODO: Weitergabe der verarbeiteten Wetterdaten festlegen.
                    pass

            case E_DataEventType.ERROR_OCCURRED:
                if stEvent.eSource == E_Source.DATA_MANAGER:
                    # TODO: Reaktion auf den gemeldeten Fehler festlegen.
                    pass

############################## Ereignisse des GUI Managers#############################
            case E_GUIEventType.INITIALIZED:
                if stEvent.eSource == E_Source.GUI_MANAGER:
                    # TODO: Folgeschritt nach der Initialisierung festlegen.
                    pass

            case E_GUIEventType.CITY_SEARCH:
                if stEvent.eSource == E_Source.GUI_MANAGER:
                    stCommand = ST_Command(eCommandType = E_DataCommandType.CHECK_CACHE,
                                           data = stEvent.data)
                    self.clsDataManager.mExecuteCommand(stCommand)

            case E_GUIEventType.GUI_UPDATED:
                if stEvent.eSource == E_Source.GUI_MANAGER:
                    # TODO: Folgeschritt nach der GUI-Aktualisierung festlegen.
                    pass

            case E_GUIEventType.ERROR_OCCURRED:
                if stEvent.eSource == E_Source.GUI_MANAGER:
                    # TODO: Reaktion auf den gemeldeten Fehler festlegen.
                    pass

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
