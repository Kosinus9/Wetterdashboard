"""Unit-Tests für den GUI Manager.

UPDATE_GUI, SHOW_LOADING, HIDE_LOADING und DISPLAY_ERROR sind Platzhalter.
Für diese Befehle ist noch keine grafische Reaktion implementiert.
"""

from dataclasses import replace
from pathlib import Path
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
from domain.DUT.ENUM.E_WeatherBackground import E_WeatherBackground
from infrastructure.CLS_Logger import CLS_Logger


class CLS_GUIManagerTests(unittest.TestCase):
    """Prüft die GUI ohne Browser, Server oder Zugriff auf Hintergrundbilder."""

    def setUp(self):
        self.clsApp = self.enterContext(patch("infrastructure.CLS_GUIManager.app"))
        self.clsUI = self.enterContext(patch("infrastructure.CLS_GUIManager.ui"))
        self.enterContext(patch("infrastructure.widgets.CLS_GenericWidgetModule.ui", self.clsUI))
        self.parents = []
        self.elements = {}
        for kind in ("column", "row", "grid", "card", "input", "label"):
            self.elements[kind] = []
            getattr(self.clsUI, kind).side_effect = self.mFactory(kind)

        self.clsCallback = Mock()
        self.clsLogger = Mock(spec=CLS_Logger)
        self.clsGUI = CLS_GUIManager(self.clsCallback, self.clsLogger)
        self.modules = (self.clsGUI.clsCitySearchModule, self.clsGUI.clsHeaderModule,
                        self.clsGUI.clsLeftModule, self.clsGUI.clsCenterModule, self.clsGUI.clsRightModule)
        self.stWeatherData = ST_WeatherData(
            ST_LocationData("Berlin", "DE", "Berlin", 52.52, 13.41, "Europe/Berlin"),
            ST_CurrentWeatherData("2026-01-02T12:00:00Z", 5.2, 70.0, 3.1, "Bewölkt",
                                  3, True, 1012.0, 9000.0, 20.0),
        )

    def mFactory(self, kind):
        """Erzeugt pro Aufruf ein eigenes Element im aktiven NiceGUI-Container."""
        def create(*args, **kwargs):
            clsElement = MagicMock(name=kind)
            clsElement.clsParent = self.parents[-1] if self.parents else None
            clsElement.classes.return_value = clsElement
            clsElement.props.return_value = clsElement
            clsElement.style.return_value = clsElement
            clsElement.__enter__.side_effect = lambda: self.parents.append(clsElement)

            def leave(*exc):
                self.parents.pop()
                return False

            clsElement.__exit__.side_effect = leave
            self.elements[kind].append(clsElement)
            return clsElement

        return create

    def test_konstruktor_ohne_grafische_elemente(self):
        for name in ("_mainContainer", "_headerContainer", "_leftContainer", "_centerContainer",
                     "_rightContainer", "_userSearchCity"):
            self.assertIsNone(getattr(self.clsGUI, name))
        self.assertEqual(self.clsUI.mock_calls, [])

    def test_fuenf_getrennte_module_mit_gemeinsamem_logger(self):
        self.assertEqual(len(set(self.modules)), 5)
        for clsModule in self.modules:
            self.assertIsInstance(clsModule, CLS_GenericWidgetModule)
            self.assertIs(clsModule._clsLogger, self.clsLogger)
            self.assertIsNone(clsModule._container)
            self.assertEqual(clsModule._fields, {})

    def test_hintergrundverzeichnis(self):
        clsPath = Path(__file__).resolve().parents[2] / "background"
        self.clsApp.add_static_files.assert_called_once_with("/background", str(clsPath))

    def test_wetterdaten_vor_erstem_transfer(self):
        self.assertIsNone(self.clsGUI.P_ReadWeatherData)

    def test_wetterdaten_identitaet(self):
        self.clsGUI.P_ReadWeatherData = self.stWeatherData
        self.assertIs(self.clsGUI.P_ReadWeatherData, self.stWeatherData)

    def test_wetterdaten_ersetzen(self):
        self.clsGUI.P_ReadWeatherData = self.stWeatherData
        stNeu = replace(self.stWeatherData, stCurrentWeatherData=replace(
            self.stWeatherData.stCurrentWeatherData, temperature=12.0))

        self.clsGUI.P_ReadWeatherData = stNeu

        self.assertIs(self.clsGUI.P_ReadWeatherData, stNeu)

    def test_initialize_erstellt_dashboard(self):
        with patch.object(self.clsGUI, "mCreateDashboard") as clsCreate:
            self.clsGUI.mExecuteCommand(ST_Command(E_GUICommandType.INITIALIZE))
        clsCreate.assert_called_once_with()

    def test_fremder_befehl_wird_protokolliert(self):
        eCommandType = E_DataCommandType.CHECK_CACHE

        self.clsGUI.mExecuteCommand(ST_Command(eCommandType))

        self.clsLogger.mLog.assert_called_once_with(
            source="CLS_GUIManager.mExecuteCommand", level="ERROR", message=f"Unbekannter Befehl: {eCommandType}")

    def test_dashboard_erstellt_container_hintergrund_und_module(self):
        clsTrace = Mock()
        for name in ("mCreateMainContainer", "mUpdateBackground", "mCitySearchModule",
                     "mHeader", "mLeftModule", "mCenter", "mRight"):
            self.enterContext(patch.object(self.clsGUI, name, getattr(clsTrace, name)))

        self.clsGUI.mCreateDashboard()

        self.assertEqual(clsTrace.mock_calls, [
            call.mCreateMainContainer(), call.mUpdateBackground(E_WeatherBackground.SUNNY),
            call.mCitySearchModule(), call.mHeader(), call.mLeftModule(), call.mCenter(), call.mRight(),
        ])

    def test_container_hierarchie_und_spalten(self):
        self.clsGUI.mCreateMainContainer()

        clsMain, clsLeft, clsCenter, clsRight = self.elements["column"]
        clsHeader, = self.elements["row"]
        clsGrid, = self.elements["grid"]
        self.assertIs(self.clsGUI._mainContainer, clsMain)
        self.assertIs(self.clsGUI._headerContainer, clsHeader)
        self.assertIs(clsHeader.clsParent, clsMain)
        self.assertIs(clsGrid.clsParent, clsMain)
        clsGrid.style.assert_called_once_with("grid-template-columns: 20fr 40fr 40fr;")
        for clsActual, clsExpected in zip(
            (self.clsGUI._leftContainer, self.clsGUI._centerContainer, self.clsGUI._rightContainer),
            (clsLeft, clsCenter, clsRight),
        ):
            self.assertIs(clsActual, clsExpected)
            self.assertIs(clsActual.clsParent, clsGrid)
        for clsElement in (clsMain, clsHeader, clsGrid, clsLeft, clsCenter, clsRight):
            clsElement.classes.assert_called_once_with("w-full")

    def test_zweite_initialisierung_ohne_doppelte_container(self):
        stCommand = ST_Command(E_GUICommandType.INITIALIZE)
        self.clsGUI.mExecuteCommand(stCommand)
        vorher = {kind: list(self.elements[kind]) for kind in ("column", "row", "grid", "card")}

        self.clsGUI.mExecuteCommand(stCommand)

        for kind, original in vorher.items():
            with self.subTest(container=kind):
                self.assertEqual(self.elements[kind], original)

    def test_stadtsuche_bereinigt_eingabe(self):
        for eingabe, name in (("Berlin", "Berlin"), ("  Berlin  ", "Berlin"), ("München", "München")):
            with self.subTest(eingabe=eingabe):
                self.clsCallback.reset_mock()
                self.clsGUI.mUserEntry(eingabe)
                self.clsCallback.assert_called_once_with(
                    ST_Event(E_Source.GUI_MANAGER, E_GUIEventType.CITY_SEARCH, name))

    def test_ungueltige_eingabe_ohne_stadtsuche(self):
        for eingabe in ("", "   ", None, 42):
            with self.subTest(eingabe=eingabe):
                self.clsCallback.reset_mock()
                self.clsGUI.mUserEntry(eingabe)
                self.clsCallback.assert_not_called()

    def test_stadtsuchfeld_im_header(self):
        self.clsGUI.mCreateMainContainer()
        self.clsGUI.mCitySearchModule()

        clsModule = self.clsGUI.clsCitySearchModule
        self.assertIs(clsModule._container.clsParent, self.clsGUI._headerContainer)
        self.assertEqual(set(clsModule._fields), {"city_search"})
        self.clsUI.input.assert_called_once_with(placeholder="Stadt suchen", value="")
        clsInput = clsModule._fields["city_search"]["element"]
        self.assertIs(clsInput, self.elements["input"][0])
        self.assertIs(clsInput.clsParent, clsModule._container)
        clsInput.props.assert_called_once_with("outlined rounded dense")
        clsInput.classes.assert_called_once_with("w-full")

    def test_enter_uebergibt_aktuellen_feldwert(self):
        self.clsGUI.mCreateMainContainer()
        self.clsGUI.mCitySearchModule()
        clsInput = self.elements["input"][0]
        clsInput.on.assert_called_once()
        key, handler = clsInput.on.call_args.args
        self.assertEqual(key, "keydown.enter")
        clsInput.value = "München"

        with patch.object(self.clsGUI, "mUserEntry") as clsEntry:
            handler()

        clsEntry.assert_called_once_with("München")

    def test_stadtsuchfeld_update_callback(self):
        self.clsGUI.mCreateMainContainer()
        self.clsGUI.mCitySearchModule()
        field = self.clsGUI.clsCitySearchModule._fields["city_search"]

        field["update"](field["element"], "Berlin")

        field["element"].set_value.assert_called_once_with("Berlin")

    def mCheckModule(self, create, clsModule, container, title, fields):
        self.clsGUI.mCreateMainContainer()

        create()

        self.assertIs(clsModule._container.clsParent, getattr(self.clsGUI, container))
        clsModule._container.style.assert_any_call("width: 100%; height: auto;")
        self.assertEqual(self.clsUI.label.call_args_list, [call(title), *map(call, fields.values())])
        self.assertIs(clsModule._title, self.elements["label"][0])
        self.assertEqual(set(clsModule._fields), set(fields))
        for index, name in enumerate(fields, start=1):
            field = clsModule._fields[name]
            self.assertIs(field["element"], self.elements["label"][index])
            self.assertIs(field["element"].clsParent, clsModule._container)
            self.assertEqual(field["update"], self.clsGUI.mUpdateText)

    def test_header(self):
        self.mCheckModule(self.clsGUI.mHeader, self.clsGUI.clsHeaderModule, "_headerContainer", "Header",
                          {"city_search": "NRW: 20°C", "Rosenheim": "Bayern: 10 km/h"})

    def test_linkes_modul(self):
        self.mCheckModule(self.clsGUI.mLeftModule, self.clsGUI.clsLeftModule, "_leftContainer", "Links",
                          {"Heute": "Gut: 20°C", "Prognose": "Stadt: 20°C", "Karte": "Welt: 20°C"})

    def test_mittleres_modul(self):
        self.mCheckModule(self.clsGUI.mCenter, self.clsGUI.clsCenterModule, "_centerContainer", "Center",
                          {"Stündliche Vorhersage": "Temperatur: 20°C"})

    def test_rechtes_modul(self):
        self.mCheckModule(self.clsGUI.mRight, self.clsGUI.clsRightModule, "_rightContainer", "Right",
                          {"wind_speed": "Windgeschwindigkeit: 12 Km/h"})

    def test_text_am_vorhandenen_element_aendern(self):
        clsLabel = Mock()

        self.clsGUI.mUpdateText(clsLabel, "Neu")

        self.assertEqual(clsLabel.mock_calls, [call.set_text("Neu")])
        self.clsUI.label.assert_not_called()

    def test_hintergrundbilder_und_css(self):
        for eState, image in (
            (E_WeatherBackground.SUNNY, "Sunny.png"), (E_WeatherBackground.CLOUDY, "Cloudy.png"),
            (E_WeatherBackground.RAINY, "Rainy.png"), (E_WeatherBackground.SNOWY, "Snowy.png"),
            (E_WeatherBackground.NIGHT, "Night.png"),
        ):
            with self.subTest(zustand=eState):
                self.clsUI.reset_mock()

                self.clsGUI.mUpdateBackground(eState)

                self.clsUI.query.assert_called_once_with("body")
                clsStyle = self.clsUI.query.return_value.style
                clsStyle.assert_called_once()
                css = clsStyle.call_args.args[0]
                properties = dict(item.strip().split(":", 1) for item in css.split(";") if item.strip())
                self.assertEqual({key: value.strip() for key, value in properties.items()}, {
                    "background-image": f'url("/background/{image}")', "background-size": "cover",
                    "background-position": "center", "background-repeat": "no-repeat",
                    "background-attachment": "fixed", "min-height": "100vh",
                })

    def test_unbekannter_zustand_laesst_hintergrund_unveraendert(self):
        self.clsGUI.mUpdateBackground(None)
        self.assertEqual(self.clsUI.mock_calls, [])
