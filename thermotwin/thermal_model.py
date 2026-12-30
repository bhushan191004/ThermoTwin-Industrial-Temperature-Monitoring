"""
ThermoTwin: Industrial Thermal Chamber Simulation

Models heating and cooling using a first-order thermal energy balance.
"""

from __future__ import annotations


class ThermalChamber:

    def __init__(
        self,
        initial_temperature: float = 25.0,
        ambient_temperature: float = 25.0,
        heat_capacity: float = 25000.0,
        heat_loss_coefficient: float = 45.0,
        heater_power: float = 4000.0
    ):

        self.temperature = float(initial_temperature)
        self.ambient_temperature = float(ambient_temperature)

        # Thermal properties
        self.heat_capacity = heat_capacity
        self.heat_loss_coefficient = heat_loss_coefficient
        self.heater_power = heater_power

        self.heater_percentage = 0.0

    def set_heater(self, percentage: float) -> None:

        if not 0 <= percentage <= 100:
            raise ValueError("Heater percentage must be between 0 and 100.")

        self.heater_percentage = percentage

    def update(
        self,
        dt: float = 1.0,
        disturbance_power: float = 0.0
    ) -> float:

        if dt <= 0:
            raise ValueError("Time step must be positive.")

        # Electrical heating power
        heating = (
            self.heater_power
            * self.heater_percentage / 100.0
        )

        # Heat lost to surroundings
        heat_loss = (
            self.heat_loss_coefficient
            * (self.temperature - self.ambient_temperature)
        )

        # Net thermal energy
        net_power = heating - heat_loss + disturbance_power

        # Temperature change using energy balance
        temperature_change = (
            net_power * dt / self.heat_capacity
        )

        self.temperature += temperature_change

        return round(self.temperature, 3)

    def reset(self, temperature: float | None = None) -> None:

        if temperature is None:
            temperature = self.ambient_temperature

        self.temperature = float(temperature)
        self.heater_percentage = 0.0