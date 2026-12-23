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

Die Installation von NiceGUI und der Startbefehl werden nach der Einrichtung ergänzt. Sobald eine `requirements.txt` vorliegt, können die Abhängigkeiten mit `python -m pip install -r requirements.txt` installiert werden.

Das Verzeichnis `.venv/` soll über `.gitignore` ausgeschlossen werden. Die Abhängigkeitsdatei wird dagegen versioniert.
