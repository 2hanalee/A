"""설치 없이 열 수 있는 체험판(demo/index.html)을 만든다.

앱과 같은 자료와 가공 함수를 쓰므로, 자료를 고친 뒤 다시 실행하면 된다:  python demo/build.py
"""

import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from utils.admission_data import (  # noqa: E402
    WEIGHT_COLORS, WEIGHTS, describe_other, load_admission_data, split_steps,
)
from utils.sample import DATA  # noqa: E402


def track(row) -> dict:
    return {
        "univ": row["대학명"], "type": row["전형구분"], "name": row["전형명"], "min": row["수능최저"],
        "steps": split_steps(row["전형방법"]), "note": row["비고"],
        "weights": [
            {"key": w, "value": float(f"{row[w]:g}") if row[w] % 1 else int(row[w]),
             "label": describe_other(row["전형방법"], row[w]) if w == "기타" else w}
            for w in WEIGHTS if row[w] > 0
        ],
    }


def font(name: str, weight: int) -> str:
    raw = (ROOT / "static" / f"Pretendard-{name}.subset.woff2").read_bytes()
    return (f"@font-face {{ font-family: Pretendard; font-weight: {weight}; font-display: swap; "
            f"src: url(data:font/woff2;base64,{base64.b64encode(raw).decode()}) format('woff2'); }}")


def build() -> str:
    data = {**DATA, "tracks": [track(r) for r in load_admission_data().to_dict("records")]}
    page = (ROOT / "demo" / "template.html").read_text(encoding="utf-8")
    for mark, value in {
        "/*DATA*/": json.dumps(data, ensure_ascii=False).replace("</", "<\\/"),
        "/*COLORS*/": json.dumps(WEIGHT_COLORS, ensure_ascii=False),
        "/*FONTS*/": font("Regular", 400) + "\n" + font("Bold", 700),
    }.items():
        page = page.replace(mark, value)
    return page


if __name__ == "__main__":
    (ROOT / "demo" / "index.html").write_text(build(), encoding="utf-8")
