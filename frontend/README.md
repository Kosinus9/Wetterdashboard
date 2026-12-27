# Wetterdashboard
AKI Gruppe A-3.1

## Entwicklungsumgebung – Frontend (Windows)

Voraussetzungen: Python 3, Git und PowerShell. Die genaue Python-Version wird noch festgelegt.

### Virtuelle Umgebung erstellen

Im Projektverzeichnis:

```powershell
cd frontend
py --version
py -m venv .venv
```

Die virtuelle Umgebung isoliert die Python-Abhängigkeiten des Frontends.

### Virtuelle Umgebung aktivieren

```powershell
.\.venv\Scripts\Activate.ps1
```

Bei erfolgreicher Aktivierung erscheint `(.venv)` am Anfang der Eingabeaufforderung.

Falls PowerShell die Skriptausführung blockiert, kann die Richtlinie für die aktuelle Sitzung angepasst werden, sofern keine übergeordnete Richtlinie dies verhindert:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

Alternativ kann Python ohne Aktivierung direkt über `.\.venv\Scripts\python.exe` aufgerufen werden.

### Abhängigkeiten und Anwendungsstart

Nach der Aktivierung der virtuellen Umgebung werden alle benötigten Python-Abhängigkeiten im Verzeichnis `frontend/` installiert:

```powershell
python -m pip install -r requirements.txt
```

Das Frontend benötigt **NiceGUI 4.2.0**. Diese Version ist in der `requirements.txt` festgelegt (`nicegui==4.2.0`) und wird mit dem obigen Befehl automatisch zusammen mit den weiteren Abhängigkeiten installiert. Eine separate Installation von NiceGUI ist nicht erforderlich. Für den Download der Pakete wird eine Internetverbindung benötigt, sofern sie nicht bereits lokal verfügbar sind.

### Anwendung starten

Nach der Installation der Abhängigkeiten im Verzeichnis `frontend/`:

```powershell
python main.py
```

NiceGUI startet die Weboberfläche im Browser. Die Anwendung befindet sich noch in der Entwicklung; die aktuelle GUI enthält teilweise Platzhalter und ist noch nicht mit dem produktiven Backend verbunden.

Das Verzeichnis `.venv/` soll über `.gitignore` ausgeschlossen werden. Die Abhängigkeitsdatei wird dagegen versioniert.

## Frontend-Architektur

| Komponente | Aufgabe |
| --- | --- |
| `CLS_ApplicationManager` | Initialisierung und Koordination von Managern, Ereignissen und Befehlen. |
| `CLS_GenericManager` | Gemeinsame Basisklasse und Schnittstellen für die Manager. |
| `CLS_CommunicationManager` | Vorgesehene HTTP-Kommunikation mit dem Backend und Weitergabe der Rohdaten. |
| `CLS_DataManager` | Validierung, Verarbeitung und Bereitstellung der Wetterdaten für die GUI. |
| `CLS_GUIManager` | Aufbau des Dashboards und Benutzerinteraktionen mit NiceGUI. |
| `CLS_GenericWidgetModule` | Wiederverwendbare grafische Containermodule. |
| `CLS_Logger` | Zentrale Dateiprotokollierung und Archivierung der Logdatei. |

Die detaillierte Architekturbeschreibung und die Schnittstellen werden in der Notion-Projektdokumentation gepflegt.

## Aktueller Entwicklungsstand

Stand: 26.12.2026 (Branch `feature_data_manager`).

- Grundarchitektur, zentrale Manager, Datenstrukturen und Ereignis-/Befehlsschnittstellen vorhanden.
- Logger einschließlich Dateiprotokollierung und Log-Archivierung implementiert; automatisierte Tests vorhanden.
- GUI-Grundlayout mit generischen Widget-Modulen und Wetterhintergründen vorhanden; Anzeigewerte teilweise noch Platzhalter.
- Data Manager in Entwicklung: Einlesen simulierter JSON-Rohdaten, Ereignisweiterleitung und Aufbau der Wetterdatenstrukturen implementiert. Die Methode `mValidateAndBuildDataStructure` zur Prüfung und Filterung der Rohdaten ist vorhanden, aber noch nicht in `mProcessWeatherData` integriert.
- Reale HTTP-Kommunikation mit dem Backend, Anbindung der verarbeiteten Wetterdaten an die GUI und weitere Dashboard-Funktionen noch offen.

## Backend-Simulation

Solange die HTTP-Kommunikation noch nicht implementiert ist, liest der Data Manager die Wetterdaten beim Initialisieren aus folgender lokaler Datei (relativ zu `frontend/`):

```text
tests/dataBackendSimulation/weatherData_test.json
```

Die JSON-Daten enthalten die Bereiche `LocationData` und `CurrentWeather`. Sie werden in `ST_LocationData` und `ST_CurrentWeatherData` überführt und in `ST_WeatherData` zusammengefasst.

**Hinweis:** Die Testdatei ist aktuell nicht im Repository enthalten; JSON-Dateien werden durch `.gitignore` ausgeschlossen. Für den Simulationstest muss die Datei lokal im angegebenen Verzeichnis bereitgestellt werden. Fehlt die Datei oder ist ihr Inhalt ungültig, wird ein Fehler protokolliert und es werden keine simulierten Wetterdaten verarbeitet.

## Tests und Diagnose

Die vorhandenen Logger-Tests können bei aktivierter virtueller Umgebung aus dem Verzeichnis `frontend/` gestartet werden:

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

Die zentrale Logdatei wird automatisch im Verzeichnis `frontend/logs/` erstellt:

```text
logs/frontend.log
```

Sie enthält Zeitstempel, Schweregrad, Quelle und Meldung. Beim Überschreiten der maximalen Dateigröße von 5 MiB wird die Logdatei archiviert.
