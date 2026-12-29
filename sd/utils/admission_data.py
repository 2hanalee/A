"""대입 전형 데이터(data/admission_2028.csv) 로딩과 가공."""

import re
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "admission_2028.csv"
WEIGHTS = ["교과", "서류", "면접", "논술", "수능", "기타"]

# 막대 색. 흰 글자를 얹으므로 모두 흰색 대비 4.5:1 이상을 유지할 것.
WEIGHT_COLORS = {
    "교과": "#1f55c4",
    "서류": "#0b7a5c",
    "면접": "#b4480f",
    "논술": "#7a3fb0",
    "수능": "#b3264a",
    "기타": "#56657a",
}


@st.cache_data(show_spinner=False)
def load_admission_data() -> pd.DataFrame:
    frame = pd.read_csv(DATA_PATH, encoding="utf-8-sig").rename(
        columns={
            **{f"{w}반영률(%)": w for w in WEIGHTS},
            "수능최저여부": "수능최저",
            "전형방법_원문": "전형방법",
        }
    )
    frame["비고"] = frame["비고"].fillna("")
    frame["수능최저"] = frame["수능최저"].map({"적용": "있음", "미적용": "없음"})
    return frame


def split_steps(method: str) -> list[tuple[str, str]]:
    """'서류 100% / 2단계 1단계 70% + 면접 30%' 를 단계별 (이름, 내용)으로 나눈다."""
    parts = method.split(" / ")
    if len(parts) == 1:
        return [("일괄 선발", method)]
    steps = []
    for number, part in enumerate(parts, start=1):
        body = re.sub(r"^\d단계\s+", "", part)
        steps.append((f"{number}단계", re.sub(r"^1단계 (?!성적)", "1단계 성적 ", body)))
    return steps


def describe_other(method: str, total: float) -> str:
    """'기타' 비율의 실제 내용. 예: '... + 10%(출결)' -> '출결'. 확실하지 않으면 '기타'."""
    last_step = method.split(" / ")[-1]
    found = re.findall(r"(?:^|\+ )(\d+(?:\.\d+)?)%\(([^)]+)\)", last_step)
    if found and sum(float(n) for n, _ in found) == total:
        return "·".join(label for _, label in found)
    return "기타"


def match_universities(schools: list[dict], known: list[str]) -> list[str]:
    """커리어넷 대학명('가천대학교')을 전형 자료의 대학명('가천대')과 맞춘다.

    캠퍼스가 나뉜 대학은 서울 소재일 때만 본교로 연결하고, 나머지는 잘못 짝짓지 않도록 뺀다.
    """
    split_campus = {name.split("(")[0] for name in known if "(" in name}
    matched = []
    for school in schools:
        name = re.sub(r"대학교$", "대", school["schoolName"])
        if name in split_campus and not school["area"].startswith("서울"):
            continue
        if name in known and name not in matched:
            matched.append(name)
    return matched
