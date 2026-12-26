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

Der Startbefehl der Anwendung wird noch ergänzt.

Das Verzeichnis `.venv/` soll über `.gitignore` ausgeschlossen werden. Die Abhängigkeitsdatei wird dagegen versioniert.
