"""Unit-Tests für den Implementierungsstand von feature_data_manager.

Offene Fälle: Ungültige Rohdaten und Stadtnamen sollen kontrolliert
abgelehnt werden. Die Wetterstrukturen haben keine optionalen Felder,
deshalb dient ST_Command.data als Beispiel für einen Standardwert.
"""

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
from domain.DUT.ENUM.E_GUICommandType import E_GUICommandType
from infrastructure.CLS_Logger import CLS_Logger


class CLS_DataManagerTests(unittest.TestCase):
    """Prüft den Data Manager mit isoliertem Cache und temporärer Datei."""

    def setUp(self):
        self.clsLogger = Mock(spec=CLS_Logger)
        self.clsCallback = Mock()
        self.clsDataManager = CLS_DataManager(self.clsCallback, self.clsLogger)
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

    def test_konstruktor(self):
        self.assertIsNone(self.clsDataManager._rawData)
        self.assertIsNone(self.clsDataManager._stWeatherData)
        self.assertEqual(self.clsDataManager._weatherCache, {})
        self.assertEqual(self.clsDataManager._cacheTTL, 900)

    def test_stadtnamen_normalisieren(self):
        for name, erwartet in [
            ("BeRLin", "berlin"), ("  Wien  ", "wien"), ("New   York", "new york"),
            ("", ""), ("MÜNCHEN", "münchen"), ("Straße", "strasse"),
            ("São Paulo", "são paulo"), ("東京", "東京"),
        ]:
            with self.subTest(name=name):
                self.assertEqual(self.clsDataManager.mNormalizeCityName(name), erwartet)

    def test_cache_speichert_schluessel_daten_und_zeit(self):
        with patch("time.monotonic", return_value=42.5):
            self.clsDataManager.mStoreWeatherData(" MÜNCHEN ", self.stWeatherData)

        self.assertEqual(self.clsDataManager._weatherCache, {
            "münchen": {"weatherData": self.stWeatherData, "timeStamp": 42.5}
        })

    def test_cache_ersetzt_daten_und_zeit(self):
        stNeu = ST_WeatherData(self.stLocationData, None)
        with patch("time.monotonic", side_effect=[10, 30]):
            self.clsDataManager.mStoreWeatherData("München", self.stWeatherData)
            self.clsDataManager.mStoreWeatherData(" MÜNCHEN", stNeu)

        self.assertEqual(self.clsDataManager._weatherCache, {
            "münchen": {"weatherData": stNeu, "timeStamp": 30}
        })

    def test_cache_trennt_staedte(self):
        stWien = ST_WeatherData(ST_LocationData("Wien", "AT", "Wien", 48.2, 16.4, "Europe/Vienna"), None)
        with patch("time.monotonic", return_value=50):
            self.clsDataManager.mStoreWeatherData("München", self.stWeatherData)
            self.clsDataManager.mStoreWeatherData("Wien", stWien)

        cache = self.clsDataManager._weatherCache
        self.assertIs(cache["münchen"]["weatherData"], self.stWeatherData)
        self.assertIs(cache["wien"]["weatherData"], stWien)

    def mAssertEvent(self, eEventType, data):
        self.clsCallback.assert_called_once_with(ST_Event(E_Source.DATA_MANAGER, eEventType, data))

    def mCheckAge(self, age, eEventType):
        name = "  MÜNCHEN "
        with patch("time.monotonic", side_effect=[50, 50 + age]):
            self.clsDataManager.mStoreWeatherData("München", self.stWeatherData)
            self.clsDataManager.mCheckCache(name)

        self.mAssertEvent(eEventType, name)
        if eEventType == E_DataEventType.CACHE_HIT:
            self.assertIn("münchen", self.clsDataManager._weatherCache)
            self.assertIs(self.clsDataManager._stWeatherData, self.stWeatherData)
            self.assertIs(self.clsDataManager.P_WriteWeatherData, self.stWeatherData)
        else:
            self.assertNotIn("münchen", self.clsDataManager._weatherCache)
            self.assertIsNone(self.clsDataManager.P_WriteWeatherData)

    def test_cache_hit_nach_899_sekunden(self):
        self.mCheckAge(899, E_DataEventType.CACHE_HIT)

    def test_cache_hit_nach_900_sekunden(self):
        self.mCheckAge(900, E_DataEventType.CACHE_HIT)

    def test_cache_old_nach_901_sekunden(self):
        self.mCheckAge(901, E_DataEventType.CACHE_OLD)

    def test_cache_miss(self):
        self.clsDataManager.mCheckCache("Wien")

        self.mAssertEvent(E_DataEventType.CACHE_MISS, "Wien")

    def test_json_einlesen(self):
        self.clsPath.write_text(json.dumps(self.rawData, ensure_ascii=False), encoding="utf-8")

        self.clsDataManager.mReceiveData()

        self.assertEqual(self.clsDataManager._rawData, self.rawData)
        self.mAssertEvent(E_DataEventType.RAW_DATA_LOADED, None)

    def mCheckReadError(self, message):
        self.clsDataManager._rawData = self.rawData

        self.clsDataManager.mReceiveData()

        self.assertIsNone(self.clsDataManager._rawData)
        self.assertNotIn(call(ST_Event(E_Source.DATA_MANAGER, E_DataEventType.RAW_DATA_LOADED)),
                         self.clsCallback.call_args_list)
        self.clsLogger.mLog.assert_called_once()
        kwargs = self.clsLogger.mLog.call_args.kwargs
        self.assertEqual(kwargs["source"], "CLS_DataManager.mReceiveData")
        self.assertEqual(kwargs["level"], "ERROR")
        self.assertIn(message, kwargs["message"])

    def test_json_fehlt(self):
        self.mCheckReadError("fehlt oder ist leer")

    def test_json_leer(self):
        self.clsPath.touch()
        self.mCheckReadError("fehlt oder ist leer")

    def test_json_ungueltig(self):
        self.clsPath.write_text("{", encoding="utf-8")
        self.mCheckReadError("Ungültiges JSON-Format")

    def test_json_zugriff_verweigert(self):
        self.clsPath.write_text("{}", encoding="utf-8")
        with patch("builtins.open", side_effect=PermissionError("Zugriff verweigert")):
            self.mCheckReadError("Fehler beim Lesen der Datei")

    def mCheckValidation(self, rawData, stExpected=None, missing=(), unexpected=(), error=None,
                         key="LocationData", structure=ST_LocationData):
        self.clsDataManager._rawData = rawData

        result = self.clsDataManager.mValidateAndBuildDataStructure(key, structure)

        self.assertIs(result["isValid"], stExpected is not None)
        self.assertEqual(result["missingFields"], list(missing))
        self.assertEqual(result["unexpectedFields"], list(unexpected))
        self.assertEqual(result["error"], error)
        self.assertEqual(result["data"], stExpected)
        if stExpected is not None:
            self.assertIsInstance(result["data"], structure)

    def test_validierung_vollstaendig(self):
        self.mCheckValidation(self.rawData, self.stLocationData)

    def test_validierung_schluessel_fehlt(self):
        self.mCheckValidation({}, error="Key not found in raw data")

    def test_validierung_pflichtfelder_fehlen(self):
        del self.rawData["LocationData"]["region"]
        del self.rawData["LocationData"]["latitude"]
        self.mCheckValidation(self.rawData, missing=("latitude", "region"))

    def test_validierung_zusatzfeld_wird_gefiltert(self):
        self.rawData["LocationData"]["extra"] = 1
        self.mCheckValidation(self.rawData, self.stLocationData, unexpected=("extra",))

    def test_validierung_falsche_teilstruktur(self):
        self.mCheckValidation({"LocationData": []}, error="Invalid data format")

    def test_validierung_optionales_feld(self):
        eCommandType = E_DataCommandType.INITIALIZE
        self.mCheckValidation({"command": {"eCommandType": eCommandType}}, ST_Command(eCommandType),
                              key="command", structure=ST_Command)

    def test_validierung_fehlende_oder_ungueltige_rohdaten(self):
        for rawData in (None, 42, ["LocationData"]):
            with self.subTest(rawData=rawData):
                self.clsDataManager._rawData = rawData

                result = self.clsDataManager.mValidateAndBuildDataStructure("LocationData", ST_LocationData)

                self.assertFalse(result["isValid"])
                self.assertTrue(result["error"])
                self.assertIsNone(result["data"])
                self.assertEqual(result["missingFields"], [])
                self.assertEqual(result["unexpectedFields"], [])

    def test_property_vor_verarbeitung(self):
        self.assertIsNone(self.clsDataManager.P_WriteWeatherData)

    def test_verarbeitung_vollstaendig(self):
        self.clsDataManager._rawData = self.rawData

        with patch("time.monotonic", return_value=100):
            self.clsDataManager.mProcessWeatherData()

        stResult = self.clsDataManager.P_WriteWeatherData
        self.assertEqual(stResult, self.stWeatherData)
        self.assertIs(self.clsDataManager._weatherCache["münchen"]["weatherData"], stResult)
        self.mAssertEvent(E_DataEventType.WEATHER_DATA_READY, "München")

    def test_verarbeitung_ohne_current_weather(self):
        self.clsDataManager._rawData = {"LocationData": self.rawData["LocationData"]}

        self.clsDataManager.mProcessWeatherData()

        self.assertEqual(self.clsDataManager.P_WriteWeatherData, ST_WeatherData(self.stLocationData, None))
        self.mAssertEvent(E_DataEventType.WEATHER_DATA_READY, "München")

    def mCheckLocationError(self):
        self.clsDataManager._rawData = self.rawData

        self.clsDataManager.mProcessWeatherData()

        self.assertEqual(self.clsDataManager._weatherCache, {})
        self.clsCallback.assert_called_once()
        stError = self.clsCallback.call_args.args[0].data
        self.mAssertEvent(E_DataEventType.ERROR_OCCURRED, stError)
        self.assertIsInstance(stError, ST_Error)
        self.assertEqual(stError.eSource, E_Source.DATA_MANAGER)
        self.assertEqual(stError.eErrorCode, E_ErrorCode.DATA_VALIDATION_ERROR)

    def test_verarbeitung_standort_fehlt(self):
        del self.rawData["LocationData"]
        self.mCheckLocationError()

    def test_verarbeitung_standort_ungueltig(self):
        self.rawData["LocationData"] = []
        self.mCheckLocationError()

    def test_verarbeitung_stadtname_leer(self):
        self.rawData["LocationData"]["city_name"] = ""
        self.mCheckLocationError()

    def test_verarbeitung_stadtname_nur_leerzeichen(self):
        self.rawData["LocationData"]["city_name"] = "   "
        self.mCheckLocationError()

    def test_verarbeitung_stadtname_ungueltig(self):
        self.rawData["LocationData"]["city_name"] = None
        self.mCheckLocationError()

    def mCheckCommand(self, eCommandType, expected, data=None):
        clsCalls = Mock()
        with patch.multiple(self.clsDataManager, mReceiveData=clsCalls.mReceiveData,
                            mProcessWeatherData=clsCalls.mProcessWeatherData, mCheckCache=clsCalls.mCheckCache):
            self.clsDataManager.mExecuteCommand(ST_Command(eCommandType, data))

        self.assertEqual(clsCalls.mock_calls, expected)

    def test_befehl_initialize(self):
        # Vorläufig liest INITIALIZE die lokale Testdatei ein.
        self.mCheckCommand(E_DataCommandType.INITIALIZE, [call.mReceiveData()])

    def test_befehl_load_raw_data(self):
        self.mCheckCommand(E_DataCommandType.LOAD_RAW_DATA, [call.mReceiveData()])

    def test_befehl_process_data(self):
        self.mCheckCommand(E_DataCommandType.PROCESS_DATA, [call.mProcessWeatherData()])

    def test_befehl_check_cache(self):
        self.mCheckCommand(E_DataCommandType.CHECK_CACHE, [call.mCheckCache("Wien")], "Wien")

    def test_befehl_unbekannt(self):
        self.mCheckCommand(E_GUICommandType.UPDATE_GUI, [])

        self.clsLogger.mLog.assert_called_once()
        kwargs = self.clsLogger.mLog.call_args.kwargs
        self.assertEqual(kwargs["level"], "ERROR")
        self.assertIn("Unbekannter Befehl", kwargs["message"])

    def test_log_nennt_den_abgelehnten_befehl(self):
        eCommandType = E_GUICommandType.UPDATE_GUI
        self.clsDataManager.mExecuteCommand(ST_Command(eCommandType))
        self.clsLogger.mLog.assert_called_once()
        self.assertIn(eCommandType.name, self.clsLogger.mLog.call_args.kwargs["message"])

    def test_ungueltige_utf8_datei_wird_als_lesefehler_protokolliert(self):
        self.clsPath.write_bytes(b'{"Ort": "\xff"}')
        self.clsDataManager.mReceiveData()
        self.assertIsNone(self.clsDataManager._rawData)
        self.clsCallback.assert_not_called()
        self.clsLogger.mLog.assert_called_once()
        self.assertEqual(self.clsLogger.mLog.call_args.kwargs["level"], "ERROR")

    def test_cache_ablauf_entfernt_nur_die_betroffene_stadt(self):
        with patch("time.monotonic", side_effect=[0, 100, 901, 901]):
            self.clsDataManager.mStoreWeatherData("Berlin", ST_WeatherData(
                ST_LocationData("Berlin", "DE", "Berlin", 52.52, 13.41, "Europe/Berlin"), None))
            self.clsDataManager.mStoreWeatherData("München", self.stWeatherData)
            self.clsDataManager.mCheckCache("Berlin")
            self.clsDataManager.mCheckCache("Berlin")
            self.clsDataManager.mCheckCache("München")

        self.assertEqual(self.clsCallback.call_args_list, [
            call(ST_Event(E_Source.DATA_MANAGER, E_DataEventType.CACHE_OLD, "Berlin")),
            call(ST_Event(E_Source.DATA_MANAGER, E_DataEventType.CACHE_MISS, "Berlin")),
            call(ST_Event(E_Source.DATA_MANAGER, E_DataEventType.CACHE_HIT, "München")),
        ])
        self.assertEqual(set(self.clsDataManager._weatherCache), {"münchen"})
        self.assertIs(self.clsDataManager.P_WriteWeatherData, self.stWeatherData)

    def test_aktualisierte_daten_erneuern_cache_gueltigkeit(self):
        with patch("time.monotonic", side_effect=[0, 800, 901]):
            self.clsDataManager.mStoreWeatherData("München", ST_WeatherData(self.stLocationData, None))
            self.clsDataManager.mStoreWeatherData("MÜNCHEN", self.stWeatherData)
            self.clsDataManager.mCheckCache("München")
        self.mAssertEvent(E_DataEventType.CACHE_HIT, "München")
        self.assertIs(self.clsDataManager.P_WriteWeatherData, self.stWeatherData)

    def test_fehlende_und_unerwartete_felder_gleichzeitig(self):
        location = self.rawData["LocationData"]
        del location["country"], location["city_name"]
        location.update({"z": 1, "a": 2})
        self.mCheckValidation(self.rawData, missing=("city_name", "country"), unexpected=("a", "z"))

    def test_unvollstaendiges_wetter_erhaelt_gueltigen_standort(self):
        del self.rawData["CurrentWeather"]["temperature"]
        self.clsDataManager._rawData = self.rawData
        self.clsDataManager.mProcessWeatherData()
        self.mAssertEvent(E_DataEventType.WEATHER_DATA_READY, "München")
        self.assertEqual(self.clsDataManager.P_WriteWeatherData, ST_WeatherData(self.stLocationData, None))

    def test_ungueltiger_standort_ueberschreibt_keinen_cache_eintrag(self):
        self.clsDataManager.mStoreWeatherData("München", self.stWeatherData)
        vorher = self.clsDataManager._weatherCache["münchen"].copy()
        del self.rawData["LocationData"]["country"]
        self.clsDataManager._rawData = self.rawData
        self.clsDataManager.mProcessWeatherData()
        self.assertEqual(self.clsDataManager._weatherCache, {"münchen": vorher})
        self.clsCallback.assert_called_once()
        stEvent = self.clsCallback.call_args.args[0]
        self.assertEqual(stEvent.eEventType, E_DataEventType.ERROR_OCCURRED)
        self.assertEqual(stEvent.data.eErrorCode, E_ErrorCode.DATA_VALIDATION_ERROR)
