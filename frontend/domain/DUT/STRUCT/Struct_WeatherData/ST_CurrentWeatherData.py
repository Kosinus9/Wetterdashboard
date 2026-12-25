from dataclasses                        import dataclass

"""
Aktuelle Wetterdaten
"""
@dataclass
class ST_CurrentWeatherData:
    timestamp:                  float            # Zeitstempel der Messung
    temperature:                float            # Temperatur
    humidity:                   float            # Luftfeuchtigkeit
    feels_like:                 float            # gefühlte Temperatur
    description:                str              # Wetterbeschreibung
    weather_code:               int              # Wettercode
    is_daytime:                 bool             # Tageszeit (True = Tag, False = Nacht)
    pressure:                   float            # Luftdruck
    visibility:                 float            # Sichtweite
    precipitation_probability:  float            # Niederschlagswahrscheinlichkeit
    
