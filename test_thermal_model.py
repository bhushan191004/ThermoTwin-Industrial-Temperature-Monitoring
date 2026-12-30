from thermotwin.thermal_model import ThermalChamber

chamber = ThermalChamber()

print("Initial temperature:", chamber.temperature, "°C")

# Turn heater ON at 100%
chamber.set_heater(100)

print("\nHeating phase:")

for second in range(1, 11):
    temperature = chamber.update(dt=1)
    print(f"Second {second}: {temperature} °C")

# Turn heater OFF
chamber.set_heater(0)

print("\nCooling phase:")

for second in range(1, 11):
    temperature = chamber.update(dt=1)
    print(f"Second {second}: {temperature} °C")