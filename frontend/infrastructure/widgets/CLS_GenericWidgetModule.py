from typing                     import Any
from nicegui                    import ui
from infrastructure.CLS_Logger  import CLS_Logger

""" 
Bereitet die Referenzen vor, ohne UI-Elemente zu erzeugen 
"""
class CLS_GenericWidgetModule:
  
    def __init__(self, clsLogger: CLS_Logger):
        self._clsLogger = clsLogger             # Gemeinsamer Logger des GUI-Managers
        self._container = None                  # Referenz auf die NiceGUI-Karte
        self._title     = None                  # Referenz auf das Titelelement
        self._fields    = {}                    # Speichert Element und Callback je Feldname
        
#######################################################################
# Erstellt den grafischen Container des Moduls
    def mCreateContainer(self) -> None:
        if self._container is None:             # Verhindert doppelte Karten bei erneutem Aufruf
            self._container = ui.card().style(
                                                'background: rgba(255, 255, 255, 0.25);'
                                                'backdrop-filter: blur(10px);'
                                                'box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);'
                                                'border-radius: 15px;'
                                                'padding: 20px;')   

#######################################################################
# Konfiguriert den Titel und die Abmessungen des Containers
    def mConfigureLayout(
                            self,
                            title:  str,
                            width:  str,
                            height: str
                            ) -> None:

        self.mCreateContainer()                 # Stellt sicher, dass die Karte vor der Gestaltung existiert
        self._container.style(                  # Setzt Breite und Höhe der Karte als CSS-Werte
                                f"width: {width}; height: {height};"
                                )

        if self._title is None:                 # Legt den Titel nur beim ersten Aufruf an
            with self._container:               # Macht die Karte zum Ziel für neue UI-Elemente
                self._title = ui.label(title)   # Erstellt das Textlabel und speichert die Referenz
        else:
            self._title.set_text(title)         # Ändert nur den Text des vorhandenen Labels

#######################################################################
# Erstellt ein Anzeigefeld oder aktualisiert seinen Wert
    def mAddField(
                    self,
                    field_name:       str,
                    element_type,
                    update_callback,
                    value:            Any = None
                    ) -> None:
        
        self.mCreateContainer()

        if field_name in self._fields:
            field    = self._fields[field_name]
            element  = field["element"]
            callback = field["update"]
            callback(element, value)            # Verwendet den beim Anlegen gespeicherten Callback
        else:
            with self._container:               # Erstellt das neue Feld innerhalb der Karte
                element = element_type(value)

            self._fields[field_name] = {
                "element": element,
                "update": update_callback
            }

#######################################################################
# Entfernt einzelne oder mehrere Anzeigefelder und behält Container und Titel bei
    def mRemoveField(self, field_names: str | list[str]) -> None:
        
        if isinstance(field_names, str):
            field_names = [field_names]         # Verarbeitet auch einen einzelnen Namen als Liste

        for field_name in field_names:
            if field_name not in self._fields:
                self._clsLogger.mLog(
                                        source  = "CLS_GenericWidgetModule.mRemoveField",
                                        level   = "WARNING",
                                        message = f"Unbekanntes Anzeigefeld: {field_name}"
                                        )
                continue                        # Überspringt nur das unbekannte Feld

            field   = self._fields[field_name]
            element = field["element"]

            element.delete()                    # Entfernt das grafische Element aus der Karte
            del self._fields[field_name]        # Löscht den Eintrag erst nach erfolgreichem Entfernen

#######################################################################
# Aktualisiert bekannte Felder und protokolliert unbekannte Feldnamen
    def mUpdateData(self, field_updates: dict[str, Any]) -> None:
        
        for field_name, value in field_updates.items():
            if field_name not in self._fields:
                self._clsLogger.mLog(
                                        source  = "CLS_GenericWidgetModule.mUpdateData",
                                        level   = "WARNING",
                                        message = f"Unbekanntes Anzeigefeld: {field_name}"
                                        )
                continue                        # Überspringt nur das unbekannte Feld

            field    = self._fields[field_name]
            element  = field["element"]
            callback = field["update"]
            callback(element, value)            # Aktualisiert das Element über seinen gespeicherten Callback
