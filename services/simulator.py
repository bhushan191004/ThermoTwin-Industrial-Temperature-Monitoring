"""Simulated temperature source. Used ONLY in SIMULATION mode."""

from __future__ import annotations

import math
import random
import time
from datetime import datetime

from config import CHANNEL_NAMES


class SimulatedSource:
    """Generate simulated readings for four temperature channels."""

    name = "SIMULATION"

    def __init__(self, fault_channel: str = "None"):
        self.fault_channel = fault_channel
        self._rng = random.Random()

        self._base = {
            ch: 90.0 + 25.0 * i
            for i, ch in enumerate(CHANNEL_NAMES)
        }

        self._amp = {
            ch: 12.0 + 3.0 * i
            for i, ch in enumerate(CHANNEL_NAMES)
        }

        self._period = {
            ch: 60.0 + 17.0 * i
            for i, ch in enumerate(CHANNEL_NAMES)
        }

        self._walk = {
            ch: 0.0 for ch in CHANNEL_NAMES
        }

    def read(self, enabled: dict):
        ts = datetime.now()
        t = time.time()

        values: dict = {}
        status: dict = {}

        for i, ch in enumerate(CHANNEL_NAMES):

            if not enabled.get(ch, True):
                values[ch], status[ch] = None, "DISABLED"

            elif ch == self.fault_channel:
                values[ch], status[ch] = (
                    None,
                    "FAULT: open circuit (simulated)"
                )

            else:
                self._walk[ch] = (
                    self._walk[ch] * 0.97
                    + self._rng.gauss(0, 0.4)
                )

                v = (
                    self._base[ch]
                    + self._amp[ch] * math.sin(
                        2 * math.pi * t / self._period[ch] + i
                    )
                    + self._walk[ch]
                    + self._rng.gauss(0, 0.08)
                )

                values[ch] = round(v, 2)
                status[ch] = "OK"

        return ts, values, status

    def close(self) -> None:
        pass