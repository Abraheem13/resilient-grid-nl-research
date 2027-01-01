"""Volt/VAR optimisation under intermittent communication (design contract: docs/COMMLOSS_DESIGN.md).

Constants only. This module must not import torch or any sub-module: `certificate.py` is NumPy only and the Part 1
code never imports this package.
"""
COMMLOSS_ROOT = 20261230   # entropy of this sub-package's own SeedSequence tree (never cvvbench.data.seeds.root())
FEEDERS = ("case33bw", "case69")   # feeders with one PV unit per inverter and the aggregate SimBench shapes
T_C = 15                   # central command period, minutes (tick = 1 min)
GAMMA = 0.35               # local relaxation per minute
LAM = 1000.0               # voltage penalty weight, MW per p.u.^2
MARGIN = 0.005             # p.u.; the controller aims this far inside the limits
VLO = 0.95                 # lower voltage limit, p.u.
VHI = 1.05                 # upper voltage limit, p.u.
VTOL = 1e-4                # p.u.; a bus counts as violating when its excess is above this
