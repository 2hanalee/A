"""앱 시작점. 페이지 목록과 공통 틀만 담당하고, 화면 내용은 views/ 에 있다."""

import streamlit as st

from utils.common_ui import PAGES, inject_css, render_footer, render_nav

st.set_page_config(page_title="진로진학 플랫폼", page_icon="🧭", layout="centered")

page = st.navigation(list(PAGES.values()), position="hidden")
inject_css()
render_nav(page)
page.run()
render_footer()
