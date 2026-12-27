"""Gemeinsame Schnittstellen, Nachrichten und Programmeinstieg."""

import runpy
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, call, patch

from domain.DUT.ENUM.E_CommunicationCommandType import E_CommunicationCommandType
from domain.DUT.ENUM.E_CommunicationEventType import E_CommunicationEventType
from domain.DUT.ENUM.E_DataCommandType import E_DataCommandType
from domain.DUT.ENUM.E_DataEventType import E_DataEventType
from domain.DUT.ENUM.E_GUICommandType import E_GUICommandType
from domain.DUT.ENUM.E_GUIEventType import E_GUIEventType
from domain.DUT.ENUM.E_Source import E_Source
from domain.DUT.STRUCT.ST_Command import ST_Command
from domain.DUT.STRUCT.ST_Event import ST_Event
from core.CLS_GenericManager import CLS_GenericManager
from domain.DUT.ENUM.E_ErrorCode import E_ErrorCode
from domain.DUT.ENUM.E_ErrorSeverity import E_ErrorSeverity
from domain.DUT.STRUCT.ST_Error import ST_Error
from infrastructure.CLS_CommunicationManager import CLS_CommunicationManager
from infrastructure.CLS_Logger import CLS_Logger


class CLS_ManagerSchnittstellenTests(unittest.TestCase):
    """Verwendet den Communication Manager als konkrete Implementierung der Basisklasse."""

    def setUp(self):
        self.clsCallback = Mock()
        self.clsLogger = Mock(spec=CLS_Logger)
        self.clsManager = CLS_CommunicationManager(self.clsCallback, self.clsLogger)

    def test_basisklasse_bleibt_abstrakt(self):
        self.assertIn("mExecuteCommand", CLS_GenericManager.__abstractmethods__)
        with self.assertRaises(TypeError):
            CLS_GenericManager(self.clsCallback, self.clsLogger)

    def test_kommunikation_uebernimmt_logger_und_callback(self):
        self.assertIsInstance(self.clsManager, CLS_GenericManager)
        self.assertIs(self.clsManager._clsLogger, self.clsLogger)
        self.assertIs(self.clsManager._on_event, self.clsCallback)
        self.clsCallback.assert_not_called()
        self.clsLogger.mLog.assert_not_called()

    def test_kommunikation_erkennt_initialisierungsbefehl(self):
        # Der INITIALIZE-Zweig ist noch leer. Eine Verbindung wird nicht vorausgesetzt.
        self.clsManager.mExecuteCommand(ST_Command(E_CommunicationCommandType.INITIALIZE))
        self.clsLogger.mLog.assert_not_called()

    def test_kommunikation_protokolliert_fremden_befehl(self):
        eCommandType = E_GUICommandType.UPDATE_GUI
        self.clsManager.mExecuteCommand(ST_Command(eCommandType))
        self.clsLogger.mLog.assert_called_once_with(
            source="CLS_CommunicationManager.mExecuteCommand", level="ERROR",
            message=f"Unbekannter Befehl: {eCommandType}")
        self.clsCallback.assert_not_called()

    def test_ereignisse_werden_unveraendert_in_reihenfolge_gemeldet(self):
        stFirst = ST_Event(E_Source.COMMUNICATION_MANAGER, E_CommunicationEventType.INITIALIZED)
        stNext = ST_Event(E_Source.COMMUNICATION_MANAGER, E_CommunicationEventType.CITY_FOUND, "Berlin")
        self.clsManager.mReportEvent(stFirst)
        self.clsManager.mReportEvent(stNext)
        self.assertEqual(self.clsCallback.call_args_list, [call(stFirst), call(stNext)])
        self.assertIs(self.clsCallback.call_args_list[0].args[0], stFirst)
        self.assertIs(self.clsCallback.call_args_list[1].args[0], stNext)

    def test_fehlercode_und_quelle_bleiben_beim_rueckruf_erhalten(self):
        for eSource, eEventType in (
            (E_Source.DATA_MANAGER, E_DataEventType.ERROR_OCCURRED),
            (E_Source.GUI_MANAGER, E_GUIEventType.ERROR_OCCURRED),
            (E_Source.COMMUNICATION_MANAGER, E_CommunicationEventType.ERROR_OCCURRED),
        ):
            with self.subTest(quelle=eSource):
                self.clsCallback.reset_mock()
                stError = ST_Error(eSource, E_ErrorCode.UNKNOWN_ERROR, "Fehler",
                                   E_ErrorSeverity.HIGH, datetime(2026, 1, 2))
                self.clsManager.mReportError(stError)
                self.clsCallback.assert_called_once_with(ST_Event(eSource, eEventType, stError))
                self.assertIs(self.clsCallback.call_args.args[0].data, stError)
                self.clsLogger.mLog.assert_not_called()

    def test_nicht_unterstuetzte_fehlerquelle_wird_nur_protokolliert(self):
        stError = ST_Error(E_Source.APPLICATION_MANAGER, E_ErrorCode.UNKNOWN_ERROR,
                           "Fehler", E_ErrorSeverity.LOW, datetime(2026, 1, 2))
        self.clsManager.mReportError(stError)
        self.clsCallback.assert_not_called()
        self.clsLogger.mLog.assert_called_once_with(
            source="CLS_GenericManager.mReportError", level="ERROR",
            message=f"Unbekannte Fehlerquelle: {stError.eSource}")

    def test_befehle_und_ereignisse_behalten_optionale_daten(self):
        data = {"LocationData": {"city_name": "Berlin"}}
        for eSource, commands, events in (
            (E_Source.DATA_MANAGER, E_DataCommandType, E_DataEventType),
            (E_Source.GUI_MANAGER, E_GUICommandType, E_GUIEventType),
            (E_Source.COMMUNICATION_MANAGER, E_CommunicationCommandType, E_CommunicationEventType),
        ):
            for eCommandType in commands:
                self.assertIsNone(ST_Command(eCommandType).data)
                stCommand = ST_Command(eCommandType, data)
                self.assertIs(stCommand.eCommandType, eCommandType)
                self.assertIs(stCommand.data, data)
            for eEventType in events:
                self.assertIsNone(ST_Event(eSource, eEventType).data)
                stEvent = ST_Event(eSource, eEventType, data)
                self.assertIs(stEvent.eSource, eSource)
                self.assertIs(stEvent.eEventType, eEventType)
                self.assertIs(stEvent.data, data)


class CLS_ProgrammstartTests(unittest.TestCase):
    def setUp(self):
        self.clsPath = Path(__file__).resolve().parents[2] / "main.py"
        self.clsTrace = Mock()
        self.enterContext(patch("application.CLS_ApplicationManager.CLS_ApplicationManager",
                                self.clsTrace.manager))
        self.enterContext(patch("nicegui.ui.run", self.clsTrace.start))

    def test_import_ohne_programmstart(self):
        runpy.run_path(str(self.clsPath), run_name="frontend_modul")
        self.assertEqual(self.clsTrace.mock_calls, [])

    def test_hauptprozess_und_multiprocessing_initialisieren_vor_start(self):
        for name in ("__main__", "__mp_main__"):
            with self.subTest(modul=name):
                self.clsTrace.reset_mock()
                runpy.run_path(str(self.clsPath), run_name=name)
                self.assertEqual(self.clsTrace.mock_calls, [
                    call.manager(), call.manager().mInitialize(), call.start(),
                ])
