import os
import json
import socket
import time

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import Timer, RisingEdge

from thermotwin.thermal_model import ThermalChamber
from thermotwin.thermocouple import TypeK
from thermotwin.sensor_interface import MAX31856Model


@cocotb.test()
async def persistent_thermotwin(dut):

    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    dut.reset.value = 1
    dut.start.value = 0
    dut.fault_status.value = 0

    await Timer(30, unit="ns")
    dut.reset.value = 0

    heaters = [40, 50, 60, 70]

    chambers = [
        ThermalChamber(
            initial_temperature=25.0,
            ambient_temperature=25.0
        )
        for _ in range(4)
    ]

    sensors = [MAX31856Model() for _ in range(4)]

    for chamber, heater in zip(chambers, heaters):
        chamber.set_heater(heater)

    async def send_to_verilog(register, fault):

        dut.sensor.temperature_register.value = register
        dut.fault_status.value = fault

        await Timer(20, unit="ns")

        dut.start.value = 1
        await RisingEdge(dut.clk)
        dut.start.value = 0

        for _ in range(2000):
            await RisingEdge(dut.clk)

            if int(dut.done.value) == 1:
                return {
                    "temperature": int(
                        dut.temperature_milli_celsius.value.to_signed()
                    ) / 1000.0,
                    "low": int(dut.low_temp.value),
                    "normal": int(dut.normal.value),
                    "warning": int(dut.warning.value),
                    "critical": int(dut.critical.value),
                    "fault": int(dut.any_fault.value)
                }

        raise RuntimeError("Verilog SPI transaction timed out")

    host = os.environ.get("THERMOTWIN_HOST", "127.0.0.1")
    port = int(os.environ["THERMOTWIN_PORT"])

    connection = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    connection.settimeout(120)

    for attempt in range(100):
        try:
            connection.connect((host, port))
            break
        except OSError:
            if attempt == 99:
                raise
            time.sleep(0.2)

    connection_file = connection.makefile("rwb")

    dut._log.info("THERMOTWIN PERSISTENT SIMULATION READY")

    try:
        while True:

            request_line = connection_file.readline()

            if not request_line:
                break

            request = json.loads(request_line.decode("utf-8"))

            if request.get("command") == "stop":
                break

            enabled = request.get("enabled", {})
            fault_channel = request.get("fault_channel", "None")
            dt = float(request.get("dt", 1.0))

            values = {}
            status = {}
            details = {}

            for index in range(4):

                channel = f"CH{index + 1}"

                if not enabled.get(channel, True):
                    values[channel] = None
                    status[channel] = "DISABLED"
                    continue

                temperature = chambers[index].update(dt=dt)

                voltage = TypeK.voltage(
                    temperature,
                    chambers[index].ambient_temperature
                )

                measured = sensors[index].convert(voltage)

                raw = sensors[index].digital_count
                register = (raw & 0x7FFFF) << 5

                fault = 1 if channel == fault_channel else 0

                result = await send_to_verilog(register, fault)

                values[channel] = round(result["temperature"], 3)

                if result["fault"]:
                    status[channel] = "FAULT: open circuit (RTL)"
                elif result["critical"]:
                    status[channel] = "CRITICAL"
                elif result["warning"]:
                    status[channel] = "WARNING"
                elif result["low"]:
                    status[channel] = "LOW"
                else:
                    status[channel] = "OK"

                details[channel] = {
                    "chamber_temperature": temperature,
                    "python_sensor_temperature": measured,
                    "verilog_temperature": result["temperature"],
                    "alarm": (
                        "CRITICAL" if result["critical"] else
                        "WARNING" if result["warning"] else
                        "LOW" if result["low"] else
                        "NORMAL"
                    ),
                    "fault": bool(result["fault"])
                }

            response = {
                "values": values,
                "status": status,
                "details": details
            }

            connection_file.write(
                (json.dumps(response) + "\n").encode("utf-8")
            )
            connection_file.flush()

    finally:
        connection_file.close()
        connection.close()

    dut._log.info("THERMOTWIN PERSISTENT SIMULATION STOPPED")
