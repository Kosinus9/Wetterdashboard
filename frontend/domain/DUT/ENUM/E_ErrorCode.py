from enum import Enum, auto


class E_ErrorCode(Enum):
    """Fehlercodes des Frontends."""

    NO_ERROR                    = 0
    BACKEND_UNAVAILABLE         = 1
    CONNECTION_TIMEOUT          = 2
    CITY_NOT_FOUND              = 3
    INVALID_RESPONSE            = 4
    DATA_VALIDATION_ERROR       = 5
    DATA_PROCESSING_ERROR       = 6
    DATA_UNAVAILABLE            = 7
    GUI_INITIALIZATION_ERROR    = 8
    GUI_UPDATE_ERROR            = 9
    UNKNOWN_ERROR               = 10
