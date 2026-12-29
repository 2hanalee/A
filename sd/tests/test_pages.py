"""각 화면의 주요 흐름과 실패 상태. 외부 API 는 전부 가짜 응답으로 바꾼다."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from utils import career_api, gemini_api

HOME = str(Path(__file__).resolve().parents[1] / "Home.py")
TOPIC = {"title": "주제", "direction": "방향", "extension": "심화"}


def open_page(page=None, **query):
    app = AppTest.from_file(HOME, default_timeout=20)
    for key, value in query.items():
        app.query_params[key] = value
    if page:
        app.switch_page(f"views/{page}.py")
    app.run()
    assert not app.exception
    return app


def text(app):
    return " ".join(str(e.value) for kind in (app.title, app.header, app.markdown, app.error, app.info)
                    for e in kind)


def fail(*args, **kwargs):
    raise career_api.CareerApiError


def test_home_opens():
    assert "어떤 일을" in text(open_page())


def test_home_requires_keyword():
    app = open_page()
    app.button[0].click().run()
    assert "검색어를 입력해 주세요." in text(app)


def test_compare_starts_empty_then_shows_tracks():
    app = open_page("compare")
    assert "대학을 고르면" in text(app)
    app.multiselect[0].set_value(["홍익대", "가천대"]).run()
    assert not app.exception
    shown = app.dataframe[0].value
    assert list(dict.fromkeys(shown["대학명"])) == ["홍익대", "가천대"]


def test_explore_no_result(monkeypatch):
    monkeypatch.setattr(career_api, "search_job", lambda keyword: [])
    assert "맞는 직업이 없어요" in text(open_page("explore", type="직업", q="zzz"))


@pytest.mark.parametrize("query", [{"q": "개발자"}, {"id": "1"}, {"name": "개발자"}])
def test_explore_api_failure(monkeypatch, query):
    for name in ("search_job", "get_job_detail"):
        monkeypatch.setattr(career_api, name, fail)
    assert "정보를 받지 못했어요" in text(open_page("explore", type="직업", **query))


def test_explore_detail_with_missing_fields(monkeypatch):
    monkeypatch.setattr(career_api, "get_job_detail", lambda i: {"baseInfo": {"job_nm": "교사"}})
    app = open_page("explore", type="직업", id="1")
    assert "교사" in text(app) and "등록된 정보가 없어요." in text(app)


def test_topics_validation_and_result_survives_rerun(monkeypatch):
    monkeypatch.setattr(gemini_api, "generate_topics", lambda *a: [TOPIC] * 3)
    app = open_page("topics", career="간호사")
    assert app.text_input[1].value == "간호사"
    app.button[0].click().run()
    assert "학년과 관심 분야를 입력해 주세요." in text(app)
    app.button_group[0].set_value("1학년")
    app.text_input[0].set_value("생명과학")
    app.button[0].click().run()
    assert len(app.subheader) == 3
    app.run()
    assert len(app.subheader) == 3


def test_topics_failure_keeps_input(monkeypatch):
    def broken(*args):
        raise gemini_api.TopicError
    monkeypatch.setattr(gemini_api, "generate_topics", broken)
    app = open_page("topics")
    app.button_group[0].set_value("1학년")
    app.text_input[0].set_value("생명과학")
    app.button[0].click().run()
    assert "주제를 만들지 못했어요" in text(app)
    assert app.text_input[0].value == "생명과학"
