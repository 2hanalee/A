"""커리어넷 오픈API 연동.

- 직업백과: /cnet/front/openapi/jobs.json, job.json (JSON)
- 학과정보: /cnet/openapi/getOpenApi (XML)

실패하면 항상 CareerApiError 를 던진다. 결과가 없는 것(빈 목록)과 구분하기 위해서다.
"""

import html
import logging
import re
import xml.etree.ElementTree as ET

import requests
import streamlit as st

from utils import sample

JOB_LIST_URL = "https://www.career.go.kr/cnet/front/openapi/jobs.json"
JOB_DETAIL_URL = "https://www.career.go.kr/cnet/front/openapi/job.json"
MAJOR_URL = "https://www.career.go.kr/cnet/openapi/getOpenApi"
CACHE_TTL = 60 * 60 * 24

log = logging.getLogger(__name__)


class CareerApiError(RuntimeError):
    """커리어넷에서 정상 응답을 받지 못함."""


def _get(url: str, params: dict):
    try:
        params = {"apiKey": st.secrets["CAREERNET_API_KEY"], **params}
        res = requests.get(url, params=params, timeout=5)
        res.raise_for_status()
        return res
    except (requests.RequestException, KeyError, FileNotFoundError) as exc:
        # 예외 메시지에는 키가 든 주소가 있을 수 있어 종류만 남긴다.
        log.warning("커리어넷 요청 실패: %s", type(exc).__name__)
        raise CareerApiError from None


def _get_json(url: str, params: dict) -> dict:
    try:
        return _get(url, params).json()
    except ValueError:
        raise CareerApiError from None


def _get_xml(params: dict) -> ET.Element:
    res = _get(MAJOR_URL, {"svcType": "api", "contentType": "xml", "gubun": "univ_list", **params})
    try:
        root = ET.fromstring(res.content)
    except ET.ParseError:
        raise CareerApiError from None
    if root.tag != "dataSearch":  # 인증 실패 등은 <result> 로 온다
        log.warning("커리어넷 오류 응답: <%s>", root.tag)
        raise CareerApiError
    return root


def clean(text) -> str:
    """HTML 태그와 엔티티를 제거한다."""
    return html.unescape(re.sub(r"<[^>]*>", "", str(text or ""))).strip()


def format_wage(value) -> str:
    """'5800' -> '5,800만원'. 숫자가 아니면 받은 그대로 보여준다."""
    text = clean(value)
    if not text:
        return "정보 없음"
    number = text.replace(",", "")
    return f"{int(number):,}만원" if number.isdigit() else text


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def search_job(keyword: str) -> list[dict]:
    if sample.is_on("CAREERNET_API_KEY"):
        return sample.search_job(keyword)
    return _get_json(JOB_LIST_URL, {"searchJobNm": keyword}).get("jobs") or []


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def get_job_detail(job_cd: str) -> dict:
    if sample.is_on("CAREERNET_API_KEY"):
        return sample.get_job_detail(job_cd)
    return _get_json(JOB_DETAIL_URL, {"seq": job_cd})


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def search_major(keyword: str) -> list[dict]:
    if sample.is_on("CAREERNET_API_KEY"):
        return sample.search_major(keyword)
    root = _get_xml({"svcCode": "MAJOR", "searchTitle": keyword})
    fields = ("majorSeq", "lClass", "mClass", "facilName")
    return [{f: clean(c.findtext(f)) for f in fields} for c in root.findall("content")]


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def get_major_detail(major_seq: str) -> dict:
    if sample.is_on("CAREERNET_API_KEY"):
        return sample.get_major_detail(major_seq)
    content = _get_xml({"svcCode": "MAJOR_VIEW", "majorSeq": major_seq}).find("content")
    if content is None:
        return {}
    fields = ("major", "summary", "employment", "salary", "job")
    detail = {f: clean(content.findtext(f)) for f in fields}
    detail["universities"] = [
        {f: clean(u.findtext(f)) for f in ("area", "schoolName", "campus_nm")}
        for u in content.findall("university/content")
    ]
    return detail
