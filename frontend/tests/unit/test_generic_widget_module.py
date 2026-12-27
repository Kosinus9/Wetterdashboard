"""Lebenszyklus der Karten und ihrer registrierten Felder."""

import unittest
from unittest.mock import Mock, call, patch

from infrastructure.widgets.CLS_GenericWidgetModule import CLS_GenericWidgetModule


class CLS_GenericWidgetModuleTests(unittest.TestCase):
    def setUp(self):
        self.clsUI = self.enterContext(patch("infrastructure.widgets.CLS_GenericWidgetModule.ui"))
        self.clsLogger = Mock()
        self.clsModule = CLS_GenericWidgetModule(self.clsLogger)
        self.clsFactory = Mock()
        self.clsUpdate = Mock()

    def test_karte_wird_erst_bei_bedarf_einmal_erstellt(self):
        self.assertIsNone(self.clsModule._container)
        self.assertIsNone(self.clsModule._title)
        self.assertEqual(self.clsModule._fields, {})
        self.clsUI.card.assert_not_called()
        self.clsModule.mCreateContainer()
        clsCard = self.clsModule._container
        self.clsModule.mCreateContainer()
        self.clsUI.card.assert_called_once_with()
        self.assertIs(clsCard, self.clsUI.card.return_value.style.return_value)
        self.assertIs(self.clsModule._container, clsCard)

    def test_layout_ersetzt_titeltext_und_abmessungen(self):
        self.clsModule.mConfigureLayout("Alt", "100%", "auto")
        clsTitle = self.clsModule._title
        self.clsModule.mConfigureLayout("Neu", "50%", "4rem")
        self.clsUI.label.assert_called_once_with("Alt")
        self.assertIs(self.clsModule._title, clsTitle)
        clsTitle.set_text.assert_called_once_with("Neu")
        self.clsModule._container.style.assert_called_with("width: 50%; height: 4rem;")

    def test_feld_ohne_startwert(self):
        self.clsModule.mAddField("Ort", self.clsFactory, self.clsUpdate)
        self.clsFactory.assert_called_once_with(None)
        self.assertIs(self.clsModule._fields["Ort"]["element"], self.clsFactory.return_value)
        self.assertIs(self.clsModule._fields["Ort"]["update"], self.clsUpdate)
        self.clsUpdate.assert_not_called()

    def test_erneutes_hinzufuegen_verwendet_urspruenglichen_callback(self):
        self.clsModule.mAddField("Ort", self.clsFactory, self.clsUpdate, "Berlin")
        clsOther = Mock()
        self.clsModule.mAddField("Ort", clsOther, clsOther, "Wien")
        clsOther.assert_not_called()
        self.clsFactory.assert_called_once_with("Berlin")
        self.clsUpdate.assert_called_once_with(self.clsFactory.return_value, "Wien")

    def test_mehrere_updates_trotz_unbekanntem_feld(self):
        clsA, clsB = Mock(), Mock()
        self.clsFactory.side_effect = [clsA, clsB]
        for name in ("A", "B"):
            self.clsModule.mAddField(name, self.clsFactory, self.clsUpdate)
        self.clsModule.mUpdateData({"A": 0, "X": 1, "B": None})
        self.assertEqual(self.clsUpdate.call_args_list, [call(clsA, 0), call(clsB, None)])
        self.clsLogger.mLog.assert_called_once_with(source="CLS_GenericWidgetModule.mUpdateData",
                                                    level="WARNING", message="Unbekanntes Anzeigefeld: X")
        self.assertEqual(set(self.clsModule._fields), {"A", "B"})

    def test_einzelnes_feld_entfernen_und_neu_anlegen(self):
        self.clsModule.mConfigureLayout("Kopf", "100%", "auto")
        clsCard, clsTitle = self.clsModule._container, self.clsModule._title
        clsOld, clsNew = Mock(), Mock()
        self.clsFactory.side_effect = [clsOld, clsNew]
        self.clsModule.mAddField("Ort", self.clsFactory, self.clsUpdate)
        self.clsModule.mRemoveField("Ort")
        clsOld.delete.assert_called_once_with()
        self.assertEqual(self.clsModule._fields, {})
        self.assertIs(self.clsModule._title, clsTitle)
        self.assertIs(self.clsModule._container, clsCard)
        clsCard.delete.assert_not_called()
        clsTitle.delete.assert_not_called()
        self.clsModule.mAddField("Ort", self.clsFactory, self.clsUpdate)
        self.assertIs(self.clsModule._fields["Ort"]["element"], clsNew)

    def test_mehrfaches_entfernen_warnt_und_setzt_fort(self):
        clsA, clsB, clsC = Mock(), Mock(), Mock()
        self.clsFactory.side_effect = [clsA, clsB, clsC]
        for name in ("A", "B", "C"):
            self.clsModule.mAddField(name, self.clsFactory, self.clsUpdate)
        self.clsModule.mRemoveField(["A", "A", "C"])
        clsA.delete.assert_called_once_with()
        clsC.delete.assert_called_once_with()
        clsB.delete.assert_not_called()
        self.assertEqual(set(self.clsModule._fields), {"B"})
        self.clsLogger.mLog.assert_called_once_with(source="CLS_GenericWidgetModule.mRemoveField",
                                                    level="WARNING", message="Unbekanntes Anzeigefeld: A")

    def test_leere_feldlisten_bleiben_ohne_wirkung(self):
        self.clsModule.mRemoveField([])
        self.clsModule.mUpdateData({})
        self.assertEqual(self.clsUI.mock_calls, [])
        self.clsLogger.mLog.assert_not_called()
