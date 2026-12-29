"""키가 없을 때의 예시 모드."""

import streamlit as st

import pytest

from test_pages import open_page, text
from utils import career_api, sample
from utils.admission_data import load_admission_data, match_universities


@pytest.fixture(autouse=True)
def no_keys(monkeypatch):
    monkeypatch.setattr(st, "secrets", {})


def test_every_link_in_sample_resolves():
    jobs = {j["name"] for j in sample.DATA["jobs"]}
    majors = {m["name"] for m in sample.DATA["majors"]}
    known = load_admission_data()["대학명"].unique().tolist()
    assert all(set(j["majors"]) <= majors for j in sample.DATA["jobs"])
    for major in sample.DATA["majors"]:
        assert set(major["jobs"]) <= jobs
        schools = career_api.get_major_detail(major["id"])["universities"]
        assert match_universities(schools, known) == major["universities"]


@pytest.mark.parametrize("word", ["개발자", "간호사", "디자이너", "교사"])
def test_home_examples_have_results(word):
    assert career_api.search_job(word)


def test_pages_work_without_keys():
    assert "예시 모드" in text(open_page("explore", type="직업", q="개발자"))
    assert "컴퓨터공학과" in text(open_page("explore", type="학과", name="컴퓨터공학과"))
    app = open_page("topics", career="간호사")
    app.button_group[0].set_value("2학년")
    app.text_input[0].set_value("생명과학")
    app.button[0].click().run()
    assert not app.exception and len(app.subheader) == 3
    assert "생명과학" in app.subheader[0].value


def test_key_turns_sample_off(monkeypatch):
    monkeypatch.setattr(st, "secrets", {"CAREERNET_API_KEY": "SECRETKEY"})
    assert not sample.is_on("CAREERNET_API_KEY") and sample.is_on("GEMINI_API_KEY")
