import json
import os
import socket
import subprocess
import sys
import time

from datetime import datetime
from pathlib import Path


class ThermoTwinSource:

    name = "THERMOTWIN"

    def __init__(self, fault_channel="None", sampling_interval_s=1.0):

        self.root = Path(__file__).resolve().parents[1]
        self.fault_channel = fault_channel
        self.sampling_interval_s = sampling_interval_s

        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind(("127.0.0.1", 0))
        self.server.listen(1)
        self.server.settimeout(60)

        host, port = self.server.getsockname()

        env = os.environ.copy()
        env["THERMOTWIN_HOST"] = host
        env["THERMOTWIN_PORT"] = str(port)
        env["PYTHONPATH"] = (
            str(self.root) + os.pathsep + env.get("PYTHONPATH", "")
        )

        log_path = self.root / "verilog" / "sim" / "thermotwin_service.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)

        self.log_file = open(log_path, "w", encoding="utf-8")

        runner_path = (
            self.root / "verilog" / "cocotb" / "run_server.py"
        )

        self.process = subprocess.Popen(
            [sys.executable, str(runner_path)],
            cwd=str(self.root),
            env=env,
            stdout=self.log_file,
            stderr=subprocess.STDOUT
        )

        self.connection = None
        self.connection_file = None

        try:
            self.connection, address = self.server.accept()
            self.connection.settimeout(120)
            self.connection_file = self.connection.makefile("rwb")

        except Exception:
            self.close()
            raise RuntimeError(
                "ThermoTwin simulation failed to connect. "
                "Check verilog/sim/thermotwin_service.log"
            )

        self.server.close()
        self.server = None

    def set_interval(self, interval):
        self.sampling_interval_s = float(interval)

    def read(self, enabled):

        if self.connection_file is None:
            raise RuntimeError("ThermoTwin simulation is not connected")

        request = {
            "enabled": {
                f"CH{i + 1}": bool(enabled.get(f"CH{i + 1}", False))
                for i in range(4)
            },
            "fault_channel": str(self.fault_channel),
            "dt": self.sampling_interval_s
        }

        self.connection_file.write(
            (json.dumps(request) + "\n").encode("utf-8")
        )
        self.connection_file.flush()

        response_line = self.connection_file.readline()

        if not response_line:
            raise RuntimeError("ThermoTwin simulation disconnected")

        response = json.loads(response_line.decode("utf-8"))

        return (
            datetime.now(),
            response["values"],
            response["status"]
        )

    def close(self):

        try:
            if self.connection_file is not None:
                self.connection_file.write(
                    b'{"command":"stop"}\n'
                )
                self.connection_file.flush()
                self.connection_file.close()
                self.connection_file = None

        except Exception:
            pass

        try:
            if self.connection is not None:
                self.connection.close()
                self.connection = None

        except Exception:
            pass

        if self.server is not None:
            try:
                self.server.close()
            except Exception:
                pass
            self.server = None

        if self.process is not None:
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.terminate()
                try:
                    self.process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    self.process.kill()
            self.process = None

        if self.log_file is not None:
            self.log_file.close()
            self.log_file = None
