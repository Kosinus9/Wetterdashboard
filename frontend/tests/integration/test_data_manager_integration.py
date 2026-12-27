"""Integrationstests für die Ereignisverarbeitung aus feature_data_manager."""

import json
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path
from unittest.mock import Mock, call, patch

from application.CLS_DataManager import CLS_DataManager
from domain.DUT.ENUM.E_DataCommandType import E_DataCommandType
from domain.DUT.ENUM.E_DataEventType import E_DataEventType
from domain.DUT.ENUM.E_ErrorCode import E_ErrorCode
from domain.DUT.ENUM.E_Source import E_Source
from domain.DUT.STRUCT.ST_Command import ST_Command
from domain.DUT.STRUCT.ST_Error import ST_Error
from domain.DUT.STRUCT.ST_Event import ST_Event
from domain.DUT.STRUCT.ST_WeatherData import ST_WeatherData
from domain.DUT.STRUCT.Struct_WeatherData.ST_CurrentWeatherData import ST_CurrentWeatherData
from domain.DUT.STRUCT.Struct_WeatherData.ST_LocationData import ST_LocationData
from application.CLS_ApplicationManager import CLS_ApplicationManager
from domain.DUT.ENUM.E_CommunicationCommandType import E_CommunicationCommandType
from domain.DUT.ENUM.E_GUICommandType import E_GUICommandType
from domain.DUT.ENUM.E_GUIEventType import E_GUIEventType


