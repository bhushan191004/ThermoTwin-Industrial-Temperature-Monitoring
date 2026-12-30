from thermotwin.thermal_model import ThermalChamber
from thermotwin.thermocouple import TypeK

# Initialize industrial chamber
chamber = ThermalChamber(
    initial_temperature=25.0,
    ambient_temperature=25.0
)

# Turn heater ON
chamber.set_heater(100)

print("THERMOTWIN INTEGRATION TEST")
print("=" * 55)

print(
    f"{'Time(s)':<12}"
    f"{'Temperature(°C)':<20}"
    f"{'Voltage(mV)':<15}"
)

for second in range(1, 61):

    # Update thermal chamber
    temperature = chamber.update(dt=1)

    # Calculate thermocouple voltage
    voltage = TypeK.voltage(
        hot_temperature=temperature,
        cold_temperature=25.0
    )

    if second % 10 == 0:
        print(
            f"{second:<12}"
            f"{temperature:<20.3f}"
            f"{voltage:<15.4f}"
        )