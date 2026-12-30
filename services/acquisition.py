"""Background acquisition thread: reads the source, updates shared state, logs to CSV."""
from __future__ import annotations

import threading
import time
from copy import deepcopy
from datetime import datetime

from config import CHANNEL_NAMES
from services.data_logger import DataLogger
from services.shared_state import SharedState
from services.simulator import SimulatedSource
from services.thermotwin_source import ThermoTwinSource


def create_source(settings: dict):
    if settings["mode"] == "SIMULATION":
        return SimulatedSource(settings["simulate_fault_channel"])

    if settings["mode"] == "THERMOTWIN":
        return ThermoTwinSource(
            fault_channel=settings["simulate_fault_channel"],
            sampling_interval_s=settings["sampling_interval_s"]
        )

    raise NotImplementedError("Hardware mode is added in Stage 3.")
class AcquisitionService:
    def __init__(self, state: SharedState, settings: dict):
        self.state = state
        self._lock = threading.RLock()
        self._settings = deepcopy(settings)

        self.logger = DataLogger(
            settings["data_dir"],
            settings["file_pattern"]
        )

        self._source = create_source(self._settings)
        self.state.set(mode=self._source.name)

        self._stop = threading.Event()
        self._thread = threading.Thread(
            target=self._run,
            name="acquisition",
            daemon=True
        )
        self._thread.start()

    # ---------- Controls ----------

    def start_acquisition(self) -> None:
        self.state.set(acquiring=True, last_error="")

    def stop_acquisition(self) -> None:
        self.state.set(acquiring=False, logging=False)

    def start_logging(self) -> str:
        """Returns an error message, or an empty string on success."""
        if not self.state.flags()["acquiring"]:
            return (
                "Start acquisition first - logging saves "
                "the readings that acquisition produces."
            )

        self.state.set(
            logging=True,
            rows_logged=0,
            last_error=""
        )
        return ""

    def stop_logging(self) -> None:
        self.state.set(logging=False)

    def get_settings(self) -> dict:
        with self._lock:
            return deepcopy(self._settings)

    def is_alive(self) -> bool:
        return self._thread.is_alive()

    def apply_settings(self, new: dict) -> tuple[bool, list[str]]:
        notes: list[str] = []

        with self._lock:
            old = self._settings

            mode_changed = old["mode"] != new["mode"]
            fault_changed = (
                old["simulate_fault_channel"]
                != new["simulate_fault_channel"]
            )

            if mode_changed or fault_changed:
                try:
                    new_source = create_source(new)
                except Exception as exc:
                    return False, [f"Could not apply settings: {exc}"]

                old_source, self._source = self._source, new_source

                try:
                    old_source.close()
                except Exception:
                    pass

            self._settings = deepcopy(new)

            self.logger.configure(
                new["data_dir"],
                new["file_pattern"]
            )

        if mode_changed:
            self.stop_acquisition()
            self.state.clear_history(include_latest=True)
            self.state.set(mode=new["mode"])

            notes.append(
                "Operating mode changed: acquisition and logging were "
                "stopped and the graph buffer was cleared. "
                "Press Start Acquisition on the Home page."
            )

        elif fault_changed:
            notes.append(
                "Simulated fault setting takes effect from the next sample."
            )

        notes.append(
            "Sampling/logging intervals, channel and storage changes "
            "apply from the next sample."
        )

        return True, notes

    def shutdown(self) -> None:
        self._stop.set()

    # ---------- Background thread loop ----------

    def _run(self) -> None:
        next_sample = 0.0
        last_log = None
        was_acq = False
        was_log = False

        while not self._stop.is_set():
            flags = self.state.flags()

            acq = flags["acquiring"]
            log_on = flags["logging"]

            now = time.monotonic()

            if acq and not was_acq:
                next_sample = now

            if log_on and not was_log:
                last_log = None

            was_acq, was_log = acq, log_on

            if acq and now >= next_sample:
                with self._lock:
                    cfg = deepcopy(self._settings)
                    source_name = self._source.name

                    try:
                        ts, values, status = self._source.read(
                            cfg["channels_enabled"]
                        )

                    except Exception as exc:
                        ts = datetime.now()
                        values = {
                            ch: None for ch in CHANNEL_NAMES
                        }
                        status = {
                            ch: f"FAULT: read error ({exc})"
                            for ch in CHANNEL_NAMES
                        }

                next_sample += cfg["sampling_interval_s"]

                if next_sample < now:
                    next_sample = now + cfg["sampling_interval_s"]

                self.state.push({
                    "timestamp": ts,
                    "values": values,
                    "status": status,
                    "source": source_name
                })

                if log_on and (
                    last_log is None
                    or now - last_log
                    >= cfg["logging_interval_s"] - 0.05
                ):
                    self._log(ts, values)
                    last_log = now

            self._stop.wait(0.05)

    def _log(self, ts, values) -> None:
        try:
            path = self.logger.write(ts, values)

        except OSError as exc:
            self.state.set(
                logging=False,
                last_error=f"Logging stopped: {exc}"
            )
            return

        self.state.add_rows(1, str(path))