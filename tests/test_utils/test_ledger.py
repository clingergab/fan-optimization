"""Tests for fanopt.utils.ledger.

Validates the design_hash deterministic-rounding property (the spec's
canonical regression case from §6.2.5), the LedgerRow schema, JSONL
round-trip, and the dedupe-by-design-hash merger helper.
"""

from __future__ import annotations

import hashlib
import json
import multiprocessing
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pytest

from fanopt.utils.ledger import (
    DEFAULT_HASH_PRECISION,
    SCHEMA_VERSION,
    FailureCode,
    LedgerRow,
    Status,
    Tier,
    append_row,
    dedupe_by_design_hash,
    design_hash,
    read_rows,
)

# ---- design_hash ----------------------------------------------------------


def test_design_hash_deterministic_round_off_canonical_case() -> None:
    """Plan §6.2.5 required regression: {x: 0.1+0.2} == {x: 0.3}."""
    assert design_hash({"x": 0.1 + 0.2}) == design_hash({"x": 0.3})


def test_design_hash_nested_dict_round_off() -> None:
    """Plan §6.2.5 required regression: nested dicts also round."""
    assert design_hash({"nested": {"x": 0.1 + 0.2}}) == design_hash({"nested": {"x": 0.3}})


def test_design_hash_handles_lists_and_tuples_equivalently() -> None:
    """list and tuple serialize the same way under canonical JSON."""
    assert design_hash({"v": [0.1 + 0.2, 1.0]}) == design_hash({"v": (0.3, 1.0)})


def test_design_hash_handles_numpy_scalars() -> None:
    """np.float64 must round the same as Python float."""
    py = design_hash({"x": 0.3})
    npy = design_hash({"x": np.float64(0.3)})
    assert py == npy


def test_design_hash_distinguishes_unrelated_params() -> None:
    assert design_hash({"x": 0.3}) != design_hash({"x": 0.4})
    assert design_hash({"x": 0.3}) != design_hash({"y": 0.3})


def test_design_hash_24_hex_chars() -> None:
    """blake2b/12-byte digest → 24 hex chars."""
    h = design_hash({"x": 1.0})
    assert len(h) == 24
    assert all(c in "0123456789abcdef" for c in h)


def test_design_hash_sorted_keys_irrelevant_at_input() -> None:
    """{'a': 1, 'b': 2} and {'b': 2, 'a': 1} are the same dict — same hash."""
    assert design_hash({"a": 1, "b": 2}) == design_hash({"b": 2, "a": 1})


def test_design_hash_precision_param() -> None:
    """Coarser precision collapses near-equal values."""
    h_fine = design_hash({"x": 0.123456}, precision=6)
    h_coarse = design_hash({"x": 0.123457}, precision=4)
    h_coarse_2 = design_hash({"x": 0.123459}, precision=4)
    assert h_coarse == h_coarse_2  # both round to 0.1235
    assert h_fine != h_coarse_2


def test_design_hash_numpy_integer_serializable() -> None:
    """np.int64 must json-serialize without TypeError."""
    h = design_hash({"n": np.int64(5)})
    assert isinstance(h, str)


# ---- LedgerRow ------------------------------------------------------------


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row(**overrides):
    defaults = dict(
        schema_version=SCHEMA_VERSION,
        design_hash="a" * 24,
        tier=Tier.TIER_ZERO,
        status=Status.OK,
        wall_time_s=1.0,
        timestamp_iso=_now_iso(),
    )
    defaults.update(overrides)
    return LedgerRow(**defaults)


def test_minimal_row_validates() -> None:
    row = _row()
    d = row.to_dict()
    assert d["schema_version"] == SCHEMA_VERSION
    assert d["tier"] == 0
    assert d["status"] == "ok"
    assert d["failure_code"] is None
    assert d["retry_count"] == 0


