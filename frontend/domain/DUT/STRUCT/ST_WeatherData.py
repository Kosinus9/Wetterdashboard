from dataclasses                                                            import dataclass
from domain.DUT.STRUCT.Struct_WeatherData.ST_LocationData                   import ST_LocationData
from domain.DUT.STRUCT.Struct_WeatherData.ST_CurrentWeatherData             import ST_CurrentWeatherData


"""
zusammengefasste Wetterdaten
"""
@dataclass
class ST_WeatherData:

    stLocationData:             ST_LocationData    
    stCurrentWeatherData:       ST_CurrentWeatherData
  
