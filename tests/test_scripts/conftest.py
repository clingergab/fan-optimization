"""Shared fixtures for the scripts/ tests. Empty at present.

`scripts/` is not a Python package. The pytest setting `pythonpath = ["scripts"]`
in `pyproject.toml` puts it on `sys.path`, so tests can `import make_print_plate`
directly and call `main(...)` with a fake argv.
"""

from __future__ import annotations
