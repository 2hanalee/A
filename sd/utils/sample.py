"""예시 모드. API 키가 없으면 data/sample.json 으로 화면을 보여준다.

키를 넣으면 저절로 꺼진다. 키가 있는데 요청이 실패한 경우에는 예시로 바꾸지 않고 오류를 보여준다.
"""

import json
from pathlib import Path

import streamlit as st

DATA = json.loads(
    (Path(__file__).resolve().parents[1] / "data" / "sample.json").read_text(encoding="utf-8")
)


def is_on(key: str) -> bool:
    try:
        return not st.secrets[key]
    except (KeyError, FileNotFoundError):
        return True


def notice(key: str, text: str):
    if is_on(key):
        st.info(f"**예시 모드** · {text}")


def _find(kind: str, keyword: str) -> list[dict]:
    word = keyword.replace(" ", "")
    return [
        item for item in DATA[kind]
        if any(word in text.replace(" ", "") for text in [item["name"], *item.get("tags", [])])
    ]


def search_job(keyword: str) -> list[dict]:
    return [{"job_cd": j["id"], "job_nm": j["name"], "top_nm": j["field"]}
            for j in _find("jobs", keyword)]


def get_job_detail(job_id: str) -> dict:
    job = next((j for j in DATA["jobs"] if j["id"] == job_id), None)
    if not job:
        return {}
    return {
        "baseInfo": {"job_nm": job["name"], "aptit_name": job["field"]},
        "workList": [{"work": text} for text in job["work"]],
        "departList": [{"depart_name": name} for name in job["majors"]],
    }


def search_major(keyword: str) -> list[dict]:
    return [{"majorSeq": m["id"], "lClass": m["field"], "mClass": m["name"], "facilName": ""}
            for m in _find("majors", keyword)]


def get_major_detail(major_id: str) -> dict:
    major = next((m for m in DATA["majors"] if m["id"] == major_id), None)
    if not major:
        return {}
    return {
        "major": major["name"], "summary": major["summary"], "employment": "", "salary": "",
        "job": ",".join(major["jobs"]),
        # 전형 자료의 대학명('고려대')을 커리어넷 형식('고려대학교')으로 바꿔 같은 경로를 태운다.
        "universities": [
            {"schoolName": f"{name}학교", "area": "서울" if name in ("고려대", "연세대", "한양대", "홍익대") else "예시"}
            for name in major["universities"]
        ],
    }


def generate_topics(career: str, interest: str) -> list[dict]:
    values = {"career": career or "희망 진로", "interest": interest}
    return [{key: text.format(**values) for key, text in topic.items()} for topic in DATA["topics"]]