def test_row_with_failure_code_serializes_enum_value() -> None:
    row = _row(
        status=Status.FAILED,
        failure_code=FailureCode.CFD_DIVERGED,
        retriable=True,
        retry_count=1,
    )
    d = row.to_dict()
    assert d["status"] == "failed"
    assert d["failure_code"] == "cfd_diverged"
    assert d["retriable"] is True
    assert d["retry_count"] == 1


def test_row_rejects_empty_design_hash() -> None:
    with pytest.raises(ValueError, match="design_hash"):
        _row(design_hash="").to_dict()


def test_row_rejects_empty_timestamp() -> None:
    with pytest.raises(ValueError, match="timestamp_iso"):
        _row(timestamp_iso="").to_dict()


def test_row_rejects_negative_wall_time() -> None:
    with pytest.raises(ValueError, match="wall_time_s"):
        _row(wall_time_s=-0.001).to_dict()


def test_row_rejects_negative_retry_count() -> None:
    with pytest.raises(ValueError, match="retry_count"):
        _row(retry_count=-1).to_dict()


def test_row_preserves_composite_key_fields() -> None:
    row = _row(
        physics_hash="b" * 24,
        config_hash="c" * 24,
        material_hash="d" * 24,
        geometry_hash="e" * 24,
        run_direction="productive",
    )
    d = row.to_dict()
    assert d["physics_hash"] == "b" * 24
    assert d["run_direction"] == "productive"


def test_row_preserves_artifacts_and_params() -> None:
    row = _row(
        params={"blade_count": 10, "panel_thickness_t0": 0.003},
        artifacts={"stl": "designs/abc/blade.stl"},
    )
    d = row.to_dict()
    assert d["params"]["blade_count"] == 10
    assert d["artifacts"]["stl"] == "designs/abc/blade.stl"


# ---- JSONL I/O ------------------------------------------------------------


def test_append_and_read_round_trip(tmp_path: Path) -> None:
    p = tmp_path / "results.jsonl"
    rows = [
        _row(design_hash="aaaa" + "0" * 20, wall_time_s=1.5),
        _row(design_hash="bbbb" + "0" * 20, wall_time_s=2.5, J_fan=0.05),
    ]
    for r in rows:
        append_row(p, r)
    loaded = read_rows(p)
    assert len(loaded) == 2
    assert loaded[0]["design_hash"] == "aaaa" + "0" * 20
    assert loaded[1]["J_fan"] == 0.05


def test_append_creates_parent_dir(tmp_path: Path) -> None:
    p = tmp_path / "sessions" / "s1" / "results.jsonl"
    append_row(p, _row())
    assert p.exists()


def test_read_rows_returns_empty_when_missing(tmp_path: Path) -> None:
    assert read_rows(tmp_path / "does_not_exist.jsonl") == []


def test_read_rows_skips_blank_lines(tmp_path: Path) -> None:
    p = tmp_path / "with_blanks.jsonl"
    line = json.dumps(_row().to_dict(), sort_keys=True)
    p.write_text(f"\n{line}\n\n{line}\n\n")
    rows = read_rows(p)
    assert len(rows) == 2


def test_read_rows_raises_on_malformed_json(tmp_path: Path) -> None:
    p = tmp_path / "broken.jsonl"
    p.write_text("not valid json\n")
    with pytest.raises(ValueError, match="malformed JSONL"):
        read_rows(p)


def test_jsonl_lines_are_sorted_keys(tmp_path: Path) -> None:
    """Producer must emit sorted-key JSON for cross-platform reproducibility."""
    p = tmp_path / "results.jsonl"
    append_row(p, _row())
    line = p.read_text().strip()
    parsed = json.loads(line)
    re_dumped = json.dumps(parsed, sort_keys=True)
    assert line == re_dumped


# ---- dedupe_by_design_hash ----------------------------------------------


