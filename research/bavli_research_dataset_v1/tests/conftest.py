import os
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
RELEASE = Path(os.environ.get("BAVLI_RELEASE", "F:/Talmud_Workspace/releases/bavli_research_dataset_v1"))


@pytest.fixture(scope="session")
def db():
    p = RELEASE / "bavli_v1.sqlite"
    if not p.exists():
        pytest.skip("no built release; set BAVLI_RELEASE")
    c = sqlite3.connect(f"file:{p.as_posix()}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    yield c
    c.close()
