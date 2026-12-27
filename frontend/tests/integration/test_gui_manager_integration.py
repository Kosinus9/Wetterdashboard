"""Integrationstests für die GUI und die Ereignisverarbeitung.

Die Prüfung von UPDATE_GUI endet beim Befehlsempfang, da die Darstellung
der übertragenen Wetterdaten noch nicht implementiert ist.
"""

from datetime import datetime
import unittest
from unittest.mock import MagicMock, Mock, call, patch

from domain.DUT.ENUM.E_DataCommandType import E_DataCommandType
from domain.DUT.ENUM.E_GUICommandType import E_GUICommandType
from domain.DUT.ENUM.E_GUIEventType import E_GUIEventType
from domain.DUT.ENUM.E_Source import E_Source
from domain.DUT.STRUCT.ST_Command import ST_Command
from domain.DUT.STRUCT.ST_Event import ST_Event
from domain.DUT.STRUCT.ST_WeatherData import ST_WeatherData
from domain.DUT.STRUCT.Struct_WeatherData.ST_CurrentWeatherData import ST_CurrentWeatherData
from domain.DUT.STRUCT.Struct_WeatherData.ST_LocationData import ST_LocationData
from infrastructure.CLS_GUIManager import CLS_GUIManager
from infrastructure.widgets.CLS_GenericWidgetModule import CLS_GenericWidgetModule
from application.CLS_ApplicationManager import CLS_ApplicationManager
from application.CLS_DataManager import CLS_DataManager
from domain.DUT.ENUM.E_CommunicationCommandType import E_CommunicationCommandType
from domain.DUT.ENUM.E_DataEventType import E_DataEventType
from domain.DUT.ENUM.E_ErrorCode import E_ErrorCode
from domain.DUT.ENUM.E_ErrorSeverity import E_ErrorSeverity
from domain.DUT.STRUCT.ST_Error import ST_Error


def create_element(*args, **kwargs):
    """Simuliert ein einzelnes NiceGUI-Element mit verkettbaren Methoden."""
    clsElement = MagicMock()
    for name in ("style", "classes", "props"):
        getattr(clsElement, name).return_value = clsElement
    return clsElement


