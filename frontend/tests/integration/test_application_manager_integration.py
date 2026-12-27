"""Integration der Manager mit temporären Wetterdaten und simulierter Backend-Grenze."""

import json
import tempfile
import unittest
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, Mock, call, patch

from application.CLS_ApplicationManager import CLS_ApplicationManager
from domain.DUT.ENUM.E_CommunicationCommandType import E_CommunicationCommandType
from domain.DUT.ENUM.E_CommunicationEventType import E_CommunicationEventType
from domain.DUT.ENUM.E_DataCommandType import E_DataCommandType
from domain.DUT.ENUM.E_DataEventType import E_DataEventType
from domain.DUT.ENUM.E_GUICommandType import E_GUICommandType
from domain.DUT.ENUM.E_GUIEventType import E_GUIEventType
from domain.DUT.ENUM.E_Source import E_Source
from domain.DUT.STRUCT.ST_Command import ST_Command
from domain.DUT.STRUCT.ST_Event import ST_Event
from domain.DUT.STRUCT.ST_WeatherData import ST_WeatherData
from domain.DUT.ENUM.E_ErrorCode import E_ErrorCode
from domain.DUT.ENUM.E_ErrorSeverity import E_ErrorSeverity
from domain.DUT.STRUCT.ST_Error import ST_Error
from domain.DUT.STRUCT.Struct_WeatherData.ST_CurrentWeatherData import ST_CurrentWeatherData
from domain.DUT.STRUCT.Struct_WeatherData.ST_LocationData import ST_LocationData


def create_element(*args, **kwargs):
    """Simuliert die verkettbaren NiceGUI-Methoden ohne grafische Laufzeit."""
    clsElement = MagicMock()
    for name in ("classes", "style", "props"):
        getattr(clsElement, name).return_value = clsElement
    return clsElement


