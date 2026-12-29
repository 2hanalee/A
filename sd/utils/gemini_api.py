"""Gemini API 로 세특 탐구 주제를 추천받는다."""

import json
import logging

import streamlit as st

from utils import sample

MODEL = "gemini-3.5-flash-lite"

log = logging.getLogger(__name__)

PROMPT = """
당신은 대한민국 고등학교 교사이자 세특 탐구 주제 추천 전문가입니다.

학생의 정보를 바탕으로 교과 세특에 활용할 수 있는
탐구 주제 3개를 추천해주세요.

[학생 정보]
- 학년: {grade}
- 희망 진로: {career}
- 관심 분야: {interest}
- 탐구 유형: {topic_type}

[작성 조건]
- 학생의 학년 수준에 적절해야 합니다.
- 희망 진로와 관심 분야를 자연스럽게 반영해주세요.
- 단순한 정보 조사보다는 분석, 비교, 실험, 탐구 등이 가능해야 합니다.
- 교과 지식을 심화하거나 다른 분야와 융합할 수 있어야 합니다.
- 서로 차별화되는 3개의 주제를 제안해주세요.

[출력 형식]
반드시 아래 JSON 형식으로만 답변해주세요. topics 에는 3개를 넣어주세요.
JSON 이외의 설명이나 Markdown은 출력하지 마세요.

{{"topics": [{{"title": "탐구 주제명", "direction": "탐구 방향", "extension": "심화 탐구 아이디어"}}]}}
"""


class TopicError(RuntimeError):
    """추천을 받지 못함."""


def generate_topics(grade: str, career: str, interest: str, topic_type: str) -> list[dict]:
    """[{"title", "direction", "extension"}, ...] 를 반환하고, 실패하면 TopicError."""
    if sample.is_on("GEMINI_API_KEY"):
        return sample.generate_topics(career, interest)

    # 불러오는 데 오래 걸리므로 실제로 추천을 받을 때만 가져온다.
    import google.generativeai as genai

    prompt = PROMPT.format(
        grade=grade, career=career or "미정", interest=interest, topic_type=topic_type
    )
    try:
        genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
        response = genai.GenerativeModel(MODEL).generate_content(
            prompt, generation_config={"response_mime_type": "application/json"}
        )
        return [
            {key: str(topic[key]) for key in ("title", "direction", "extension")}
            for topic in json.loads(response.text)["topics"]
        ]
    except Exception as exc:  # 외부 SDK 의 예외 종류가 다양해 경계에서 한 번에 처리
        log.warning("세특 추천 실패: %s", type(exc).__name__)
        raise TopicError from None
