from enum import Enum


class E_ErrorCode(Enum):
    """Fehlercodes des Frontends."""

    NO_ERROR                    = 0   # Kein Fehler
    BACKEND_UNAVAILABLE         = 1   # Backend nicht erreichbar
    CONNECTION_TIMEOUT          = 2   # Zeitlimit für den Verbindungsaufbau überschritten
    CITY_NOT_FOUND              = 3   # Gesuchte Stadt nicht gefunden
    INVALID_RESPONSE            = 4   # Ungültige Antwort des Backends
    DATA_VALIDATION_ERROR       = 5   # Datenvalidierung fehlgeschlagen
    DATA_PROCESSING_ERROR       = 6   # Datenverarbeitung fehlgeschlagen
    DATA_UNAVAILABLE            = 7   # Angeforderte Daten nicht verfügbar
    GUI_INITIALIZATION_ERROR    = 8   # Initialisierung der GUI fehlgeschlagen
    GUI_UPDATE_ERROR            = 9   # Aktualisierung der GUI fehlgeschlagen
    UNKNOWN_ERROR               = 10  # Unbekannter Fehler
