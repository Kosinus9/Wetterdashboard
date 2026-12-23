# AGENTS.md – Wetterdashboard Frontend

## Geltungsbereich
Diese Anweisungen gelten für `frontend/` und dessen Unterverzeichnisse. Die Backend-Architektur bleibt unverändert. Die Notion-Dokumentation ist die fachliche Referenz.

## Schutz der Anweisungsdatei
- Codex darf `AGENTS.md` ausschließlich lesen, niemals erstellen, ändern, umbenennen oder löschen. Änderungen an dieser Datei erfolgen ausschließlich durch Yannick oder durch einen von ihm ausdrücklich beauftragten Assistenten außerhalb von Codex. Bei Änderungsbedarf nur einen Vorschlag melden.

## Projektstruktur
```text
frontend/
├── main.py
├── application/
│   ├── CLS_ApplicationManager.py
│   └── CLS_DataManager.py
├── core/
│   └── CLS_GenericManager.py
├── domain/
│   └── DUT/
│       ├── ENUM/
│       └── STRUCT/
├── infrastructure/
│   ├── CLS_CommunicationManager.py
│   ├── CLS_GUIManager.py
│   └── widgets/
│       └── CLS_GenericWidgetModule.py
└── tests/
```
`__init__.py`-Dateien nur bei konkretem technischem Bedarf hinzufügen. Keine leeren `__init__.py`-Dateien vorsorglich erstellen. Bestehende Dateien nicht ungefragt verschieben oder überschreiben.

## Namenskonventionen
- Klassen: `CLS_` + PascalCase, z. B. `CLS_DataManager`.
- Klasseninstanzen: `cls` + PascalCase, z. B. `clsDataManager`.
- Methoden: `m` + PascalCase ohne Unterstrich, z. B. `mReportEvent`, `mReportError`, `mExecuteCommand`. Abstrakte Methoden und ihre Implementierungen verwenden denselben Namen. Python-Spezialmethoden wie `__init__` bleiben unverändert; freie Funktionen folgen den üblichen Python-Konventionen.
- Enums: `E_` + PascalCase; Enum-Mitglieder in Großbuchstaben. Vorgeschlagene Typen: `E_CommandType`, `E_EventType`, `E_ErrorCode`.
- Enum-Variablen, Attribute und Parameter: `e` + PascalCase, z. B. `eCommandType`, `eEventType`.
- Datenstrukturen: `ST_` + PascalCase (insbesondere Dataclasses), z. B. `ST_WeatherData`.
- Strukturinstanzen, Attribute und Parameter: `st` + PascalCase, z. B. `stWeatherData`, `stData`.
- Die Namenskonventionen gelten bei jeder neuen Deklaration und bei allen zugehörigen Verwendungen. Klasseninstanz-Parameter folgen ebenfalls dem Präfix `cls`. Bei unklaren Typen keine Präfixe oder Typen erfinden, sondern nachfragen.
- Python-Dateien tragen exakt den Namen des enthaltenen Typs, einschließlich Präfix. Technische Dateien wie `main.py` und `__init__.py` behalten ihre üblichen Namen.
- Schichtverzeichnisse klein schreiben; `DUT`, `ENUM`, `STRUCT` groß schreiben.
- Dokumentation auf Deutsch; bestehende englische technische Bezeichner beibehalten. Nicht festgelegte Namenskonventionen vor ihrer verbindlichen Einführung abstimmen.

## Architektur und Verantwortlichkeiten
- `CLS_ApplicationManager`: koordiniert Initialisierung, Ereignisse, Befehle und periodische Aktualisierung; verarbeitet Wetterdaten nicht selbst.
- `CLS_GenericManager`: gemeinsame Basisklasse für Communication, Data und GUI Manager; standardisierte Ereignis- und Fehlermeldung sowie abstrakte Befehlsschnittstelle.
- `CLS_CommunicationManager`: HTTP-Kommunikation mit dem Backend, Prüfung des HTTP-Status und unveränderte Weitergabe der Rohdaten an den Data Manager.
- `CLS_DataManager`: Validierung, Verarbeitung, Cache und Bereitstellung der Wetterdaten für die GUI.
- `CLS_GUIManager`: Darstellung, Layout und Benutzerinteraktionen mit NiceGUI; keine fachliche Datenvalidierung oder Backend-Kommunikation.
- `CLS_GenericWidgetModule`: generischer grafischer Container. Der GUI Manager verwendet ihn durch Komposition. Keine separaten Widget-Klassen für die 13 Module der V1 ohne Freigabe.
- Ereignisse und Fehler gehen über die gemeinsame Callback-Schnittstelle an den Application Manager; dieser entscheidet über Reaktionen. Wetterdaten fließen direkt vom Communication Manager zum Data Manager und von dort zur GUI.
- Dokumentierte Schnittstellen: `on_event`, `mReportEvent(eEventType)`, `mReportError()` und `mExecuteCommand(eCommandType, stData)`. Nicht bestätigte Signaturen und Typen nicht erfinden.

## Aktuelle Entwicklungsphase
- Zunächst nur die ausdrücklich beauftragten Klassenskelette und Enum-Deklarationen erstellen, ohne Geschäftslogik. Gemäß Implementierungsplan mit `CLS_GenericManager` beginnen und Klassen einzeln bearbeiten, sofern nicht anders beauftragt.
- Keine nicht bestätigten Enum-Werte, Datenfelder, API-Endpunkte oder Fehlercodes erfinden.
- Keine zusätzlichen Abhängigkeiten oder Architekturänderungen ohne Zustimmung. Python-Umgebung `.venv` nicht versionieren. NiceGUI 4.2.0 ist lokal installiert; Abhängigkeiten in `requirements.txt` nachvollziehbar dokumentieren.
- Git-Commits, Pushes, Branch-Erstellung und Pull Requests erfolgen manuell durch Yannick, sofern nicht ausdrücklich anders beauftragt.
- Bei widersprüchlichen oder fehlenden Anforderungen Rückfrage stellen. Keine offenen Architekturentscheidungen eigenständig treffen.
