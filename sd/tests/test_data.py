"""전형 자료가 자기 원문(전형방법)과 맞는지, 가공 함수가 맞는지 확인한다."""

import re

import pytest

from utils.admission_data import (
    WEIGHTS, describe_other, load_admission_data, match_universities, split_steps,
)


def test_weights_total_100():
    data = load_admission_data()
    assert ((data[WEIGHTS].sum(axis=1) - 100).abs() < 0.01).all()


@pytest.mark.parametrize("weight, pattern", [
    ("교과", r"학생부\(교과\) ([\d.]+)%"), ("서류", r"서류 ([\d.]+)%"), ("면접", r"면접 ([\d.]+)%"),
])
def test_weights_match_source_text(weight, pattern):
    for row in load_admission_data().to_dict("records"):
        found = re.search(pattern, row["전형방법"].split(" / ")[-1])
        if found:
            assert float(found[1]) == row[weight], (row["대학명"], row["전형명"])


def test_category_and_minimum_are_known():
    data = load_admission_data()
    assert set(data["전형구분"]) == {"교과", "종합"}
    assert set(data["수능최저"]) == {"있음", "없음"}
    # 학생부(교과)로 뽑는 전형이 종합으로 분류되면 안 된다.
    assert not data[data["전형구분"] == "종합"]["전형방법"].str.contains(r"학생부\(교과\)").any()


def test_split_steps():
    assert split_steps("서류 100%") == [("일괄 선발", "서류 100%")]
    assert split_steps("서류 100%(4배수) / 2단계 1단계 50% + 면접 50%") == [
        ("1단계", "서류 100%(4배수)"), ("2단계", "1단계 성적 50% + 면접 50%")]
    assert split_steps("1단계 학생부(교과) 100%(5배수) / 2단계 학생부(교과) 50% + 면접 50%")[0] == (
        "1단계", "학생부(교과) 100%(5배수)")
    for method in load_admission_data()["전형방법"]:
        assert "성적 성적" not in str(split_steps(method))


def test_describe_other():
    assert describe_other("학생부(교과) 90% + 5%(출결) + 5%(봉사)", 10) == "출결·봉사"
    assert describe_other("학생부(교과) 70%(교과+출결+봉사) + 30%(교과종합평가)", 30) == "교과종합평가"
    assert describe_other("교과정량평가 70% + 교과정성평가 30%", 30) == "기타"


def test_match_universities_does_not_guess_campus():
    schools = [{"schoolName": n, "area": a} for n, a in [
        ("가천대학교", "경기도"), ("고려대학교", "세종특별자치시"), ("없는대학교", "서울특별시")]]
    known = ["가천대", "고려대", "고려대(세종)"]
    assert match_universities(schools, known) == ["가천대"]
    schools.append({"schoolName": "고려대학교", "area": "서울특별시"})
    assert match_universities(schools, known) == ["가천대", "고려대"]
