from enum import Enum


class E_Source(Enum):
    """Informationsquellen des Frontends."""

    APPLICATION_MANAGER     = 1  # Information aus der Anwendungssteuerung
    COMMUNICATION_MANAGER   = 2  # Information aus der Backend-Kommunikation
    DATA_MANAGER            = 3  # Information aus der Datenverwaltung
    GUI_MANAGER             = 4  # Information aus der Benutzeroberfläche
