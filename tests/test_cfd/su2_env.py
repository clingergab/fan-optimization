"""Where the SU2 tests find the solver. Read once here; tests skip when it is not installed.

FANOPT_SU2_CFD: path of the SU2_CFD binary (otherwise the one on PATH, if any).
FANOPT_MPIRUN and FANOPT_SU2_PROCESSES: mpirun's path and the number of processes, for the slow run.
FANOPT_RUN_SLOW=1: also run the tests marked slow (ADR-0015 row S17's full plate run).
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

_SOLVER = os.environ.get("FANOPT_SU2_CFD") or shutil.which("SU2_CFD")
_MPIRUN = os.environ.get("FANOPT_MPIRUN")

SU2_CFD_PATH = Path(_SOLVER) if _SOLVER and Path(_SOLVER).exists() else None
MPIRUN_PATH = Path(_MPIRUN) if _MPIRUN else None
SU2_PROCESSES = int(os.environ.get("FANOPT_SU2_PROCESSES", "1"))
RUN_SLOW = os.environ.get("FANOPT_RUN_SLOW") == "1"
