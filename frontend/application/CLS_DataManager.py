import json
from pathlib                                    import Path
from infrastructure.CLS_Logger                  import CLS_Logger
from core.CLS_GenericManager                    import CLS_GenericManager
from domain.DUT.ENUM.E_CommandType              import E_CommandType
from domain.DUT.STRUCT                          import ST_Command

""" 
Validiert, verarbeitet und speichert Wetterdaten für die GUI
#######################################################################
#
def mTemplate(self) -> None:
    pass
 """
class CLS_DataManager(CLS_GenericManager):

    def __init__(self, on_event, clsLogger: CLS_Logger):
        super().__init__(on_event, clsLogger)
        self._jsonFilePath              =( Path(__file__).resolve().parents[1]
                                            / "tests" 
                                            / "dataBackendSimulation"
                                            / "weatherData_test.json"
                                            )
        
        self._rawData                   = None

#######################################################################
# Führt einen Befehl aus
    def mExecuteCommand(self, stCommand: ST_Command) -> None: # ST_Command : eCommandType and stData
        match stCommand.eCommandType:
            case E_CommandType.INITIALIZE:
                self.mReceiveData()

            case _:
                self._clsLogger.mLog(
                                    source      = "CLS_DataManager.mExecuteCommand",
                                    level       = "ERROR",
                                    message     = f"Unbekannter Befehl: {self._jsonFilePath}"
                                    )                

#######################################################################
# Liest die Wetterdaten aus der JSON-Datei und speichert sie in _rawData (dictionary)
    def mReceiveData(self) -> None:
        self._rawData                           = None
        try:
            if not self._jsonFilePath.is_file() or self._jsonFilePath.stat().st_size == 0:
                self._clsLogger.mLog(
                                        source  = "CLS_DataManager.mReceiveData",
                                        level   = "ERROR",
                                        message = f"JSON-Datei fehlt oder ist leer: {self._jsonFilePath}"
                                        )
                return
           
            with open(self._jsonFilePath, "r", encoding="utf-8") as file:
                self._rawData = json.load(file)
                self._clsLogger.mLog(
                                        source  = "CLS_DataManager.mReceiveData",
                                        level   = "INFO",
                                        message = f"JSON-Datei erfolgreich gelesen: {self._jsonFilePath}"
                                        )
                
        except json.JSONDecodeError as error:
            self._clsLogger.mLog(
                                    source      = "CLS_DataManager.mReceiveData",
                                    level       = "ERROR",
                                    message     = f"Ungültiges JSON-Format: {error}"
                                    )
        except OSError as error:
            self._clsLogger.mLog(
                                    source      = "CLS_DataManager.mReceiveData",
                                    level       = "ERROR",
                                    message     = f"Fehler beim Lesen der Datei: {error}"
                                    )

#######################################################################
# Verarbeitet die empfangenen Wetterdaten
    def mProcessWeatherData(self) -> None:
        pass
