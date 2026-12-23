from enum import Enum, auto


class E_EventSource(Enum):
    """Ereignisquellen des Frontends."""

    APPLICATION_MANAGER     = 1
    COMMUNICATION_MANAGER   = 2
    DATA_MANAGER            = 3
    GUI_MANAGER             = 4
