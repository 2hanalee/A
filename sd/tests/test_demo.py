import runpy
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1] / "demo"


def test_demo_is_up_to_date():
    """자료를 고치고 demo/build.py 를 다시 돌리지 않으면 실패한다."""
    build = runpy.run_path(str(DEMO / "build.py"))["build"]
    assert (DEMO / "index.html").read_text(encoding="utf-8") == build()
