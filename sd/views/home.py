import streamlit as st

from utils.common_ui import PAGES

st.title("어떤 일을 하고 싶나요?")
st.write("직업을 찾아보면 관련 학과, 대학별 전형, 세특 주제까지 이어서 볼 수 있어요.")

with st.form("home_search", border=False):
    kind = st.segmented_control(
        "무엇을 찾을까요?", ["직업", "학과"], default="직업", required=True
    )
    keyword = st.text_input("검색어", placeholder="예: 개발자, 간호, 컴퓨터")
    if st.form_submit_button("검색", type="primary", icon=":material/search:"):
        if keyword.strip():
            st.switch_page(PAGES["explore"], query_params={"type": kind, "q": keyword.strip()})
        st.error("검색어를 입력해 주세요.")

with st.container(horizontal=True, gap="small"):
    for example in ["개발자", "간호사", "디자이너", "교사"]:
        st.page_link(
            PAGES["explore"], label=example, icon=":material/search:", query_params={"type": "직업", "q": example}
        )

st.header("이미 정한 게 있다면")
for key, title, text in [
    ("compare", "가고 싶은 대학이 있어요", "대학 5곳까지 반영 비율과 수능최저를 나란히 비교해요."),
    ("topics", "세특 주제가 필요해요", "학년과 관심 분야를 알려주면 탐구 주제 3개를 추천해요."),
]:
    with st.container(border=True):
        st.subheader(title, anchor=False)
        st.write(text)
        st.page_link(PAGES[key], icon=":material/arrow_forward:")