def test_dedupe_keeps_most_recent_per_hash() -> None:
    """Highest timestamp_iso wins."""
    h = "a" * 24
    rows = [
        {"design_hash": h, "timestamp_iso": "2025-01-01T00:00:00", "wall_time_s": 1.0},
        {"design_hash": h, "timestamp_iso": "2025-06-01T00:00:00", "wall_time_s": 2.0},
        {"design_hash": h, "timestamp_iso": "2025-03-01T00:00:00", "wall_time_s": 3.0},
    ]
    out = dedupe_by_design_hash(rows)
    assert len(out) == 1
    assert out[0]["timestamp_iso"] == "2025-06-01T00:00:00"


def test_dedupe_preserves_distinct_hashes() -> None:
    rows = [
        {"design_hash": "a" * 24, "timestamp_iso": "2025-01-01T00:00:00"},
        {"design_hash": "b" * 24, "timestamp_iso": "2025-01-01T00:00:00"},
    ]
    out = dedupe_by_design_hash(rows)
    assert {r["design_hash"] for r in out} == {"a" * 24, "b" * 24}


def test_dedupe_skips_rows_without_design_hash() -> None:
    rows = [
        {"design_hash": "a" * 24, "timestamp_iso": "2025-01-01"},
        {"timestamp_iso": "2025-01-01"},  # no design_hash
    ]
    out = dedupe_by_design_hash(rows)
    assert len(out) == 1


def test_dedupe_empty_input() -> None:
    assert dedupe_by_design_hash([]) == []


# ---- module-level constants -----------------------------------------------


def test_schema_version_is_2() -> None:
    """v2 includes composite-key fields per the H16 Round-9 lock."""
    assert SCHEMA_VERSION == 2


def test_default_hash_precision_is_6() -> None:
    assert DEFAULT_HASH_PRECISION == 6


# --- Added by the kept-code work, 2026-12-19 (plan section 2.11). ---


def test_design_hash_is_blake2b_of_the_canonical_json() -> None:
    """The documented recipe, done with hashlib: floats rounded to 6 places (0.1 + 0.2 → 0.3), keys
    sorted, JSON text hashed with a 12-byte blake2b."""
    expected = hashlib.blake2b(b'{"a": 0.3, "b": [1, 2.5]}', digest_size=12).hexdigest()
    assert design_hash({"b": [1, 2.5], "a": 0.1 + 0.2}) == expected


# --- Added with the ledger fixes, 2026-12-19 (plan section 3.7; ADR-0013 decision 4). ---
# Every expected value below is worked by hand from the stated rule, not read from the code.


def test_design_hash_ignores_the_sign_of_zero() -> None:
    """−0.0 is 0.0, and −1e-9 rounds to zero at 6 places: one design, one identity (the
    docstring's promise that rounding removes double-precision noise)."""
    assert design_hash({"a": -0.0}) == design_hash({"a": 0.0}) == design_hash({"a": -1e-9})


def test_design_hash_of_zero_is_blake2b_of_plus_zero() -> None:
    """The canonical text of a zero, whatever its sign, is "0.0"; hashed here with hashlib."""
    expected = hashlib.blake2b(b'{"a": 0.0}', digest_size=12).hexdigest()
    assert design_hash({"a": -0.0}) == expected


def test_design_hash_of_other_values_is_unchanged_by_the_zero_fix() -> None:
    """The hand recipe of the canonical-JSON test above still holds with a zero beside the
    other values: only the zero's sign is dropped."""
    expected = hashlib.blake2b(b'{"a": 0.3, "b": [1, 2.5], "c": 0.0}', digest_size=12).hexdigest()
    assert design_hash({"b": [1, 2.5], "a": 0.1 + 0.2, "c": -0.0}) == expected


def test_design_hash_keeps_the_sign_of_a_negative_value_that_does_not_round_to_zero() -> None:
    """−0.000001 at 6 places is not zero; JSON writes it "-1e-06". Hashed here with hashlib."""
    expected = hashlib.blake2b(b'{"a": -1e-06, "b": [1, 2.5]}', digest_size=12).hexdigest()
    assert design_hash({"b": [1, 2.5], "a": -0.000001}) == expected


