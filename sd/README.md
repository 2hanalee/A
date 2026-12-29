# 진로진학 플랫폼

직업을 찾고, 관련 학과와 2028 대입 전형, 세특 주제까지 이어서 보는 Streamlit 앱입니다.

## 설치 없이 바로 써보기

`demo/index.html`을 내려받아 브라우저로 열면 됩니다. API 키가 필요 없습니다.
대입 비교는 실제 전형 자료이고, 직업·학과(8개씩)와 세특 주제는 예시입니다.
자료나 `demo/template.html`을 고친 뒤에는 `python demo/build.py`로 다시 만듭니다.

## 실행

```bash
pip install -r requirements.txt
streamlit run Home.py
```

키가 없으면 **예시 모드**로 실행됩니다. 실제 자료를 쓰려면 `.streamlit/secrets.toml.example`을
`.streamlit/secrets.toml`로 복사해 키를 넣으세요. 이 파일은 절대 커밋하지 않습니다.
Streamlit Community Cloud에서는 앱 설정의 Secrets에 같은 내용을 넣습니다.

## 구조

| 위치 | 역할 |
|---|---|
| `Home.py` | 시작점. 메뉴, 스타일, 푸터를 붙이고 화면을 실행 |
| `views/` | 화면별 코드: `home`, `explore`(직업·학과), `compare`(대입 비교), `topics`(세특) |
| `utils/common_ui.py` | 메뉴 이름과 주소, 공통 스타일 |
| `utils/career_api.py` | 커리어넷 API |
| `utils/admission_data.py` | 전형 자료 로딩과 가공 |
| `utils/gemini_api.py` | 세특 주제 추천 |
| `utils/sample.py`, `data/sample.json` | 키가 없을 때 쓰는 예시 자료 |
| `demo/` | 설치 없이 여는 체험판 |
| `data/admission_2028.csv` | 전형 자료 |
| `.streamlit/config.toml` | 색, 글꼴, 모서리 |
| `index.html` | GitHub Pages용 소개 페이지. 앱을 배포한 뒤 `APP_URL`을 채우면 검색이 켜짐 |

## 전형 자료를 고칠 때

반영률은 **마지막 단계** 기준이고 합이 100이어야 합니다. 출결·봉사처럼 교과가 아닌 항목만 `기타`에 넣습니다.
수정한 뒤 테스트를 돌리면 숫자가 `전형방법_원문`과 다르거나 전형구분이 잘못된 행을 찾아줍니다.

```bash
pip install -r requirements-dev.txt
pytest
```

## 문서

- [UI 검토와 개선안](docs/UI_REVIEW.md)
- [작업에 쓴 영문 프롬프트](docs/PROMPT.en.md)
