"""Integration mit realen Managern, temporären Dateien und simulierter Kommunikation."""

import json
import tempfile
import unittest
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, Mock, call, patch

import main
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
    clsElement = MagicMock()
    for name in ("classes", "style", "props"):
        getattr(clsElement, name).return_value = clsElement
    return clsElement


class CLS_ApplicationManagerIntegrationTests(unittest.TestCase):
    """Prüft auch die Reihenfolge verschachtelter synchroner Rückrufe."""

    def setUp(self):
        self.enterContext(patch("infrastructure.CLS_GUIManager.app"))
        self.clsUI = self.enterContext(patch("infrastructure.CLS_GUIManager.ui"))
        self.enterContext(patch("infrastructure.widgets.CLS_GenericWidgetModule.ui", self.clsUI))
        for name in ("column", "row", "grid", "card", "input", "label"):
            getattr(self.clsUI, name).side_effect = create_element

        self.clsTrace = Mock()
        original = CLS_ApplicationManager.mOnEvent

        def on_event(clsApp, stEvent):
            self.clsTrace.event(stEvent)
            return original(clsApp, stEvent)

        self.enterContext(patch.object(CLS_ApplicationManager, "mOnEvent", on_event))
        clsDirectory = tempfile.TemporaryDirectory()
        self.addCleanup(clsDirectory.cleanup)
        clsRoot = Path(clsDirectory.name)
        self.clsPath = clsRoot / "wetter.json"
        self.clsLog = clsRoot / "logs" / "frontend.log"
        with patch("application.CLS_ApplicationManager.__file__", str(clsRoot / "application" / "app.py")):
            self.clsApp = CLS_ApplicationManager()
        self.addCleanup(self.clsApp._clsLogger._clsHandler.close)
        self.clsGUI = self.clsApp.clsGUIManager
        self.clsData = self.clsApp.clsDataManager
        self.clsData._jsonFilePath = self.clsPath
        self.clsCommunication = self.clsApp.clsCommunicationManager
        self.executeGui = self.clsGUI.mExecuteCommand
        self.mObserve(self.clsGUI, "mExecuteCommand", "gui")
        self.mObserve(self.clsData, "mExecuteCommand", "data")
        self.mObserve(self.clsApp, "mTransferWeatherData", "transfer")
        # Die Kommunikationsbefehle sind Platzhalter. Rückmeldungen nutzen den echten Callback.
        self.clsSend = self.enterContext(patch.object(self.clsCommunication, "mExecuteCommand"))
        self.clsTrace.attach_mock(self.clsSend, "communication")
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

    def mPrepareForecast(self):
        self.rawData["HourlyForecast"] = [
            {"timestamp": "2026-01-02T13:00:00Z", "temperature": 7.0,
             "weather_code": 3, "precipitation_probability": 20}
        ]

    def test_stundenprognose_wird_geladen_und_weitergeleitet(self):
        eEventType = E_CommunicationEventType.HOURLY_FORECAST_RECEIVED
        self.mPrepareForecast()
        self.mReceive(eEventType)
        self.assertEqual(self.clsTrace.mock_calls, self.mReceptionCalls(eEventType))
        self.assertEqual(self.clsData._rawData, self.rawData)
        self.assertIs(self.clsGUI.P_ReadWeatherData, self.clsData.P_WriteWeatherData)

    # Vorübergehend erwartet, weil mProcessWeatherData die Stundenprognose noch
    # nicht verarbeitet und ST_WeatherData dafür noch kein Feld hat.
    @unittest.expectedFailure
    def test_geaenderte_stundenprognose_erreicht_die_gui(self):
        """Vergleicht die Nutzdaten ohne einen künftigen Feldnamen vorzugeben."""
        eEventType = E_CommunicationEventType.HOURLY_FORECAST_RECEIVED
        self.mPrepareForecast()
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
        self.mObserve(self.clsApp._clsLogger, "mLog", "log")
        self.clsGUI.mReportError(stError)

        self.assertEqual(self.clsTrace.mock_calls, [
            call.event(ST_Event(E_Source.GUI_MANAGER, E_GUIEventType.ERROR_OCCURRED, stError)),
            call.log(source="CLS_ApplicationManager.mOnEvent", level="ERROR", message=f"GUI-Fehler: {stError}"),
        ])

    def test_programmstart_bis_zum_gui_start(self):
        self.clsPath.write_text(json.dumps(self.rawData), encoding="utf-8")
        with patch.object(main, "CLS_ApplicationManager", return_value=self.clsApp) as clsFactory, \
                patch.object(main, "ui") as clsRuntime:
            self.clsTrace.attach_mock(clsRuntime.run, "start")
            main.main()

        clsFactory.assert_called_once_with()
        self.assertEqual(self.clsTrace.mock_calls, [
            call.gui(ST_Command(E_GUICommandType.INITIALIZE)),
            call.data(ST_Command(E_DataCommandType.INITIALIZE)),
            *self.mProcessingCalls(),
            call.communication(ST_Command(E_CommunicationCommandType.INITIALIZE)),
            call.start(),
        ])
        self.mAssertTransfer()

    def test_enter_stadtsuche_empfang_und_erneute_suche_aus_cache(self):
        self.clsGUI.mCreateDashboard()
        clsInput = self.clsGUI.clsCitySearchModule._fields["city_search"]["element"]
        key, enter = clsInput.on.call_args.args
        self.assertEqual(key, "keydown.enter")
        clsInput.value = " Berlin "
        stOrt = self.stWeatherData.stLocationData
        eEventType = E_CommunicationEventType.CURRENT_WEATHER_AVAILABLE

        with patch("time.monotonic", return_value=100):
            enter()
            self.mReportCommunication(E_CommunicationEventType.CITY_FOUND, stOrt)
            self.mReceive(eEventType)
            enter()

        self.assertEqual(self.clsTrace.mock_calls, [
            *self.mSearchCalls(E_DataEventType.CACHE_MISS),
            call.communication(ST_Command(E_CommunicationCommandType.SEARCH_CITY, "Berlin")),
            call.event(ST_Event(E_Source.COMMUNICATION_MANAGER, E_CommunicationEventType.CITY_FOUND, stOrt)),
            call.communication(ST_Command(E_CommunicationCommandType.GET_CURRENT_WEATHER, stOrt)),
            call.communication(ST_Command(E_CommunicationCommandType.GET_HOURLY_FORECAST, stOrt)),
            *self.mReceptionCalls(eEventType),
            *self.mSearchCalls(E_DataEventType.CACHE_HIT),
            call.transfer(), call.gui(ST_Command(E_GUICommandType.UPDATE_GUI, "Berlin")),
        ])
        self.mAssertTransfer()

    def test_gemeinsame_logdatei_fuer_manager_und_widget(self):
        clsModule = self.clsGUI.clsHeaderModule
        for clsManager in (self.clsGUI, self.clsData, self.clsCommunication, clsModule):
            self.assertIs(clsManager._clsLogger, self.clsApp._clsLogger)

        self.clsData.mReceiveData()
        clsModule.mUpdateData({"fehlt": "Wert"})
        self.mReportCommunication(E_CommunicationEventType.CONNECTION_ESTABLISHED)

        lines = self.clsLog.read_text(encoding="utf-8").splitlines()
        self.assertEqual([line.split(" | ")[1:3] for line in lines], [
            ["ERROR", "CLS_DataManager.mReceiveData"],
            ["WARNING", "CLS_GenericWidgetModule.mUpdateData"],
            ["INFO", "CLS_ApplicationManager.mOnEvent"],
        ])

    def test_fehlerhafte_datei_stoppt_verarbeitung_bis_zum_naechsten_empfang(self):
        eEventType = E_CommunicationEventType.CURRENT_WEATHER_AVAILABLE
        self.clsPath.write_text("{", encoding="utf-8")
        self.mReportCommunication(eEventType, self.clsPath)
        self.assertEqual(self.clsTrace.mock_calls, self.mReceptionCalls(eEventType)[:2])
        self.assertIn("Ungültiges JSON-Format", self.clsLog.read_text(encoding="utf-8"))

        self.mReceive(eEventType)
        self.assertEqual(self.clsTrace.mock_calls, self.mReceptionCalls(eEventType)[:2] + self.mReceptionCalls(eEventType))
        self.mAssertTransfer()

    def test_zweites_dashboard_aktualisiert_felder_ohne_neuanlage(self):
        self.clsGUI.mCreateDashboard()
        clsModule = self.clsGUI.clsRightModule
        clsWind = clsModule._fields["wind_speed"]["element"]
        clsModule.mUpdateData({"wind_speed": "18 km/h"})
        clsWind.set_text.assert_called_once_with("18 km/h")
        self.clsUI.reset_mock()

        self.clsGUI.mCreateDashboard()

        self.assertIs(clsModule._fields["wind_speed"]["element"], clsWind)
        clsWind.set_text.assert_called_with("Windgeschwindigkeit: 12 Km/h")
        self.clsUI.label.assert_not_called()
        self.clsUI.input.assert_not_called()
        self.clsUI.card.assert_not_called()
