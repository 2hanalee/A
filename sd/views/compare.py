"""대학별 전형 비교. 고른 대학과 전형은 주소에 저장된다(?univ=가천대&track=종합)."""

from html import escape

import streamlit as st

from utils.admission_data import WEIGHTS, describe_other, load_admission_data, split_steps
from utils.common_ui import WEIGHT_COLORS


def track_html(row) -> str:
    """전형 하나: 이름, 최종 단계 반영 비율 막대, 선발 단계, 지원 조건."""
    segments, spoken = "", []
    for weight in WEIGHTS:
        value = float(row[weight])
        if value <= 0:
            continue
        label = describe_other(row["전형방법"], value) if weight == "기타" else weight
        spoken.append(f"{label} {value:g}%")
        # 좁은 칸에는 숫자만 넣는다. 전체 내용은 아래 선발 단계에 글로 나온다.
        text = f"{label} {value:g}%" if value >= 30 else f"{value:g}%"
        segments += (f'<span class="seg" style="flex:{value:g} 1 0;'
                     f'background:{WEIGHT_COLORS[weight]}">{escape(text)}</span>')
    steps = "".join(
        f"<li><b>{escape(name)}</b>{escape(body)}</li>" for name, body in split_steps(row["전형방법"])
    )
    note = f'<p class="track-note">{escape(row["비고"])}</p>' if row["비고"] else ""
    has_minimum = row["수능최저"] == "있음"
    return f"""<div class="track">
<div class="track-head"><span class="track-univ">{escape(row["대학명"])}</span>
<span>{escape(row["전형명"])}</span>
<span class="track-min {'yes' if has_minimum else ''}">수능최저 {row["수능최저"]}</span></div>
<div class="bar" role="img" aria-label="최종 반영 비율: {escape(', '.join(spoken))}">{segments}</div>
<ul class="track-steps">{steps}</ul>{note}</div>"""


data = load_admission_data()

st.title("대입 전형 비교")
st.write("2028학년도 학생부교과·학생부종합 전형이에요. 논술과 정시는 아직 없어요.")

chosen = st.multiselect(
    "비교할 대학 (5곳까지)",
    data["대학명"].unique().tolist(),
    max_selections=5,
    placeholder="대학 이름을 입력하세요",
    key="univ",
    bind="query-params",
)
track = st.segmented_control(
    "전형", ["교과", "종합"], default="교과", required=True, key="track", bind="query-params",
    format_func=lambda t: f"학생부{t}",
)

if not chosen:
    st.info("대학을 고르면 전형마다 반영 비율, 선발 단계, 수능최저를 보여드려요.")
    st.stop()

rows = data[data["대학명"].isin(chosen) & (data["전형구분"] == track)]
# 자료 순서가 아니라 학생이 고른 순서대로 보여준다.
rows = rows.sort_values("대학명", key=lambda s: s.map(chosen.index), kind="stable")
missing = [name for name in chosen if name not in set(rows["대학명"])]

st.header(f"학생부{track} 전형 {len(rows)}개")
if missing:
    st.info(f"{', '.join(missing)}: 등록된 학생부{track} 전형이 없어요.")
if rows.empty:
    st.stop()

used = [w for w in WEIGHTS if rows[w].sum() > 0]
legend = "".join(
    f'<span><i style="background:{WEIGHT_COLORS[w]}"></i>{w}</span>' for w in used
)
st.html(f'<div class="legend">{legend}</div>')
st.write("막대는 마지막 단계의 반영 비율이에요.")
st.html("".join(track_html(row) for _, row in rows.iterrows()))

table = rows[["대학명", "전형명", *used, "수능최저", "전형방법", "비고"]]
with st.expander("표로 보기"):
    st.dataframe(
        table,
        hide_index=True,
        column_config={w: st.column_config.NumberColumn(format="%g%%") for w in used},
    )
    st.download_button(
        "엑셀용 파일(CSV) 받기",
        table.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"전형비교_학생부{track}.csv",
        mime="text/csv",
        icon=":material/download:",
    )
