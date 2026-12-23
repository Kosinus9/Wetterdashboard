from enum import Enum, auto


class E_EventType(Enum):
    """Ereignisarten des Frontends."""

    INITIALIZED                 = 1
    CONNECTION_ESTABLISHED      = 2
    CITY_FOUND                  = 3
    CURRENT_WEATHER_RECEIVED    = 4
    HOURLY_FORECAST_RECEIVED    = 5
    CACHE_HIT                   = 6
    CACHE_MISS                  = 7
    WEATHER_DATA_READY          = 8
    CITY_SELECTED               = 9
    GUI_UPDATED                 = 10
    ERROR_OCCURRED              = 11
