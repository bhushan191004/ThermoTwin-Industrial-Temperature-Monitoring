"""
ThermoTwin: Type K Thermocouple Model
Based on NIST ITS-90 reference function.
Temperature range: 0 to 1372 °C.
"""

import math


class TypeK:

    # NIST coefficients. Output is in microvolts (µV).
    COEFFICIENTS = [
        -17.600413686,
        38.921204975,
        0.018558770032,
        -9.9457592874e-5,
        3.1840945719e-7,
        -5.6072844889e-10,
        5.6075059059e-13,
        -3.2020720003e-16,
        9.7151147152e-20,
        -1.2104721275e-23,
    ]

    A0 = 118.5976
    A1 = -1.183432e-4
    A2 = 126.9686

    @classmethod
    def temperature_to_emf(cls, temperature: float) -> float:

        if not 0 <= temperature <= 1372:
            raise ValueError("Temperature must be between 0 and 1372°C.")

        emf = sum(
            c * temperature ** i
            for i, c in enumerate(cls.COEFFICIENTS)
        )

        emf += cls.A0 * math.exp(
            cls.A1 * (temperature - cls.A2) ** 2
        )

        return emf / 1000.0  # Convert µV to mV

    @classmethod
    def voltage(cls, hot_temperature: float,
                cold_temperature: float) -> float:

        hot_emf = cls.temperature_to_emf(hot_temperature)
        cold_emf = cls.temperature_to_emf(cold_temperature)

        return hot_emf - cold_emf