class CLS_ApplicationManagerIntegrationTests(unittest.TestCase):
    """Prüft die Reihenfolge auch bei verschachtelten, synchronen Rückrufen."""

    def setUp(self):
        self.enterContext(patch("infrastructure.CLS_GUIManager.app"))
        clsUI = self.enterContext(patch("infrastructure.CLS_GUIManager.ui"))
        self.enterContext(patch("infrastructure.widgets.CLS_GenericWidgetModule.ui", clsUI))
        for name in ("column", "row", "grid", "card", "input", "label"):
            getattr(clsUI, name).side_effect = create_element

        self.clsTrace = Mock()
        original = CLS_ApplicationManager.mOnEvent

        def on_event(clsApp, stEvent):
            self.clsTrace.event(stEvent)
            return original(clsApp, stEvent)

        self.enterContext(patch.object(CLS_ApplicationManager, "mOnEvent", on_event))
        with patch("application.CLS_ApplicationManager.CLS_Logger"):
            self.clsApp = CLS_ApplicationManager()
        self.clsGUI = self.clsApp.clsGUIManager
        self.clsData = self.clsApp.clsDataManager
        self.clsCommunication = self.clsApp.clsCommunicationManager
        self.executeGui = self.clsGUI.mExecuteCommand
        self.mObserve(self.clsGUI, "mExecuteCommand", "gui")
        self.mObserve(self.clsData, "mExecuteCommand", "data")
        self.mObserve(self.clsApp, "mTransferWeatherData", "transfer")
        # Die Kommunikationsbefehle sind noch Platzhalter. Ereignisse laufen über mReportEvent.
        self.clsSend = self.enterContext(patch.object(self.clsCommunication, "mExecuteCommand"))
        self.clsTrace.attach_mock(self.clsSend, "communication")

        clsDirectory = tempfile.TemporaryDirectory()
        self.addCleanup(clsDirectory.cleanup)
        self.clsPath = Path(clsDirectory.name) / "wetter.json"
        self.clsData._jsonFilePath = self.clsPath
        self.stWeatherData = ST_WeatherData(
            ST_LocationData("Berlin", "DE", "Berlin", 52.52, 13.41, "Europe/Berlin"),
            ST_CurrentWeatherData("2026-01-02T12:00:00Z", 5.2, 70.0, 3.1, "Bewölkt",
                                  3, True, 1012.0, 9000.0, 20.0),
        )
        self.rawData = {
            "LocationData": asdict(self.stWeatherData.stLocationData),
            "CurrentWeather": asdict(self.stWeatherData.stCurrentWeatherData),
        }

    def mObserve(self, clsManager, method, name):
        clsSpy = self.enterContext(patch.object(clsManager, method, wraps=getattr(clsManager, method)))
        self.clsTrace.attach_mock(clsSpy, name)

    def mReportCommunication(self, eEventType, data=None):
        self.clsCommunication.mReportEvent(ST_Event(E_Source.COMMUNICATION_MANAGER, eEventType, data))

    def mReceive(self, eEventType):
        self.clsPath.write_text(json.dumps(self.rawData), encoding="utf-8")
        self.mReportCommunication(eEventType, self.clsPath)

    def mProcessingCalls(self):
        return [
            call.event(ST_Event(E_Source.DATA_MANAGER, E_DataEventType.RAW_DATA_LOADED)),
            call.data(ST_Command(E_DataCommandType.PROCESS_DATA)),
            call.event(ST_Event(E_Source.DATA_MANAGER, E_DataEventType.WEATHER_DATA_READY, "Berlin")),
            call.transfer(),
            call.gui(ST_Command(E_GUICommandType.UPDATE_GUI, "Berlin")),
        ]

    def mReceptionCalls(self, eEventType):
        return [
            call.event(ST_Event(E_Source.COMMUNICATION_MANAGER, eEventType, self.clsPath)),
            call.data(ST_Command(E_DataCommandType.LOAD_RAW_DATA, self.clsPath)),
            *self.mProcessingCalls(),
        ]

    def mSearchCalls(self, eEventType):
        return [
            call.event(ST_Event(E_Source.GUI_MANAGER, E_GUIEventType.CITY_SEARCH, "Berlin")),
            call.data(ST_Command(E_DataCommandType.CHECK_CACHE, "Berlin")),
            call.event(ST_Event(E_Source.DATA_MANAGER, eEventType, "Berlin")),
        ]

    def mAssertTransfer(self):
        self.assertEqual(self.clsGUI.P_ReadWeatherData, self.stWeatherData)
        self.assertIs(self.clsGUI.P_ReadWeatherData, self.clsData.P_WriteWeatherData)

    def test_vollstaendige_initialisierung(self):
        self.clsPath.write_text(json.dumps(self.rawData), encoding="utf-8")

        def respond(stCommand):
            if stCommand.eCommandType == E_CommunicationCommandType.INITIALIZE:
                self.mReportCommunication(E_CommunicationEventType.INITIALIZED)
            elif stCommand.eCommandType == E_CommunicationCommandType.CHECK_CONNECTION:
                self.mReportCommunication(E_CommunicationEventType.CONNECTION_ESTABLISHED)

        self.clsSend.side_effect = respond
        self.clsApp.mInitialize()

        self.assertEqual(self.clsTrace.mock_calls, [
            call.gui(ST_Command(E_GUICommandType.INITIALIZE)),
            call.data(ST_Command(E_DataCommandType.INITIALIZE)),
            *self.mProcessingCalls(),
            call.communication(ST_Command(E_CommunicationCommandType.INITIALIZE)),
            call.event(ST_Event(E_Source.COMMUNICATION_MANAGER, E_CommunicationEventType.INITIALIZED)),
            call.communication(ST_Command(E_CommunicationCommandType.CHECK_CONNECTION)),
            call.event(ST_Event(E_Source.COMMUNICATION_MANAGER, E_CommunicationEventType.CONNECTION_ESTABLISHED)),
        ])
        self.assertIsNotNone(self.clsGUI._mainContainer)
        self.mAssertTransfer()

    def test_stadtsuche_mit_cache_treffer(self):
        with patch("time.monotonic", side_effect=[100, 1000]):
            self.clsData.mStoreWeatherData("Berlin", self.stWeatherData)
            self.clsGUI.mUserEntry("  Berlin  ")

        self.assertEqual(self.clsTrace.mock_calls, [
            *self.mSearchCalls(E_DataEventType.CACHE_HIT),
            call.transfer(), call.gui(ST_Command(E_GUICommandType.UPDATE_GUI, "Berlin")),
        ])
        self.clsSend.assert_not_called()
        self.mAssertTransfer()

    def test_stadtsuche_ohne_cache_eintrag(self):
        self.clsGUI.mUserEntry("Berlin")

        self.assertEqual(self.clsTrace.mock_calls, [
            *self.mSearchCalls(E_DataEventType.CACHE_MISS),
            call.communication(ST_Command(E_CommunicationCommandType.SEARCH_CITY, "Berlin")),
        ])

    def test_stadtsuche_mit_abgelaufenem_cache_eintrag(self):
        with patch("time.monotonic", side_effect=[100, 1001]):
            self.clsData.mStoreWeatherData("Berlin", self.stWeatherData)
            self.clsGUI.mUserEntry("Berlin")

        self.assertEqual(self.clsTrace.mock_calls, [
            *self.mSearchCalls(E_DataEventType.CACHE_OLD),
            call.communication(ST_Command(E_CommunicationCommandType.SEARCH_CITY, "Berlin")),
        ])
        self.assertNotIn("berlin", self.clsData._weatherCache)

    def test_erfolgreiche_stadtsuche_bis_zu_beiden_wetteranfragen(self):
        stOrt = self.stWeatherData.stLocationData

        def respond(stCommand):
            if stCommand.eCommandType == E_CommunicationCommandType.SEARCH_CITY:
                self.mReportCommunication(E_CommunicationEventType.CITY_FOUND, stOrt)

        self.clsSend.side_effect = respond
        self.clsGUI.mUserEntry("Berlin")

        self.assertEqual(self.clsTrace.mock_calls, [
            *self.mSearchCalls(E_DataEventType.CACHE_MISS),
            call.communication(ST_Command(E_CommunicationCommandType.SEARCH_CITY, "Berlin")),
            call.event(ST_Event(E_Source.COMMUNICATION_MANAGER, E_CommunicationEventType.CITY_FOUND, stOrt)),
            call.communication(ST_Command(E_CommunicationCommandType.GET_CURRENT_WEATHER, stOrt)),
            call.communication(ST_Command(E_CommunicationCommandType.GET_HOURLY_FORECAST, stOrt)),
        ])

    def test_aktuelles_wetter_empfangen_und_verarbeiten(self):
        eEventType = E_CommunicationEventType.CURRENT_WEATHER_AVAILABLE
        self.mReceive(eEventType)

        self.assertEqual(self.clsTrace.mock_calls, self.mReceptionCalls(eEventType))
        self.assertEqual(self.clsData._rawData, self.rawData)
        self.mAssertTransfer()

    def test_stundenprognose_wird_geladen_und_weitergeleitet(self):
        eEventType = E_CommunicationEventType.HOURLY_FORECAST_RECEIVED
        self.rawData["HourlyForecast"] = [
            {"timestamp": "2026-01-02T13:00:00Z", "temperature": 7.0,
             "weather_code": 3, "precipitation_probability": 20}
        ]
        self.mReceive(eEventType)

        self.assertEqual(self.clsTrace.mock_calls, self.mReceptionCalls(eEventType))
        self.assertEqual(self.clsData._rawData, self.rawData)
        self.assertIs(self.clsGUI.P_ReadWeatherData, self.clsData.P_WriteWeatherData)

    def test_geaenderte_stundenprognose_erreicht_die_gui(self):
        """Vergleicht die Nutzdaten ohne einen neuen Feldnamen für ST_WeatherData vorzugeben."""
        eEventType = E_CommunicationEventType.HOURLY_FORECAST_RECEIVED
        self.rawData["HourlyForecast"] = [
            {"timestamp": "2026-01-02T13:00:00Z", "temperature": 7.0,
             "weather_code": 3, "precipitation_probability": 20}
        ]
        self.mReceive(eEventType)
        vorher = asdict(self.clsGUI.P_ReadWeatherData)

        self.rawData["HourlyForecast"][0]["temperature"] = -5.0
        self.mReceive(eEventType)

        self.assertEqual(self.clsTrace.mock_calls, self.mReceptionCalls(eEventType) * 2)
        self.assertEqual(self.clsData._rawData, self.rawData)
        self.assertNotEqual(asdict(self.clsGUI.P_ReadWeatherData), vorher,
                            "Die geänderte Stundenprognose fehlt in den übertragenen Wetterdaten.")

    def test_datentransfer_vor_aktualisierungsbefehl(self):
        def check_transfer(stCommand):
            self.mAssertTransfer()
            self.executeGui(stCommand)

        self.clsGUI.mExecuteCommand.side_effect = check_transfer
        self.clsData._rawData = self.rawData

        self.clsData.mExecuteCommand(ST_Command(E_DataCommandType.PROCESS_DATA))

        self.assertEqual(self.clsTrace.mock_calls, self.mProcessingCalls()[1:])

    def test_kommunikationsfehler_an_gui(self):
        stError = ST_Error(E_Source.COMMUNICATION_MANAGER, E_ErrorCode.BACKEND_UNAVAILABLE,
                           "Backend nicht erreichbar", E_ErrorSeverity.HIGH, datetime(2026, 1, 2))

        self.clsCommunication.mReportError(stError)

        self.assertEqual(self.clsTrace.mock_calls, [
            call.event(ST_Event(E_Source.COMMUNICATION_MANAGER, E_CommunicationEventType.ERROR_OCCURRED, stError)),
            call.gui(ST_Command(E_GUICommandType.DISPLAY_ERROR, stError)),
        ])

    def test_validierungsfehler_an_gui(self):
        self.rawData.pop("LocationData")
        eEventType = E_CommunicationEventType.CURRENT_WEATHER_AVAILABLE

        self.mReceive(eEventType)

        self.clsGUI.mExecuteCommand.assert_called_once()
        stError = self.clsGUI.mExecuteCommand.call_args.args[0].data
        self.assertIsInstance(stError, ST_Error)
        self.assertEqual(stError.eSource, E_Source.DATA_MANAGER)
        self.assertEqual(stError.eErrorCode, E_ErrorCode.DATA_VALIDATION_ERROR)
        self.assertEqual(self.clsTrace.mock_calls, [
            *self.mReceptionCalls(eEventType)[:4],
            call.event(ST_Event(E_Source.DATA_MANAGER, E_DataEventType.ERROR_OCCURRED, stError)),
            call.gui(ST_Command(E_GUICommandType.DISPLAY_ERROR, stError)),
        ])

    def test_gui_fehler_wird_protokolliert(self):
        stError = ST_Error(E_Source.GUI_MANAGER, E_ErrorCode.GUI_UPDATE_ERROR,
                           "Anzeige fehlgeschlagen", E_ErrorSeverity.LOW, datetime(2026, 1, 2))
        self.clsTrace.attach_mock(self.clsApp._clsLogger.mLog, "log")

        self.clsGUI.mReportError(stError)

        self.assertEqual(self.clsTrace.mock_calls, [
            call.event(ST_Event(E_Source.GUI_MANAGER, E_GUIEventType.ERROR_OCCURRED, stError)),
            call.log(source="CLS_ApplicationManager.mOnEvent", level="ERROR", message=f"GUI-Fehler: {stError}"),
        ])
