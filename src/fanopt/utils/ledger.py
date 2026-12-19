"""JSONL ledger: a design hash, a row record, append, read, dedupe.

One JSON object per line, UTF-8, sorted keys. Every row carries
`schema_version: int` so future migrations are explicit. Numeric leaves are
rounded (6 digits by default) inside `design_hash` only.

`LedgerRow` is the V1 row schema; most of its fields are optional and
default to None.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from pathlib import Path
from typing import Any

import numpy as np

__all__ = [
    "DEFAULT_HASH_PRECISION",
    "SCHEMA_VERSION",
    "FailureCode",
    "LedgerRow",
    "Status",
    "Tier",
    "append_row",
    "dedupe_by_design_hash",
    "design_hash",
    "read_rows",
]


SCHEMA_VERSION: int = 2
"""Current ledger schema version. Bump on every field add/rename. Version 2
added the composite-key fields."""

DEFAULT_HASH_PRECISION: int = 6
"""Number of decimal digits to round numeric leaves to in design_hash."""


class Tier(int, Enum):
    """V1's simulation fidelity tier."""

    TIER_MINUS_ONE = -1  # 2D steady CFD slice
    TIER_ZERO = 0  # 3D steady CFD
    TIER_ONE = 1  # 3D unsteady CFD


# Not StrEnum: that changes str() and format() of the members, which rows on disk depend on.
class Status(str, Enum):  # noqa: UP042
    """Final status of an evaluation row."""

    OK = "ok"
    RETRIED = "retried"
    FAILED = "failed"
    REJECTED_HARD_CONSTRAINT = "rejected_hard_constraint"
    REJECTED_PRE_CFD = "rejected_pre_cfd"


class FailureCode(str, Enum):  # noqa: UP042
    """Enum of expected failure modes. None if status == OK.

    Add new codes here as failure modes are discovered; do NOT use bare
    strings in producer code.
    """

    CONFIG_MISMATCH = "config_mismatch"
    FEA_BENDING = "fea_bending"
    FEA_TENSION = "fea_tension"
    FEA_BEARING = "fea_bearing"
    FEA_COMBINED_TIP_DEFL = "fea_combined_tip_defl"
    FEA_COMBINED_PEAK_STRESS = "fea_combined_peak_stress"
    FEA_COMBINED_TORSION = "fea_combined_torsion"
    FEA_STRESS_TEST_FAIL = "fea_stress_test_fail"
    MASS_CAP = "mass_cap"
    COM_CAP = "com_cap"
    MFG_SCORE = "mfg_score"
    CFD_DIVERGED = "cfd_diverged"
    CFD_CFL_EXCEEDED = "cfd_cfl_exceeded"
    GEOMETRY_FAILED = "geometry_failed"
    CRASH = "crash"


def _round_leaves(obj: Any, precision: int) -> Any:
    """Walk `obj`, rounding every numeric leaf to `precision` digits.

    Doubles like 0.1+0.2 = 0.30000000000000004 silently break cross-session
    dedup if they leak into json.dumps. This pre-walk prevents that.
    Lists and tuples both serialize as JSON arrays, so we coerce tuple→list
    to keep the canonical form stable. A value that rounds to zero becomes
    +0.0, so the sign of zero (JSON writes "-0.0") is not part of the form.
    """
    if isinstance(obj, float | np.floating):
        rounded = round(float(obj), precision)
        return 0.0 if rounded == 0.0 else rounded
    if isinstance(obj, dict):
        return {k: _round_leaves(v, precision) for k, v in obj.items()}
    if isinstance(obj, list | tuple):
        return [_round_leaves(x, precision) for x in obj]
    if isinstance(obj, np.integer):
        return int(obj)
    return obj