def _status_row(status: str, timestamp_iso: str) -> dict:
    return {"design_hash": "a" * 24, "status": status, "timestamp_iso": timestamp_iso}


def test_dedupe_keeps_the_good_row_when_a_later_one_failed() -> None:
    """ok at 10:00, failed at 12:00: the 10:00 result is the design's result."""
    rows = [
        _status_row("ok", "2026-01-01T10:00:00+00:00"),
        _status_row("failed", "2026-01-01T12:00:00+00:00"),
    ]
    assert dedupe_by_design_hash(rows) == [rows[0]]


@pytest.mark.parametrize("status", ["rejected_hard_constraint", "rejected_pre_cfd"])
def test_dedupe_keeps_the_good_row_when_a_later_one_was_rejected(status: str) -> None:
    rows = [
        _status_row("ok", "2026-01-01T10:00:00+00:00"),
        _status_row(status, "2026-01-01T12:00:00+00:00"),
    ]
    assert dedupe_by_design_hash(rows) == [rows[0]]


def test_dedupe_replaces_a_failed_row_with_a_later_good_one() -> None:
    """Failed first, succeeded on retry: the retry is the result."""
    rows = [
        _status_row("failed", "2026-01-01T10:00:00+00:00"),
        _status_row("ok", "2026-01-01T12:00:00+00:00"),
    ]
    assert dedupe_by_design_hash(rows) == [rows[1]]


def test_dedupe_among_good_rows_keeps_the_most_recent() -> None:
    rows = [
        _status_row("ok", "2026-01-01T12:00:00+00:00"),
        _status_row("retried", "2026-01-01T14:00:00+00:00"),
        _status_row("ok", "2026-01-01T10:00:00+00:00"),
    ]
    assert dedupe_by_design_hash(rows) == [rows[1]]


def test_dedupe_among_failed_rows_keeps_the_most_recent() -> None:
    rows = [
        _status_row("failed", "2026-01-01T12:00:00+00:00"),
        _status_row("failed", "2026-01-01T14:00:00+00:00"),
        _status_row("failed", "2026-01-01T10:00:00+00:00"),
    ]
    assert dedupe_by_design_hash(rows) == [rows[1]]


def test_dedupe_orders_by_instant_not_by_text() -> None:
    """12:00 at +02:00 is 10:00 UTC, an hour before 11:00 UTC, though its text sorts later."""
    rows = [
        _status_row("ok", "2026-01-01T11:00:00+00:00"),
        _status_row("ok", "2026-01-01T12:00:00+02:00"),
    ]
    assert dedupe_by_design_hash(rows) == [rows[0]]


def test_dedupe_reads_a_timestamp_without_an_offset_as_utc() -> None:
    """11:30 with no offset, read as UTC, is after 12:00 at +02:00 (10:00 UTC)."""
    rows = [
        _status_row("ok", "2026-01-01T11:30:00"),
        _status_row("ok", "2026-01-01T12:00:00+02:00"),
    ]
    assert dedupe_by_design_hash(rows) == [rows[0]]


def test_dedupe_puts_a_row_without_a_timestamp_first() -> None:
    rows = [
        _status_row("ok", "2026-01-01T10:00:00+00:00"),
        {"design_hash": "a" * 24, "status": "ok"},
    ]
    assert dedupe_by_design_hash(rows) == [rows[0]]


def test_dedupe_raises_on_a_timestamp_that_is_not_iso() -> None:
    with pytest.raises(ValueError):
        dedupe_by_design_hash([_status_row("ok", "yesterday at noon")])


def test_append_row_accepts_numpy_integers_and_floats(tmp_path: Path) -> None:
    """numpy numbers inside params and artifacts, nested too, read back as the Python numbers.
    0.25 and 1.5 are exact in single precision, so nothing is lost on the way."""
    p = tmp_path / "results.jsonl"
    row = _row(
        params={"n": np.int64(5), "t": np.float32(0.25), "nested": {"k": (np.int32(2), 1.5)}},
        artifacts={"count": np.int64(3)},
    )
    append_row(p, row)
    (loaded,) = read_rows(p)
    assert loaded["params"] == {"n": 5, "t": 0.25, "nested": {"k": [2, 1.5]}}
    assert loaded["artifacts"] == {"count": 3}


