"""전 화면 공통 요소: 페이지 목록, 스타일, 푸터."""

import streamlit as st

# 메뉴 이름과 주소는 여기서만 정한다. 홈 카드와 화면 간 링크도 이 값을 쓴다.
PAGES = {
    "home": st.Page("views/home.py", title="홈", icon=":material/home:", default=True),
    "explore": st.Page(
        "views/explore.py", title="직업·학과", icon=":material/search:", url_path="explore"
    ),
    "compare": st.Page(
        "views/compare.py", title="대입 비교", icon=":material/balance:", url_path="compare"
    ),
    "topics": st.Page(
        "views/topics.py", title="세특 주제", icon=":material/edit_note:", url_path="topics"
    ),
}

# 막대 색. 흰 글자를 얹으므로 모두 흰색 대비 4.5:1 이상을 유지할 것.
WEIGHT_COLORS = {
    "교과": "#1f55c4",
    "서류": "#0b7a5c",
    "면접": "#b4480f",
    "논술": "#7a3fb0",
    "수능": "#b3264a",
    "기타": "#56657a",
}

_CSS = """
<style>
/* 상단 메뉴: 휴대폰에서도 네 항목이 한 줄에 모두 보여야 한다. */
[data-testid="stMainBlockContainer"] { padding-top: 1.25rem; }
[data-testid="stHeader"] { background: transparent; pointer-events: none; }
[data-testid="stHeader"] * { pointer-events: auto; }
.st-key-nav { border-bottom: 1px solid #c9d3e0; padding-bottom: .5rem; }
.st-key-nav a { background: transparent; }
.st-key-nav-current a { background: #dfe8f7; }
.st-key-nav-current p { font-weight: 700; }
@media (max-width: 480px) {
  .st-key-nav { justify-content: space-between; gap: 0 !important; flex-wrap: nowrap; }
  .st-key-nav a > span:has([data-testid="stIconMaterial"]) { display: none; }
}
/* 본문 링크: 누를 수 있다는 게 보이고 손가락으로 누르기 충분한 크기. */
[data-testid="stPageLink-NavLink"] { min-height: 2.5rem; padding: 0 .75rem; border-radius: 6px;
  background: #eff3f8; }
[data-testid="stPageLink-NavLink"]:hover { background: #dfe8f7; }
h1, h2, h3, p, li { word-break: keep-all !important; overflow-wrap: break-word; }
/* 고른 대학이 있을 때 입력칸이 9px까지 줄어 손가락으로 누르기 어려워진다. */
[data-testid="stMultiSelect"] input { min-width: 1.5rem; }
.track { border-top: 1px solid #c9d3e0; padding: 1rem 0 1.1rem; }
.track-head { display: flex; flex-wrap: wrap; gap: .25rem .6rem; align-items: baseline; }
.track-univ { font-weight: 700; font-size: 1.0625rem; }
.track-min { margin-left: auto; font-size: .875rem; font-weight: 600; padding: .1rem .5rem;
  border-radius: 4px; border: 1px solid #15233b; }
.track-min.yes { background: #15233b; color: #fff; }
.bar { display: flex; gap: 2px; height: 2rem; margin: .6rem 0 .55rem; }
.seg { display: flex; align-items: center; justify-content: center; min-width: 0;
  color: #fff; font-size: .875rem; font-weight: 600; white-space: nowrap; overflow: hidden; }
.seg:first-child { border-radius: 4px 0 0 4px; }
.seg:last-child { border-radius: 0 4px 4px 0; }
.seg:only-child { border-radius: 4px; }
.track-steps { margin: 0 !important; padding: 0 !important; list-style: none; font-size: .9375rem; color: #44536a; }
.track-steps b { color: #15233b; font-weight: 600; margin-right: .35rem; }
.track-note { margin: .35rem 0 0; font-size: .875rem; font-weight: 600; }
.track-steps li { margin: 0 !important; padding: 0 !important; }
.legend { display: flex; flex-wrap: wrap; gap: .25rem 1rem; font-size: .875rem; }
.legend i { display: inline-block; width: .75rem; height: .75rem; border-radius: 2px;
  margin-right: .35rem; vertical-align: -1px; }
</style>
"""


def inject_css():
    st.html(_CSS)


def render_nav(current):
    with st.container(horizontal=True, gap="small", key="nav"):
        for page in PAGES.values():
            if page == current:
                with st.container(key="nav-current", width="content"):
                    st.page_link(page)
            else:
                st.page_link(page)


def render_footer():
    st.divider()
    st.markdown(
        "직업·학과 자료: [커리어넷](https://www.career.go.kr) · "
        "대입 자료: [대학알리미](https://www.academyinfo.go.kr)  \n"
        "원서를 쓰기 전에는 꼭 각 대학의 모집요강을 확인하세요."
    )
