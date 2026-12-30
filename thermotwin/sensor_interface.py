"""
ThermoTwin: MAX31856 Behavioural Sensor Model

Simulates thermocouple signal conversion into
a digital temperature reading.
"""

from thermotwin.thermocouple import TypeK


class MAX31856Model:

    RESOLUTION = 0.0078125

    def __init__(self, cold_junction_temperature=25.0):

        self.cold_junction_temperature = cold_junction_temperature
        self.temperature = 0.0
        self.digital_count = 0
        self.fault = False

    def convert(self, thermocouple_voltage):

        cold_emf = TypeK.temperature_to_emf(
            self.cold_junction_temperature
        )

        # Both values are already in millivolts.
        target_emf = thermocouple_voltage + cold_emf

        low = 0.0
        high = 1372.0

        for _ in range(40):

            middle = (low + high) / 2

            calculated_emf = TypeK.temperature_to_emf(middle)

            if calculated_emf < target_emf:
                low = middle
            else:
                high = middle

        measured_temperature = (low + high) / 2

        # Quantise to MAX31856 temperature resolution.
        self.digital_count = round(
            measured_temperature / self.RESOLUTION
        )

        self.temperature = (
            self.digital_count * self.RESOLUTION
        )

        return self.temperature