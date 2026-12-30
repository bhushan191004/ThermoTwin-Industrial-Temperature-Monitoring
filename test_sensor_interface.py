from thermotwin.thermocouple import TypeK
from thermotwin.sensor_interface import MAX31856Model

sensor = MAX31856Model(cold_junction_temperature=25.0)

test_temperatures = [50, 100, 150, 200, 250]

print("MAX31856 SENSOR MODEL TEST")
print("=" * 65)
print(f"{'Actual (°C)':<15}{'Voltage (mV)':<18}{'Digital (°C)':<15}")

for actual_temperature in test_temperatures:

    voltage = TypeK.voltage(
        actual_temperature,
        25.0
    )

    measured = sensor.convert(voltage)

    print(
        f"{actual_temperature:<15}"
        f"{voltage:<18.4f}"
        f"{measured:<15.4f}"
    )