class CLS_DataManagerIntegrationTests(unittest.TestCase):
    """Protokolliert die reale Aufrufreihenfolge bis zu den simulierten Zielmanagern."""

    def setUp(self):
        module = "application.CLS_ApplicationManager"
        self.clsTrace = Mock()
        # Bereits der Konstruktor übergibt die beobachtete Methode als Callback.
        original = CLS_ApplicationManager.mOnEvent

        def on_event(clsApplicationManager, stEvent):
            self.clsTrace.event(stEvent)
            return original(clsApplicationManager, stEvent)

        self.enterContext(patch.object(CLS_ApplicationManager, "mOnEvent", on_event))
        with patch(module + ".CLS_Logger"), patch(module + ".CLS_GUIManager"), \
                patch(module + ".CLS_CommunicationManager"):
            self.clsApp = CLS_ApplicationManager()

        self.clsDataManager = self.clsApp.clsDataManager
        self.assertIsInstance(self.clsDataManager, CLS_DataManager)
        self.clsGUI = self.clsApp.clsGUIManager
        self.clsTrace.attach_mock(self.clsGUI.mExecuteCommand, "gui")
        self.clsTrace.attach_mock(self.clsApp.clsCommunicationManager.mExecuteCommand, "communication")
        for name in ("mExecuteCommand", "mReceiveData", "mProcessWeatherData", "mCheckCache", "mReportError"):
            self.mObserve(self.clsDataManager, name)
        self.mObserve(self.clsApp, "mTransferWeatherData")
        clsDirectory = tempfile.TemporaryDirectory()
        self.addCleanup(clsDirectory.cleanup)
        self.clsPath = Path(clsDirectory.name) / "wetter.json"
        self.clsDataManager._jsonFilePath = self.clsPath
        self.stLocationData = ST_LocationData("München", "DE", "Bayern", 48.14, 11.58, "Europe/Berlin")
        self.stCurrentWeatherData = ST_CurrentWeatherData(
            "2026-01-02T12:00:00Z", 5.2, 70.0, 3.1, "Bewölkt", 3, True, 1012.0, 9000.0, 20.0
        )
        self.stWeatherData = ST_WeatherData(self.stLocationData, self.stCurrentWeatherData)
        self.rawData = {
            "LocationData": asdict(self.stLocationData),
            "CurrentWeather": asdict(self.stCurrentWeatherData),
        }

    def mObserve(self, clsManager, name):
        clsSpy = self.enterContext(patch.object(clsManager, name, wraps=getattr(clsManager, name)))
        self.clsTrace.attach_mock(clsSpy, name)

    def mAssertTransfer(self):
        stResult = self.clsDataManager.P_WriteWeatherData
        self.assertEqual(stResult, self.stWeatherData)
        self.assertIs(self.clsGUI.P_ReadWeatherData, stResult)

    def test_json_bis_gui_aktualisierung(self):
        self.clsPath.write_text(json.dumps(self.rawData), encoding="utf-8")
        stCommand = ST_Command(E_DataCommandType.LOAD_RAW_DATA)

        self.clsDataManager.mExecuteCommand(stCommand)

        self.assertEqual(self.clsTrace.mock_calls, [
            call.mExecuteCommand(stCommand),
            call.mReceiveData(),
            call.event(ST_Event(E_Source.DATA_MANAGER, E_DataEventType.RAW_DATA_LOADED)),
            call.mExecuteCommand(ST_Command(E_DataCommandType.PROCESS_DATA)),
            call.mProcessWeatherData(),
            call.event(ST_Event(E_Source.DATA_MANAGER, E_DataEventType.WEATHER_DATA_READY, "München")),
            call.mTransferWeatherData(),
            call.gui(ST_Command(E_GUICommandType.UPDATE_GUI, "München")),
        ])
        self.assertEqual(self.clsDataManager._rawData, self.rawData)
        self.mAssertTransfer()

    def mSearch(self, eEventType, expected):
        name = " MÜNCHEN "
        stEvent = ST_Event(E_Source.GUI_MANAGER, E_GUIEventType.CITY_SEARCH, name)

        self.clsApp.mOnEvent(stEvent)

        self.assertEqual(self.clsTrace.mock_calls, [
            call.event(stEvent),
            call.mExecuteCommand(ST_Command(E_DataCommandType.CHECK_CACHE, name)),
            call.mCheckCache(name),
            call.event(ST_Event(E_Source.DATA_MANAGER, eEventType, name)),
            *expected,
        ])

    def test_cache_hit_aktualisiert_gui_ohne_backend(self):
        with patch("time.monotonic", side_effect=[10, 910]):
            self.clsDataManager.mStoreWeatherData("München", self.stWeatherData)

            self.mSearch(E_DataEventType.CACHE_HIT, [
                call.mTransferWeatherData(),
                call.gui(ST_Command(E_GUICommandType.UPDATE_GUI, " MÜNCHEN ")),
            ])

        self.clsApp.clsCommunicationManager.mExecuteCommand.assert_not_called()
        self.mAssertTransfer()

    def test_cache_miss_startet_stadtsuche(self):
        self.mSearch(E_DataEventType.CACHE_MISS, [
            call.communication(ST_Command(E_CommunicationCommandType.SEARCH_CITY, " MÜNCHEN ")),
        ])

    def test_cache_old_startet_stadtsuche(self):
        with patch("time.monotonic", side_effect=[10, 911]):
            self.clsDataManager.mStoreWeatherData("München", self.stWeatherData)

            self.mSearch(E_DataEventType.CACHE_OLD, [
                call.communication(ST_Command(E_CommunicationCommandType.SEARCH_CITY, " MÜNCHEN ")),
            ])

        self.assertNotIn("münchen", self.clsDataManager._weatherCache)

    def test_standortfehler_erreicht_gui(self):
        self.clsDataManager._rawData = {"LocationData": {}}

        self.clsDataManager.mProcessWeatherData()

        self.clsDataManager.mReportError.assert_called_once()
        stError = self.clsDataManager.mReportError.call_args.args[0]
        self.assertIsInstance(stError, ST_Error)
        self.assertEqual(stError.eSource, E_Source.DATA_MANAGER)
        self.assertEqual(stError.eErrorCode, E_ErrorCode.DATA_VALIDATION_ERROR)
        self.assertEqual(self.clsTrace.mock_calls, [
            call.mProcessWeatherData(),
            call.mReportError(stError),
            call.event(ST_Event(E_Source.DATA_MANAGER, E_DataEventType.ERROR_OCCURRED, stError)),
            call.gui(ST_Command(E_GUICommandType.DISPLAY_ERROR, stError)),
        ])
        self.assertIs(self.clsGUI.mExecuteCommand.call_args.args[0].data, stError)
