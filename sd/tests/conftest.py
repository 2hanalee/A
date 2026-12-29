import sys
from pathlib import Path

import pytest
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    """테스트마다 캐시를 비우고, 실제 키 대신 가짜 키를 쓴다."""
    st.cache_data.clear()
    monkeypatch.setattr(st, "secrets", {"CAREERNET_API_KEY": "SECRETKEY", "GEMINI_API_KEY": "SECRETKEY"})
