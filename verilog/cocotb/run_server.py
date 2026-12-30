import os
import sys
from pathlib import Path

from cocotb_tools.runner import get_runner

ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT))

os.environ["PYTHONPATH"] = (
    str(ROOT) + os.pathsep + os.environ.get("PYTHONPATH", "")
)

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

build_dir = ROOT / "verilog/sim/cocotb_server_build"

runner.build(
    sources=sources,
    hdl_toplevel="thermotwin_cocotb_top",
    build_dir=build_dir,
    always=True,
    waves=True,
)

runner.test(
    hdl_toplevel="thermotwin_cocotb_top",
    test_module="test_thermotwin_server",
    test_dir=ROOT / "verilog/cocotb",
    build_dir=build_dir,
    extra_env={
        "PYTHONPATH": str(ROOT),
        "THERMOTWIN_HOST": os.environ.get(
            "THERMOTWIN_HOST", "127.0.0.1"
        ),
        "THERMOTWIN_PORT": os.environ["THERMOTWIN_PORT"],
    },
    waves=True,
)
