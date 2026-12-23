from enum import Enum, auto


class E_CommandType(Enum):
    """Befehlsarten des Frontends."""

    INITIALIZE             = 1
    CHECK_CONNECTION       = 2
    SEARCH_CITY            = 3
    GET_CURRENT_WEATHER    = 4
    GET_HOURLY_FORECAST    = 5
    CHECK_CACHE            = 6
    PROCESS_WEATHER_DATA   = 7
    UPDATE_GUI             = 8
    SHOW_LOADING           = 9
    HIDE_LOADING           = 10
    DISPLAY_ERROR          = 11
