import cocotb

from cocotb.clock import Clock
from cocotb.triggers import Timer, RisingEdge

from thermotwin.thermal_model import ThermalChamber
from thermotwin.thermocouple import TypeK
from thermotwin.sensor_interface import MAX31856Model


@cocotb.test()
async def test_thermal_to_verilog(dut):

    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    dut.reset.value = 1
    dut.start.value = 0
    dut.fault_status.value = 0

    await Timer(30, unit="ns")
    dut.reset.value = 0

    # Existing Python thermal components
    chamber = ThermalChamber()
    chamber.set_heater(100)

    sensor = MAX31856Model()

    async def send_to_verilog(register):

        dut.sensor.temperature_register.value = register

        await Timer(20, unit="ns")

        dut.start.value = 1
        await RisingEdge(dut.clk)
        dut.start.value = 0

        for _ in range(2000):

            await RisingEdge(dut.clk)

            if int(dut.done.value) == 1:

                return int(
                    dut.temperature_milli_celsius.value.to_signed()
                )

        raise AssertionError("Verilog SPI transaction timed out")

    dut._log.info("THERMOTWIN PYTHON + VERILOG INTEGRATION")

    for step in range(1, 11):

        # Update thermal chamber
        temperature = chamber.update(dt=10)

        # Calculate Type-K thermocouple voltage
        voltage = TypeK.voltage(
            temperature,
            chamber.ambient_temperature
        )

        # Convert voltage into MAX31856 digital reading
        measured_temperature = sensor.convert(voltage)

        # Convert digital count into MAX31856 24-bit register
        raw = sensor.digital_count
        register = (raw & 0x7FFFF) << 5

        # Send sensor register to actual Verilog simulation
        rtl_temperature = await send_to_verilog(register)

        expected = round(measured_temperature * 1000)

        assert abs(rtl_temperature - expected) <= 8, (
            f"Mismatch: Python={expected}, RTL={rtl_temperature}"
        )

        dut._log.info(
            f"Step {step}: "
            f"Chamber={temperature:.3f}°C | "
            f"Python Sensor={measured_temperature:.3f}°C | "
            f"Verilog={rtl_temperature / 1000:.3f}°C"
        )

    dut._log.info("FULL THERMAL-TO-RTL INTEGRATION: PASS")