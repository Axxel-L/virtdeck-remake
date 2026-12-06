import importlib.util
from pathlib import Path


def _load_check_release():
    path = Path(__file__).resolve().parents[1] / "scripts" / "check_release.py"
    spec = importlib.util.spec_from_file_location("check_release", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_normalize_release_version_spellings():
    release = _load_check_release()
    assert release.normalize_version("v0.1.0-dev") == "0.1.0.dev0"
    assert release.normalize_version("0.1.0.dev0") == "0.1.0.dev0"
    assert release.normalize_version("v1.2.3") == "1.2.3"