def design_hash(params: dict, precision: int = DEFAULT_HASH_PRECISION) -> str:
    """Stable 24-hex hash of a canonical parameter dict.

    Rounds every numeric leaf to `precision` digits BEFORE json.dumps so
    double-precision noise across sessions/platforms does not leak in.
    blake2b/12-byte digest → 24-hex-char primary key, short enough to be
    a directory name.

    Known and left as it is: an integer and the equal float (``1`` and
    ``1.0``) hash differently, because JSON writes them differently.
    """
    rounded = _round_leaves(params, precision)
    canonical = json.dumps(rounded, sort_keys=True)
    return hashlib.blake2b(canonical.encode("utf-8"), digest_size=12).hexdigest()


@dataclass
class LedgerRow:
    """One evaluation row.

    Mandatory fields populate at row creation time. Most other fields are
    optional and filled in by downstream producers; `to_dict()` only
    enforces the mandatory set.

    The 7-tuple composite-key fields (design_hash + physics_hash +
    config_hash + material_hash + geometry_hash + fidelity + run_direction)
    are declared as Optional.

    This is the V1 row schema (its fields, tiers and failure codes), left
    unchanged; a measurement ledger is a new schema under its ADR.
    """

    # Mandatory
    schema_version: int
    design_hash: str
    tier: Tier
    status: Status
    wall_time_s: float
    timestamp_iso: str

    # Composite-key fields
    physics_hash: str | None = None
    config_hash: str | None = None
    material_hash: str | None = None
    geometry_hash: str | None = None
    run_direction: str | None = None  # 'productive' / 'return' for steady probes

    # Outcome
    failure_code: FailureCode | None = None
    retriable: bool | None = None
    retry_count: int = 0
    retry_history: list[str] = field(default_factory=list)

    # CFD intermediates
    cfl_max: float | None = None
    J_fan: float | None = None
    J_fan_delta: float | None = None
    J_fan_cycle_variance: float | None = None

    # Geometry / mass
    m_total_kg: float | None = None
    r_CoM_wrist_m: float | None = None
    I_wrist_kgm2: float | None = None

    # Stress-test fields
    stress_test_fail: bool | None = None

    # Free-form params snapshot (small dict)
    params: dict = field(default_factory=dict)

    # Producer-attached artifact paths (CFD outputs, STL files, etc.)
    artifacts: dict = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-stable dict.

        Validates mandatory fields are non-empty / non-default, and that
        `schema_version` is the current one. Floats are NOT rounded here —
        that only happens inside `design_hash`.
        """
        if self.schema_version != SCHEMA_VERSION:
            raise ValueError(
                f"schema_version must be {SCHEMA_VERSION}, got {self.schema_version!r}"
            )
        if not self.design_hash:
            raise ValueError("design_hash is required and must be non-empty")
        if not self.timestamp_iso:
            raise ValueError("timestamp_iso is required (use datetime.utcnow().isoformat())")
        if self.wall_time_s < 0:
            raise ValueError(f"wall_time_s must be ≥ 0, got {self.wall_time_s}")
        if self.retry_count < 0:
            raise ValueError(f"retry_count must be ≥ 0, got {self.retry_count}")
        return {
            "schema_version": self.schema_version,
            "design_hash": self.design_hash,
            "tier": int(self.tier),
            "status": self.status.value,
            "wall_time_s": self.wall_time_s,
            "timestamp_iso": self.timestamp_iso,
            "physics_hash": self.physics_hash,
            "config_hash": self.config_hash,
            "material_hash": self.material_hash,
            "geometry_hash": self.geometry_hash,
            "run_direction": self.run_direction,
            "failure_code": (self.failure_code.value if self.failure_code is not None else None),
            "retriable": self.retriable,
            "retry_count": self.retry_count,
            "retry_history": list(self.retry_history),
            "cfl_max": self.cfl_max,
            "J_fan": self.J_fan,
            "J_fan_delta": self.J_fan_delta,
            "J_fan_cycle_variance": self.J_fan_cycle_variance,
            "m_total_kg": self.m_total_kg,
            "r_CoM_wrist_m": self.r_CoM_wrist_m,
            "I_wrist_kgm2": self.I_wrist_kgm2,
            "stress_test_fail": self.stress_test_fail,
            "params": dict(self.params),
            "artifacts": dict(self.artifacts),
        }


def _numpy_scalars_to_builtin(obj: Any) -> Any:
    """Walk `obj`, turning numpy integers and floats into Python numbers for json.dumps."""
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    if isinstance(obj, dict):
        return {k: _numpy_scalars_to_builtin(v) for k, v in obj.items()}
    if isinstance(obj, list | tuple):
        return [_numpy_scalars_to_builtin(x) for x in obj]
    return obj


def append_row(jsonl_path: Path | str, row: LedgerRow) -> None:
    """Append `row` to `jsonl_path` as one UTF-8 JSON line with sorted keys.

    numpy integers and floats inside `params` and `artifacts` are written as
    Python numbers. Known and left as it is: non-finite floats are written
    as bare ``NaN`` / ``Infinity`` tokens, which strict JSON readers reject.
    """
    path = Path(jsonl_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    record = row.to_dict()
    record["params"] = _numpy_scalars_to_builtin(record["params"])
    record["artifacts"] = _numpy_scalars_to_builtin(record["artifacts"])
    line = json.dumps(record, sort_keys=True, ensure_ascii=False)
    with path.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def read_rows(
    jsonl_path: Path | str, *, expected_schema_version: int | None = SCHEMA_VERSION
) -> list[dict[str, Any]]:
    """Read every JSONL row from `jsonl_path`. Skips blank lines.

    Returns raw dicts; producers can re-validate via LedgerRow if they
    need the typed view. Raises on malformed JSON, except that a last line
    with no newline that does not parse is an interrupted write and is
    skipped. Raises, naming file and line, on a row whose `schema_version`
    is missing or is not `expected_schema_version`; pass ``None`` to read
    rows of any version.
    """
    path = Path(jsonl_path)
    if not path.exists():
        return []
    out: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for i, line in enumerate(f, start=1):
            s = line.strip()
            if not s:
                continue
            try:
                row = json.loads(s)
            except json.JSONDecodeError as e:
                if not line.endswith("\n"):
                    break
                raise ValueError(f"{path}:{i}: malformed JSONL: {e}") from e
            if expected_schema_version is not None:
                version = row.get("schema_version")
                if version != expected_schema_version:
                    raise ValueError(
                        f"{path}:{i}: schema_version is {version!r}, "
                        f"expected {expected_schema_version}"
                    )
            out.append(row)
    return out


_NOT_GOOD_STATUSES = frozenset(
    {Status.FAILED.value, Status.REJECTED_HARD_CONSTRAINT.value, Status.REJECTED_PRE_CFD.value}
)


def _timestamp_instant(row: dict[str, Any]) -> datetime:
    """The row's `timestamp_iso` as an instant; a stamp with no offset is read as UTC.

    A row with no timestamp sorts before every other. Raises ValueError on a
    stamp that is not ISO 8601.
    """
    text = row.get("timestamp_iso")
    if not text:
        return datetime.min.replace(tzinfo=UTC)
    parsed = datetime.fromisoformat(text)
    return parsed if parsed.tzinfo is not None else parsed.replace(tzinfo=UTC)


def dedupe_by_design_hash(
    rows: Iterable[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Keep one row per design_hash: the most recent good one, else the most recent.

    A row whose `status` is failed or a rejection never replaces a row of
    the same design that is not, whatever their times. Among rows of the
    same kind the most recent `timestamp_iso` wins, compared as instants
    (so time zones are honoured), not as text.

    Dedup is on design_hash alone; the composite-key fields are not
    compared.
    """
    by_hash: dict[str, tuple[tuple[bool, datetime], dict[str, Any]]] = {}
    for row in rows:
        h = row.get("design_hash")
        if not h:
            continue
        rank = (row.get("status") not in _NOT_GOOD_STATUSES, _timestamp_instant(row))
        existing = by_hash.get(h)
        if existing is None or rank >= existing[0]:
            by_hash[h] = (rank, row)
    return [row for _, row in by_hash.values()]
