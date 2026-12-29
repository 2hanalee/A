"""세특 탐구 주제 추천. 결과는 세션에 두어 다른 버튼을 눌러도 사라지지 않는다."""

import streamlit as st

from utils import sample
from utils.gemini_api import TopicError, generate_topics

st.title("세특 주제 추천")
st.write("탐구 주제 3개와 진행 방향을 제안해요.")
sample.notice("GEMINI_API_KEY", "AI가 연결되지 않아 정해진 틀에 입력한 내용을 넣어 보여드려요.")

with st.form("topic_form"):
    grade = st.segmented_control("학년", ["1학년", "2학년", "3학년"])
    interest = st.text_input(
        "관심 분야나 교과 단원",
        placeholder="예: 확률과 통계 - 빅데이터 분석",
        help="과목과 단원을 함께 적으면 더 구체적인 주제가 나와요.",
    )
    career = st.text_input(
        "희망 진로 (선택)",
        value=st.query_params.get("career", ""),
        placeholder="예: 인공지능 엔지니어",
    )
    inquiry_type = st.selectbox(
        "탐구 방식 (선택)",
        ["상관없음", "심층 문헌 연구형", "데이터 분석 및 실험형", "사회적 이슈 융합형",
         "프로그램 구현 및 공학적 설계형"],
    )
    if not sample.is_on("GEMINI_API_KEY"):
        st.write("입력한 내용은 구글 AI로 전송돼요. 이름이나 학번은 적지 마세요.")
    submitted = st.form_submit_button("주제 추천받기", type="primary")

if submitted:
    missing = [label for label, value in [("학년", grade), ("관심 분야", interest.strip())] if not value]
    if missing:
        st.error(f"{'과 '.join(missing)}{'을' if missing[-1] == '학년' else '를'} 입력해 주세요.")
    else:
        try:
            with st.spinner("주제를 만들고 있어요. 10초쯤 걸릴 수 있어요."):
                st.session_state["topics"] = generate_topics(
                    f"고등학교 {grade}", career.strip(), interest.strip(), inquiry_type
                )
        except TopicError:
            st.error("주제를 만들지 못했어요. 입력한 내용은 그대로 있으니 잠시 뒤 다시 눌러 주세요.")

topics = st.session_state.get("topics")
if topics:
    st.header("추천 주제")
    st.write("틀린 내용이 있을 수 있어요. 그대로 옮기지 말고 선생님과 상의해 내 탐구로 바꿔보세요.")
    for topic in topics:
        with st.container(border=True):
            st.subheader(topic["title"], anchor=False)
            st.markdown(f"**탐구 방향**  \n{topic['direction']}")
            st.markdown(f"**더 깊이 들어가기**  \n{topic['extension']}")
    with st.expander("한 번에 복사하기"):
        st.code(
            "\n\n".join(
                f"{i}. {t['title']}\n탐구 방향: {t['direction']}\n더 깊이 들어가기: {t['extension']}"
                for i, t in enumerate(topics, start=1)
            ),
            language=None,
            wrap_lines=True,
        )
