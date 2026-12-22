"""Plant protocol (A8 §2). The core uses one implementation, `fixed_point_ac.ACPlant`."""
from __future__ import annotations

from typing import Protocol

import numpy as np


class Plant(Protocol):
    n_der: int

    def solve(self, S: np.ndarray, V0: np.ndarray | None = None) -> np.ndarray:
        """Complex non-slack bus voltages for complex injections S (p.u., generator convention)."""

    def vm_der(self, V: np.ndarray) -> np.ndarray:
        """|V| at the DER buses."""

    def sens_q(self, V: np.ndarray) -> np.ndarray:
        """Exact d|V_der|/dQ_der (p.u./MVAr), n_der x n_der, from the polar power-flow Jacobian at V."""
