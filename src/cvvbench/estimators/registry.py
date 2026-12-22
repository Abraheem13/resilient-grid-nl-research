"""Arm registry (A1 §A6.1 IDs) -> estimator class, owner A6. B1 droop (control/droop.py) and B_nc have none."""
from .baselines import B2, B3, B4, B5, B6, B7, B8, U1
from .gp import B9
from .meta import B10
from .nl import N0, N1, N2, N3
from .reference_arms import B0, U2

ARMS = {c.arm_id: c for c in (B0, B2, B3, B4, B5, B6, B7, B8, B9, B10, N0, N1, N2, N3, U1, U2)}
LEARNING_ARMS = ("N0", "N1", "N2", "N3", "B9", "B10")     # D-019 item 7: unit tests on synthetic data only
