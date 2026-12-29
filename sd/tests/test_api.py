import pytest
import requests

from utils import career_api as api


class Response:
    def __init__(self, content=b"", payload=None):
        self.content, self.payload = content, payload

    def raise_for_status(self):
        pass

    def json(self):
        if self.payload is None:
            raise ValueError
        return self.payload


def reply(monkeypatch, response):
    def get(*args, **kwargs):
        if isinstance(response, Exception):
            raise response
        return response
    monkeypatch.setattr(requests, "get", get)


def test_auth_error_is_not_reported_as_empty(monkeypatch):
    reply(monkeypatch, Response(b"<result><content><code>-1</code></content></result>"))
    with pytest.raises(api.CareerApiError):
        api.search_major("컴퓨터")


def test_empty_result_is_not_an_error(monkeypatch):
    reply(monkeypatch, Response(b"<dataSearch></dataSearch>"))
    assert api.search_major("없는학과") == []


def test_error_never_carries_the_key(monkeypatch, caplog):
    reply(monkeypatch, requests.ConnectionError("https://x/?apiKey=SECRETKEY"))
    with pytest.raises(api.CareerApiError) as caught:
        api.search_job("개발자")
    assert "SECRETKEY" not in str(caught.value) + caplog.text


@pytest.mark.parametrize("value, expected", [
    ("5800", "5,800만원"), ("5,800", "5,800만원"), (None, "정보 없음"), ("협의", "협의")])
def test_format_wage(value, expected):
    assert api.format_wage(value) == expected
