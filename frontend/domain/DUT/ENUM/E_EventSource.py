from enum import Enum


class E_EventSource(Enum):
    """Ereignisquellen des Frontends."""

    APPLICATION_MANAGER     = 1  # Ereignis aus der Anwendungssteuerung
    COMMUNICATION_MANAGER   = 2  # Ereignis aus der Backend-Kommunikation
    DATA_MANAGER            = 3  # Ereignis aus der Datenverwaltung
    GUI_MANAGER             = 4  # Ereignis aus der Benutzeroberfläche
