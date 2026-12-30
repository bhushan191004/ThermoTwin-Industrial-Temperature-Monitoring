import os
import sys
from pathlib import Path

from cocotb_tools.runner import get_runner

ROOT = Path(__file__).resolve().parents[2]

# Make project packages available to Cocotb.
project_path = str(ROOT)
existing_path = os.environ.get("PYTHONPATH", "")

os.environ["PYTHONPATH"] = (
    project_path
    + os.pathsep
    + existing_path
)

sys.path.insert(0, project_path)

sources = [
    ROOT / "verilog/src/max31856_model.v",
    ROOT / "verilog/src/max31856_spi_reader.v",
    ROOT / "verilog/src/max31856_decoder.v",
    ROOT / "verilog/src/max31856_reader_system.v",
    ROOT / "verilog/src/temperature_alarm.v",
    ROOT / "verilog/src/max31856_fault_detector.v",
    ROOT / "verilog/src/thermotwin_monitor_system.v",
    ROOT / "verilog/src/thermotwin_cocotb_top.v",
]

runner = get_runner("icarus")

runner.build(
    sources=sources,
    hdl_toplevel="thermotwin_cocotb_top",
    build_dir=ROOT / "verilog/sim/cocotb_build",
    always=True,
    waves=True,
)

runner.test(
    hdl_toplevel="thermotwin_cocotb_top",
    test_module="test_thermotwin",
    test_dir=ROOT / "verilog/cocotb",
    build_dir=ROOT / "verilog/sim/cocotb_build",
    extra_env={"PYTHONPATH": str(ROOT)},
    waves=True,
)