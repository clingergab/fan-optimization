"""Run SU2 on one case and keep what ADR-0015 row S20 says every run saves (also rows S3, S23).

A run folder holds: `case.cfg` (the full solver settings), the mesh (the geometry as simulated),
`history.csv` (force and moment at every step), `surface_flow_*.csv` (pressure on the wall at
intervals), `log.txt`, and `manifest.json` (mesh size and quality, the convergence record, the
time the run took).
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import time
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from fanopt.cfd.configs import read_settings
from fanopt.cfd.results import convergence_record, read_history

CONFIG_FILE_NAME = "case.cfg"
LOG_FILE_NAME = "log.txt"
HISTORY_FILE_NAME = "history.csv"
MANIFEST_FILE_NAME = "manifest.json"
SURFACE_FILE_PATTERN = "surface_flow*.csv"

_MESH_COUNT_LINE = re.compile(r"^\s*(NDIME|NELEM|NPOIN|MARKER_ELEMS)\s*=\s*(\d+)")
_MESH_MARKER_LINE = re.compile(r"^\s*MARKER_TAG\s*=\s*(\S+)")
_QUALITY_ROW = re.compile(
    r"^\|\s*(Orthogonality Angle \(deg\.\)|CV Face Area Aspect Ratio|CV Sub-Volume Ratio)\s*"
    r"\|\s*([-+0-9.eE]+)\s*\|\s*([-+0-9.eE]+)\s*\|",
    re.MULTILINE,
)


@dataclass(frozen=True)
class MeshSize:
    """Counts read from an SU2 mesh file; `marker_faces` is each boundary marker's face count."""

    dimensions: int
    cells: int
    points: int
    marker_faces: dict[str, int]


@dataclass(frozen=True)
class RunManifest:
    """What a run folder holds and how the run went; written as manifest.json."""

    command: list[str]
    processes: int
    return_code: int
    wall_time_s: float
    config_file: str
    mesh_file: str
    log_file: str
    history_file: str | None
    surface_pressure_files: list[str]
    mesh_size: MeshSize
    mesh_quality: dict[str, dict[str, float]] | None
    mesh_record: dict[str, Any] | None
    convergence: dict[str, Any] | None


class SolverFailedError(RuntimeError):
    """SU2 ended with an error. The run folder and its manifest are left for diagnosis."""

    def __init__(self, manifest: RunManifest, run_dir: Path) -> None:
        self.manifest = manifest
        super().__init__(
            f"SU2 ended with return code {manifest.return_code};"
            f" see {run_dir / manifest.log_file}"
        )


def solver_command(
    solver_path: Path, config_file: str, processes: int, mpirun_path: Path | None
) -> list[str]:
    """The command that runs SU2 on `processes` processors (through mpirun when more than one)."""
    if processes < 1:
        raise ValueError(f"processes must be at least 1, got {processes}")
    if processes > 1 and mpirun_path is None:
        raise ValueError("more than one process needs mpirun_path")
    if mpirun_path is None:
        return [str(solver_path), config_file]
    return [str(mpirun_path), "-n", str(processes), str(solver_path), config_file]


def mesh_size(mesh_path: Path) -> MeshSize:
    """Dimensions, cell and point counts, and each marker's face count, from an SU2 mesh file."""
    counts: dict[str, int] = {}
    markers: dict[str, int] = {}
    marker = ""
    with open(mesh_path, encoding="utf-8") as handle:
        for line in handle:
            if not line.lstrip().startswith(("N", "M")):
                continue
            tag = _MESH_MARKER_LINE.match(line)
            if tag:
                marker = tag.group(1)
                continue
            count = _MESH_COUNT_LINE.match(line)
            if count and count.group(1) == "MARKER_ELEMS":
                markers[marker] = int(count.group(2))
            elif count:
                counts[count.group(1)] = int(count.group(2))
    missing = [key for key in ("NDIME", "NELEM", "NPOIN") if key not in counts]
    if missing:
        raise ValueError(f"{mesh_path} is not an SU2 mesh: no {missing}")
    return MeshSize(
        dimensions=counts["NDIME"],
        cells=counts["NELEM"],
        points=counts["NPOIN"],
        marker_faces=markers,
    )


