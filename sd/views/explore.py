"""직업·학과 검색과 상세.

화면 상태는 전부 주소에 둔다. 새로고침, 뒤로 가기, 링크 공유가 그대로 동작한다.
  ?type=직업&q=개발자        검색 결과
  ?type=학과&id=12          상세
  ?type=학과&name=수학과     이름이 정확히 맞으면 상세, 아니면 검색 결과
"""

import streamlit as st

from utils import career_api as api
from utils import sample
from utils.admission_data import load_admission_data, match_universities
from utils.common_ui import PAGES

params = st.query_params
kind = "학과" if params.get("type") == "학과" else "직업"
other = "직업" if kind == "학과" else "학과"
keyword = params.get("q", "")
item_id = params.get("id")


def link(label, icon=None, **query):
    """이 화면 안에서 이동하는 링크."""
    st.page_link(PAGES["explore"], label=label, icon=icon, query_params=query)


def find_by_name(name: str) -> str | None:
    """이름이 정확히 일치하는 직업·학과의 id."""
    if kind == "직업":
        return next(
            (str(j["job_cd"]) for j in api.search_job(name) if j.get("job_nm") == name), None
        )
    for major in api.search_major(name):
        names = [n.strip() for n in major["facilName"].split(",")]
        if name in [major["mClass"], *names]:
            return major["majorSeq"]
    return None


def related(title: str, names: list[str]):
    st.header(title)
    if not names:
        st.write("등록된 정보가 없어요.")
        return
    with st.container(horizontal=True, gap="small"):
        for name in names:
            link(name, type=other, name=name)


def next_steps(career: str, universities: list[str] = ()):
    st.header("이어서 해보기")
    if universities:
        st.page_link(
            PAGES["compare"],
            label=f"개설 대학 {len(universities)}곳의 전형 비교하기",
            icon=":material/balance:",
            query_params={"univ": universities},
        )
        st.write(
            f"{', '.join(universities)} — 대학 전체 전형이에요. "
            "이 학과를 모집하는지는 모집요강에서 확인하세요."
        )
    st.page_link(
        PAGES["topics"],
        label=f"‘{career}’ 진로로 세특 주제 추천받기",
        icon=":material/edit_note:",
        query_params={"career": career},
    )


def show_job(job_id: str):
    detail = api.get_job_detail(job_id)
    base = detail.get("baseInfo") or {}
    if not base:
        st.title("직업 정보를 찾을 수 없어요")
        return
    name = base.get("job_nm", "")
    st.title(name)
    if base.get("aptit_name"):
        st.write(base["aptit_name"])
    if base.get("wage"):
        st.metric("평균 연봉", api.format_wage(base["wage"]))
    st.header("하는 일")
    st.markdown("\n".join(f"- {api.clean(w.get('work'))}" for w in detail.get("workList") or [])
                or "등록된 정보가 없어요.")
    st.header("앞으로의 전망")
    for item in detail.get("forecastList") or [{"forecast": "등록된 정보가 없어요."}]:
        st.write(api.clean(item.get("forecast")))
    related("관련 학과", [d["depart_name"] for d in detail.get("departList") or []
                      if d.get("depart_name")])
    next_steps(name)


def show_major(major_id: str):
    major = api.get_major_detail(major_id)
    if not major:
        st.title("학과 정보를 찾을 수 없어요")
        return
    st.title(major["major"])
    left, right = st.columns(2)
    if major["employment"]:
        left.metric("취업률", major["employment"])
    if major["salary"]:
        right.metric("첫 직장 월평균 임금", api.format_wage(major["salary"]))
    st.header("배우는 내용")
    st.write(major["summary"] or "등록된 정보가 없어요.")
    related("관련 직업", [j.strip() for j in major["job"].split(",") if j.strip()])

    schools = major["universities"]
    st.header("개설 대학")
    if schools:
        by_area = {}
        for school in schools:
            by_area.setdefault(school["area"] or "기타 지역", set()).add(school["schoolName"])
        with st.expander(f"{len({s['schoolName'] for s in schools})}곳 보기"):
            for area, names in sorted(by_area.items()):
                st.markdown(f"**{area}**  \n{', '.join(sorted(names))}")
    else:
        st.write("등록된 정보가 없어요.")
    known = load_admission_data()["대학명"].unique().tolist()
    next_steps(major["major"], match_universities(schools, known)[:5])


def show_search():
    st.title("직업·학과 찾기")
    with st.form("search", border=False):
        # 직업/학과를 바꾸거나 다른 링크로 들어오면 주소의 값으로 다시 채운다.
        new_kind = st.segmented_control(
            "무엇을 찾을까요?", ["직업", "학과"], default=kind, required=True, key=f"kind_{kind}"
        )
        new_keyword = st.text_input(
            "검색어", value=keyword, placeholder="예: 개발자, 간호, 컴퓨터", key=f"q_{keyword}"
        )
        if st.form_submit_button("검색", type="primary", icon=":material/search:"):
            if new_keyword.strip():
                st.switch_page(
                    PAGES["explore"], query_params={"type": new_kind, "q": new_keyword.strip()}
                )
            st.error("검색어를 입력해 주세요.")
    if not keyword:
        return

    with st.spinner("찾고 있어요"):
        results = api.search_job(keyword) if kind == "직업" else api.search_major(keyword)
    if not results:
        st.header(f"‘{keyword}’에 맞는 {kind}이 없어요" if kind == "직업"
                  else f"‘{keyword}’에 맞는 학과가 없어요")
        st.write("‘컴퓨터공학과’ 대신 ‘컴퓨터’처럼 짧은 단어로 찾아보세요.")
        link(f"{other}에서 ‘{keyword}’ 찾기", icon=":material/search:", type=other, q=keyword)
        return

    st.header(f"‘{keyword}’ {kind} {len(results)}개")
    for item in results:
        with st.container(border=True):
            if kind == "직업":
                link(f"**{item.get('job_nm', '')}**", type=kind, id=str(item["job_cd"]), q=keyword)
                st.write(f"{item.get('top_nm') or '분류 없음'} · 평균 연봉 "
                         f"{api.format_wage(item.get('wage'))}")
            else:
                link(f"**{item['mClass']}**", type=kind, id=item["majorSeq"], q=keyword)
                st.write(" · ".join(filter(None, [item["lClass"], item["facilName"]])))


sample.notice("CAREERNET_API_KEY", "직업·학과 8개씩만 들어 있는 예시 자료예요. 연봉, 취업률, 전망은 없어요.")

try:
    name = params.get("name")
    if name and not item_id:
        item_id = find_by_name(name)
        keyword = keyword or name
    if item_id:
        link(f"‘{keyword}’ 검색 결과" if keyword else "검색으로", icon=":material/arrow_back:",
             type=kind, **({"q": keyword} if keyword else {}))
        with st.spinner("불러오고 있어요"):
            show_job(item_id) if kind == "직업" else show_major(item_id)
    else:
        show_search()
except api.CareerApiError:
    st.error("커리어넷에서 정보를 받지 못했어요. 잠시 뒤 다시 시도해 주세요.",
             icon=":material/cloud_off:")
    if st.button("다시 시도", icon=":material/refresh:"):
        st.rerun()
