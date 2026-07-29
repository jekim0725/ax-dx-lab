"""Streamlit Community Cloud용 프로젝트 루트 진입점."""

from __future__ import annotations

import sys
from pathlib import Path


SOURCE_ROOT = Path(__file__).resolve().parent / "src"
if str(SOURCE_ROOT) not in sys.path:
    sys.path.insert(0, str(SOURCE_ROOT))

from dart_kam.app import main  # noqa: E402


main()
