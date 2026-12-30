from thermotwin.thermocouple import TypeK

# Test 1: Hot junction at 100°C, cold junction at 25°C
hot = 100.0
cold = 25.0

voltage = TypeK.voltage(hot, cold)

print("TYPE K THERMOCOUPLE TEST")
print("-----------------------")
print(f"Hot junction: {hot} °C")
print(f"Cold junction: {cold} °C")
print(f"Thermocouple voltage: {voltage:.4f} mV")
print(f"Thermocouple voltage: {voltage * 1000:.2f} µV")

# Test 2: Equal junction temperatures
zero_voltage = TypeK.voltage(100, 100)

print("\nEqual temperature test:")
print(f"Voltage: {zero_voltage:.6f} mV")

# Test 3: Reverse temperature difference
reverse_voltage = TypeK.voltage(25, 100)

print("\nReverse temperature test:")
print(f"Voltage: {reverse_voltage:.4f} mV")