def test_read_rows_skips_a_cut_off_last_line(tmp_path: Path) -> None:
    """Two whole rows and the first half of a third, with no newline: an interrupted write."""
    p = tmp_path / "cut.jsonl"
    line = json.dumps(_row().to_dict(), sort_keys=True)
    p.write_text(f"{line}\n{line}\n{line[: len(line) // 2]}")
    assert read_rows(p) == [json.loads(line), json.loads(line)]


def test_read_rows_still_raises_on_a_complete_bad_line(tmp_path: Path) -> None:
    """A bad line that ends in a newline was written whole: it is damage, not an interruption."""
    p = tmp_path / "bad.jsonl"
    line = json.dumps(_row().to_dict(), sort_keys=True)
    p.write_text(f"{line}\n{line[: len(line) // 2]}\n{line}\n")
    with pytest.raises(ValueError, match=r"bad\.jsonl:2: malformed JSONL"):
        read_rows(p)


def test_read_rows_keeps_a_whole_last_line_that_lacks_its_newline(tmp_path: Path) -> None:
    p = tmp_path / "no_newline.jsonl"
    line = json.dumps(_row().to_dict(), sort_keys=True)
    p.write_text(f"{line}\n{line}")
    assert len(read_rows(p)) == 2


def _version_file(tmp_path: Path, second_line_version) -> Path:
    """A current-version row, then a row whose schema_version is as given (None: no such key)."""
    good = _row().to_dict()
    other = dict(good)
    if second_line_version is None:
        del other["schema_version"]
    else:
        other["schema_version"] = second_line_version
    p = tmp_path / "versions.jsonl"
    p.write_text(json.dumps(good) + "\n" + json.dumps(other) + "\n")
    return p


def test_read_rows_rejects_another_schema_version(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match=r"versions\.jsonl:2: schema_version is 99"):
        read_rows(_version_file(tmp_path, 99))


def test_read_rows_rejects_a_missing_version(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match=r"versions\.jsonl:2: schema_version is None"):
        read_rows(_version_file(tmp_path, None))


def test_read_rows_can_skip_the_check(tmp_path: Path) -> None:
    rows = read_rows(_version_file(tmp_path, 99), expected_schema_version=None)
    assert [r["schema_version"] for r in rows] == [SCHEMA_VERSION, 99]


def test_read_rows_accepts_the_version_it_is_asked_for(tmp_path: Path) -> None:
    p = tmp_path / "old.jsonl"
    p.write_text('{"schema_version": 1, "design_hash": "x"}\n')
    assert read_rows(p, expected_schema_version=1) == [{"schema_version": 1, "design_hash": "x"}]


def test_row_rejects_a_schema_version_other_than_the_current() -> None:
    with pytest.raises(ValueError, match="schema_version"):
        _row(schema_version=SCHEMA_VERSION + 5).to_dict()


def _append_fifty_rows(path: str, writer: int) -> None:
    for i in range(50):
        append_row(path, _row(design_hash=f"{writer:02d}{i:022d}"))


def test_six_processes_appending_lose_no_row(tmp_path: Path) -> None:
    """6 writers × 50 rows into one file: 300 whole rows, each of the 300 identities once."""
    p = tmp_path / "shared.jsonl"
    ctx = multiprocessing.get_context("spawn")
    writers = [ctx.Process(target=_append_fifty_rows, args=(str(p), w)) for w in range(6)]
    for w in writers:
        w.start()
    for w in writers:
        w.join()
    expected = sorted(f"{w:02d}{i:022d}" for w in range(6) for i in range(50))
    assert sorted(r["design_hash"] for r in read_rows(p)) == expected