class CLS_GUIManagerIntegrationTests(unittest.TestCase):
    """Beobachtet reale Manager-Aufrufe bis zur Kommunikationsschnittstelle."""

    def setUp(self):
        self.enterContext(patch("infrastructure.CLS_GUIManager.app"))
        self.clsUI = self.enterContext(patch("infrastructure.CLS_GUIManager.ui"))
        self.enterContext(patch("infrastructure.widgets.CLS_GenericWidgetModule.ui", self.clsUI))
        for name in ("column", "row", "grid", "card", "input", "label"):
            getattr(self.clsUI, name).side_effect = create_element

        self.clsTrace = Mock()
        original = CLS_ApplicationManager.mOnEvent

        def on_event(clsApplicationManager, stEvent):
            self.clsTrace.event(stEvent)
            return original(clsApplicationManager, stEvent)

        self.enterContext(patch.object(CLS_ApplicationManager, "mOnEvent", on_event))
        with patch("application.CLS_ApplicationManager.CLS_Logger") as clsLoggerType:
            self.clsApp = CLS_ApplicationManager()
            self.clsLogger = clsLoggerType.return_value

        self.clsGUI = self.clsApp.clsGUIManager
        self.clsData = self.clsApp.clsDataManager
        self.assertIsInstance(self.clsGUI, CLS_GUIManager)
        self.assertIsInstance(self.clsData, CLS_DataManager)
        clsSend = self.enterContext(patch.object(self.clsApp.clsCommunicationManager, "mExecuteCommand"))
        self.clsTrace.attach_mock(clsSend, "communication")
        self.mObserve(self.clsGUI, "mExecuteCommand", "gui")
        self.mObserve(self.clsGUI, "mCreateDashboard", "dashboard")
        self.mObserve(self.clsData, "mExecuteCommand", "data")
        self.mObserve(self.clsData, "mCheckCache", "cache")
        self.mObserve(self.clsApp, "mTransferWeatherData", "transfer")
        self.stWeatherData = ST_WeatherData(
            ST_LocationData("Berlin", "DE", "Berlin", 52.52, 13.41, "Europe/Berlin"),
            ST_CurrentWeatherData("2026-01-02T12:00:00Z", 5.2, 70.0, 3.1, "Bewölkt",
                                  3, True, 1012.0, 9000.0, 20.0),
        )

    def mObserve(self, clsManager, method, name):
        """Zeichnet den Aufruf auf und lässt die echte Methode laufen."""
        clsSpy = self.enterContext(patch.object(clsManager, method, wraps=getattr(clsManager, method)))
        self.clsTrace.attach_mock(clsSpy, name)

    def test_initialisierung_bis_zu_den_fuenf_modulen(self):
        modules = (self.clsGUI.clsCitySearchModule, self.clsGUI.clsHeaderModule,
                   self.clsGUI.clsLeftModule, self.clsGUI.clsCenterModule, self.clsGUI.clsRightModule)
        for clsModule in modules:
            self.assertIsInstance(clsModule, CLS_GenericWidgetModule)
            self.assertIsNone(clsModule._container)

        # INITIALIZE liest vorläufig eine lokale Datei. Nur diesen Dateizugriff ausklammern.
        with patch.object(self.clsData, "mReceiveData"):
            self.clsApp.mInitialize()

        self.assertEqual(self.clsTrace.mock_calls, [
            call.gui(ST_Command(E_GUICommandType.INITIALIZE)), call.dashboard(),
            call.data(ST_Command(E_DataCommandType.INITIALIZE)),
            call.communication(ST_Command(E_CommunicationCommandType.INITIALIZE)),
        ])
        self.assertEqual(self.clsUI.card.call_count, 5)
        for clsModule in modules:
            self.assertIsNotNone(clsModule._container)
            self.assertIsNotNone(clsModule._title)
            self.assertTrue(clsModule._fields)

    def mSearch(self, eEventType, expected):
        self.clsGUI.mUserEntry("  Berlin  ")

        self.assertEqual(self.clsTrace.mock_calls, [
            call.event(ST_Event(E_Source.GUI_MANAGER, E_GUIEventType.CITY_SEARCH, "Berlin")),
            call.data(ST_Command(E_DataCommandType.CHECK_CACHE, "Berlin")),
            call.cache("Berlin"),
            call.event(ST_Event(E_Source.DATA_MANAGER, eEventType, "Berlin")),
            *expected,
        ])

    def test_cache_hit_uebertraegt_wetterdaten_ohne_backend(self):
        with patch("time.monotonic", side_effect=[100, 1000]):
            self.clsData.mStoreWeatherData("Berlin", self.stWeatherData)

            self.mSearch(E_DataEventType.CACHE_HIT, [
                call.transfer(), call.gui(ST_Command(E_GUICommandType.UPDATE_GUI, "Berlin")),
            ])

        self.assertIs(self.clsData.P_WriteWeatherData, self.stWeatherData)
        self.assertIs(self.clsGUI.P_ReadWeatherData, self.clsData.P_WriteWeatherData)
        self.clsApp.clsCommunicationManager.mExecuteCommand.assert_not_called()

    def test_cache_miss_startet_backend_suche(self):
        self.mSearch(E_DataEventType.CACHE_MISS, [
            call.communication(ST_Command(E_CommunicationCommandType.SEARCH_CITY, "Berlin")),
        ])

    def test_cache_old_startet_backend_suche(self):
        with patch("time.monotonic", side_effect=[100, 1001]):
            self.clsData.mStoreWeatherData("Berlin", self.stWeatherData)

            self.mSearch(E_DataEventType.CACHE_OLD, [
                call.communication(ST_Command(E_CommunicationCommandType.SEARCH_CITY, "Berlin")),
            ])

        self.assertNotIn("berlin", self.clsData._weatherCache)

    def test_ungueltige_eingabe_ohne_cache_und_backend(self):
        for eingabe in ("", "   ", None, 42):
            with self.subTest(eingabe=eingabe):
                self.clsTrace.reset_mock()
                self.clsGUI.mUserEntry(eingabe)
                self.assertEqual(self.clsTrace.mock_calls, [])

    def test_gui_fehler_erreicht_application_manager(self):
        self.mObserve(self.clsGUI, "mReportError", "error")
        self.mObserve(self.clsGUI, "mReportEvent", "report")
        stError = ST_Error(E_Source.GUI_MANAGER, E_ErrorCode.GUI_UPDATE_ERROR,
                           "Anzeige fehlgeschlagen", E_ErrorSeverity.LOW, datetime(2026, 1, 2, 12))
        stEvent = ST_Event(E_Source.GUI_MANAGER, E_GUIEventType.ERROR_OCCURRED, stError)

        self.clsGUI.mReportError(stError)

        self.assertEqual(self.clsTrace.mock_calls, [
            call.error(stError), call.report(stEvent), call.event(stEvent),
        ])
        self.clsLogger.mLog.assert_called_once_with(
            source="CLS_ApplicationManager.mOnEvent", level="ERROR", message=f"GUI-Fehler: {stError}")

    def test_widget_aktualisiert_vorhandenes_windfeld(self):
        self.clsGUI.mCreateMainContainer()
        self.mObserve(self.clsGUI, "mUpdateText", "update")
        self.clsGUI.mRight()
        clsModule = self.clsGUI.clsRightModule
        field = clsModule._fields["wind_speed"]
        clsElement = field["element"]
        self.assertIs(field["update"], self.clsGUI.mUpdateText)
        self.clsUI.label.assert_called_with("Windgeschwindigkeit: 12 Km/h")
        self.clsUI.reset_mock()

        clsModule.mUpdateData({"wind_speed": "18 km/h"})

        self.assertIs(clsModule._fields["wind_speed"]["element"], clsElement)
        self.clsTrace.update.assert_called_once_with(clsElement, "18 km/h")
        clsElement.set_text.assert_called_once_with("18 km/h")
        self.clsUI.label.assert_not_called()
        self.clsUI.card.assert_not_called()