def mesh_quality_from_log(log_text: str) -> dict[str, dict[str, float]] | None:
    """The mesh quality table SU2 prints while it prepares the mesh; None if it is not there."""
    rows = {
        name: {"minimum": float(low), "maximum": float(high)}
        for name, low, high in _QUALITY_ROW.findall(log_text)
    }
    return rows or None


def run_case(
    run_dir: Path,
    config_text: str,
    mesh_path: Path,
    solver_path: Path,
    processes: int,
    mpirun_path: Path | None = None,
    mesh_record: Mapping[str, Any] | None = None,
) -> RunManifest:
    """Run SU2 in a new run folder and write its manifest. Raises SolverFailedError if SU2 fails.

    `mesh_record` is whatever the mesh's builder recorded of the geometry and mesh quality. The
    mesh is copied into the folder under the name the settings give it.
    """
    settings = read_settings(config_text)
    mesh_name = settings.get("MESH_FILENAME", "")
    if not mesh_name or Path(mesh_name).name != mesh_name:
        raise ValueError(f"the settings must name the mesh as a bare file name, got {mesh_name!r}")
    command = solver_command(solver_path, CONFIG_FILE_NAME, processes, mpirun_path)
    size = mesh_size(mesh_path)
    run_dir.mkdir(parents=True, exist_ok=True)
    if any(run_dir.iterdir()):
        raise FileExistsError(f"{run_dir} is not empty; every run gets a new folder")
    shutil.copy2(mesh_path, run_dir / mesh_name)
    (run_dir / CONFIG_FILE_NAME).write_text(config_text, encoding="utf-8")

    started = time.perf_counter()
    with open(run_dir / LOG_FILE_NAME, "w", encoding="utf-8") as log:
        finished = subprocess.run(
            command, cwd=run_dir, stdout=log, stderr=subprocess.STDOUT, check=False
        )
    wall_time_s = time.perf_counter() - started

    history_path = run_dir / HISTORY_FILE_NAME
    convergence: dict[str, Any] | None = None
    if history_path.exists():
        record = convergence_record(
            read_history(history_path).inner_iterations_used, int(settings["INNER_ITER"])
        )
        convergence = {
            "steps": int(record.inner_iterations_used.size),
            "inner_iteration_cap": record.inner_iteration_cap,
            "fraction_of_steps_at_cap": record.fraction_of_steps_at_cap,
            "median_inner_iterations": record.median_inner_iterations,
            "typical_step_at_minimum": record.typical_step_at_minimum,
            "passed": record.passed,
            "inner_iterations_used": record.inner_iterations_used.tolist(),
        }
    manifest = RunManifest(
        command=command,
        processes=processes,
        return_code=finished.returncode,
        wall_time_s=wall_time_s,
        config_file=CONFIG_FILE_NAME,
        mesh_file=mesh_name,
        log_file=LOG_FILE_NAME,
        history_file=HISTORY_FILE_NAME if history_path.exists() else None,
        surface_pressure_files=sorted(p.name for p in run_dir.glob(SURFACE_FILE_PATTERN)),
        mesh_size=size,
        mesh_quality=mesh_quality_from_log(
            (run_dir / LOG_FILE_NAME).read_text(encoding="utf-8", errors="replace")
        ),
        mesh_record=dict(mesh_record) if mesh_record is not None else None,
        convergence=convergence,
    )
    (run_dir / MANIFEST_FILE_NAME).write_text(
        json.dumps(asdict(manifest), indent=1), encoding="utf-8"
    )
    if finished.returncode != 0:
        raise SolverFailedError(manifest, run_dir)
    return manifest
