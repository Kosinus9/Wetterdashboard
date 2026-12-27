"""Isolierte Prüfung der Befehle, Ereignisquellen und Aufrufreihenfolge."""

import unittest
from unittest.mock import Mock, call, patch, sentinel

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


class CLS_ApplicationManagerTests(unittest.TestCase):
    """Erfasst alle Befehle, Logmeldungen und Transfers in einer gemeinsamen Liste."""

    def setUp(self):
        module = "application.CLS_ApplicationManager."
        self.types = {}
        for name in ("Logger", "CommunicationManager", "DataManager", "GUIManager"):
            self.types[name] = self.enterContext(patch(module + "CLS_" + name))
        self.clsApp = CLS_ApplicationManager()
        self.clsTrace = Mock()
        self.clsData = self.clsApp.clsDataManager
        self.clsGUI = self.clsApp.clsGUIManager
        self.clsTrace.attach_mock(self.clsApp.clsCommunicationManager.mExecuteCommand, "communication")
        self.clsTrace.attach_mock(self.clsData.mExecuteCommand, "data")
        self.clsTrace.attach_mock(self.clsGUI.mExecuteCommand, "gui")
        self.clsTrace.attach_mock(self.clsApp._clsLogger.mLog, "log")
        clsTransfer = self.enterContext(patch.object(
            self.clsApp, "mTransferWeatherData", wraps=self.clsApp.mTransferWeatherData))
        self.clsTrace.attach_mock(clsTransfer, "transfer")
        self.clsData.P_WriteWeatherData = Mock(spec=ST_WeatherData)
        self.clsGUI.P_ReadWeatherData = None

    def test_konstruktor_registriert_callback_und_gemeinsamen_logger(self):
        self.types["Logger"].assert_called_once()
        clsLogger = self.types["Logger"].return_value
        self.assertIs(self.clsApp._clsLogger, clsLogger)
        for name in ("CommunicationManager", "DataManager", "GUIManager"):
            with self.subTest(manager=name):
                self.types[name].assert_called_once_with(self.clsApp.mOnEvent, clsLogger)
                self.assertIs(getattr(self.clsApp, "cls" + name), self.types[name].return_value)

    def test_initialisierungsreihenfolge(self):
        self.clsApp.mInitialize()

        self.assertEqual(self.clsTrace.mock_calls, [
            call.gui(ST_Command(E_GUICommandType.INITIALIZE)),
            call.data(ST_Command(E_DataCommandType.INITIALIZE)),
            call.communication(ST_Command(E_CommunicationCommandType.INITIALIZE)),
        ])

    def mCheckEvent(self, eSource, eEventType, data, expected):
        self.clsApp.mOnEvent(ST_Event(eSource, eEventType, data))
        self.assertEqual(self.clsTrace.mock_calls, expected)

    def mCheckUpdate(self, eEventType):
        def check_transfer(stCommand):
            self.assertIs(self.clsGUI.P_ReadWeatherData, self.clsData.P_WriteWeatherData)

        self.clsGUI.mExecuteCommand.side_effect = check_transfer
        self.mCheckEvent(E_Source.DATA_MANAGER, eEventType, "Berlin", [
            call.transfer(), call.gui(ST_Command(E_GUICommandType.UPDATE_GUI, "Berlin")),
        ])

    def test_kommunikation_initialisiert(self):
        self.mCheckEvent(E_Source.COMMUNICATION_MANAGER,
                         E_CommunicationEventType.INITIALIZED, None, [
            call.communication(ST_Command(E_CommunicationCommandType.CHECK_CONNECTION, None)),
        ])

    def test_verbindung_hergestellt(self):
        self.mCheckEvent(E_Source.COMMUNICATION_MANAGER,
                         E_CommunicationEventType.CONNECTION_ESTABLISHED, None, [
            call.log(source="CLS_ApplicationManager.mOnEvent", level="INFO",
                     message="Verbindung zum Backend hergestellt"),
        ])

    def test_stadt_gefunden(self):
        self.mCheckEvent(E_Source.COMMUNICATION_MANAGER,
                         E_CommunicationEventType.CITY_FOUND, sentinel.ort, [
            call.communication(ST_Command(E_CommunicationCommandType.GET_CURRENT_WEATHER, sentinel.ort)),
            call.communication(ST_Command(E_CommunicationCommandType.GET_HOURLY_FORECAST, sentinel.ort)),
        ])

    def test_aktuelles_wetter_verfuegbar(self):
        self.mCheckEvent(E_Source.COMMUNICATION_MANAGER,
                         E_CommunicationEventType.CURRENT_WEATHER_AVAILABLE, sentinel.wetter, [
            call.data(ST_Command(E_DataCommandType.LOAD_RAW_DATA, sentinel.wetter)),
        ])

    def test_stundenprognose_empfangen(self):
        self.mCheckEvent(E_Source.COMMUNICATION_MANAGER,
                         E_CommunicationEventType.HOURLY_FORECAST_RECEIVED, sentinel.prognose, [
            call.data(ST_Command(E_DataCommandType.LOAD_RAW_DATA, sentinel.prognose)),
        ])

    def test_kommunikationsfehler(self):
        self.mCheckEvent(E_Source.COMMUNICATION_MANAGER,
                         E_CommunicationEventType.ERROR_OCCURRED, sentinel.fehler, [
            call.gui(ST_Command(E_GUICommandType.DISPLAY_ERROR, sentinel.fehler)),
        ])

    def test_datenverwaltung_initialisiert(self):
        self.mCheckEvent(E_Source.DATA_MANAGER,
                         E_DataEventType.INITIALIZED, None, [
            call.log(source="CLS_ApplicationManager.mOnEvent", level="INFO",
                     message="Data Manager initialisiert und bereit für Cache Abfragen"),
        ])

    def test_cache_treffer(self):
        self.mCheckUpdate(E_DataEventType.CACHE_HIT)

    def test_cache_eintrag_fehlt(self):
        self.mCheckEvent(E_Source.DATA_MANAGER,
                         E_DataEventType.CACHE_MISS, "Berlin", [
            call.communication(ST_Command(E_CommunicationCommandType.SEARCH_CITY, "Berlin")),
        ])

    def test_cache_eintrag_abgelaufen(self):
        self.mCheckEvent(E_Source.DATA_MANAGER,
                         E_DataEventType.CACHE_OLD, "Berlin", [
            call.communication(ST_Command(E_CommunicationCommandType.SEARCH_CITY, "Berlin")),
        ])

    def test_rohdaten_geladen(self):
        self.mCheckEvent(E_Source.DATA_MANAGER,
                         E_DataEventType.RAW_DATA_LOADED, None, [
            call.data(ST_Command(E_DataCommandType.PROCESS_DATA, None)),
        ])

    def test_wetterdaten_bereit(self):
        self.mCheckUpdate(E_DataEventType.WEATHER_DATA_READY)

    def test_datenfehler(self):
        self.mCheckEvent(E_Source.DATA_MANAGER,
                         E_DataEventType.ERROR_OCCURRED, sentinel.fehler, [
            call.gui(ST_Command(E_GUICommandType.DISPLAY_ERROR, sentinel.fehler)),
        ])

    def test_gui_initialisiert(self):
        self.mCheckEvent(E_Source.GUI_MANAGER,
                         E_GUIEventType.INITIALIZED, None, [
            call.log(source="CLS_ApplicationManager.mOnEvent", level="INFO",
                     message="Dashboard initialisiert und bereit für die Stadtsuche"),
        ])

    def test_stadtsuche(self):
        self.mCheckEvent(E_Source.GUI_MANAGER,
                         E_GUIEventType.CITY_SEARCH, "Berlin", [
            call.data(ST_Command(E_DataCommandType.CHECK_CACHE, "Berlin")),
        ])

    def test_gui_aktualisiert(self):
        self.mCheckEvent(E_Source.GUI_MANAGER,
                         E_GUIEventType.GUI_UPDATED, None, [
            call.log(source="CLS_ApplicationManager.mOnEvent", level="INFO",
                     message="Dashboard aktualisiert"),
        ])

    def test_gui_fehler(self):
        self.mCheckEvent(E_Source.GUI_MANAGER,
                         E_GUIEventType.ERROR_OCCURRED, sentinel.fehler, [
            call.log(source="CLS_ApplicationManager.mOnEvent", level="ERROR",
                     message="GUI-Fehler: sentinel.fehler"),
        ])

    def test_alle_ereignisse_mit_falscher_quelle_bleiben_ohne_wirkung(self):
        for source, enum in (
            (E_Source.COMMUNICATION_MANAGER, E_CommunicationEventType),
            (E_Source.DATA_MANAGER, E_DataEventType),
            (E_Source.GUI_MANAGER, E_GUIEventType),
        ):
            for eEventType in enum:
                for eSource in E_Source:
                    if eSource != source:
                        with self.subTest(quelle=eSource, ereignis=eEventType):
                            self.clsTrace.reset_mock()
                            self.mCheckEvent(eSource, eEventType, sentinel.daten, [])
                            self.assertIsNone(self.clsGUI.P_ReadWeatherData)

    def test_unbekanntes_ereignis_bleibt_ohne_wirkung(self):
        for eSource in E_Source:
            with self.subTest(quelle=eSource):
                self.clsTrace.reset_mock()
                self.mCheckEvent(eSource, sentinel.unbekannt, sentinel.daten, [])
                self.assertIsNone(self.clsGUI.P_ReadWeatherData)

    def test_transfer_erhaelt_objektidentitaet(self):
        self.clsApp.mTransferWeatherData()
        self.assertIs(self.clsGUI.P_ReadWeatherData, self.clsData.P_WriteWeatherData)

    def test_erneuter_transfer_ersetzt_alte_daten(self):
        self.clsApp.mTransferWeatherData()
        stNeu = Mock(spec=ST_WeatherData)
        self.clsData.P_WriteWeatherData = stNeu

        self.clsApp.mTransferWeatherData()

        self.assertIs(self.clsGUI.P_ReadWeatherData, stNeu)
