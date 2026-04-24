from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]

@pytest.fixture(scope="session")
def plugin_root() -> Path:
    return REPO_ROOT

@pytest.fixture
def tmp_okb(tmp_path: Path) -> Path:
    """Blank flat-file OKB root for per-test isolation."""
    okb = tmp_path / "okb"
    okb.mkdir()
    return okb
