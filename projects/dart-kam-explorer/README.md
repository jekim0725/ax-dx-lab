# DART KAM Explorer

기업명이나 종목코드로 최신 사업보고서를 찾고, 감사보고서의 핵심감사사항(Key Audit Matters)을 읽기 쉽게 보여주는 Streamlit 웹 도구입니다.

AI가 새로운 회계 판단을 만드는 것이 아니라, DART 원문의 제목·선정 이유·감사인의 대응을 구조화하고 초보자가 이해하기 쉬운 설명을 덧붙이는 것이 목적입니다.

## 주요 기능

- 기업명 또는 종목코드로 DART 기업을 검색합니다.
- 최신 유효 사업보고서와 연결·별도 감사보고서를 선택합니다.
- 감사인, 보고기간, 접수번호와 원문 링크를 표시합니다.
- 핵심감사사항의 제목, 선정 이유와 감사인의 대응을 구분합니다.
- Gemini를 사용해 쉬운 설명과 핵심 회계용어 풀이를 생성합니다.
- 파싱이 불완전하거나 AI 응답을 검증하지 못하면 원문 확인이 필요하다고 표시합니다.

## 처리 흐름

```text
기업 검색
→ DART 고유번호 매칭
→ 최신 사업보고서 선택
→ 감사보고서 첨부와 본문 구간 선택
→ KAM 구조화
→ Gemini 쉬운 설명 생성
→ 원문 링크와 함께 표시
```

## 로컬 실행

Python 3.11 이상이 필요합니다.

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -e ".[web]"
Copy-Item .env.example .env
```

`.env`에 OpenDART 인증키와 Gemini API 키를 입력합니다.

```dotenv
DART_API_KEY=발급받은_OpenDART_인증키
GEMINI_API_KEY=발급받은_Gemini_API_키
GEMINI_MODEL=gemini-3.1-flash-lite
```

앱을 실행합니다.

```powershell
& .\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

## 테스트

```powershell
& .\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## 배포

### Streamlit Community Cloud

- 앱: https://ax-dx-dart-kam.streamlit.app/
- 저장소: `jekim0725/ax-dx-lab`
- 브랜치: `main`
- Main file path: `projects/dart-kam-explorer/streamlit_app.py`
- Secrets: `DART_PROXY_URL`, `DART_PROXY_TOKEN`, `GEMINI_API_KEY`, `GEMINI_MODEL`

### Vercel

- 프록시: https://for-cpa-inky.vercel.app/api/dart_proxy
- 저장소: `jekim0725/ax-dx-lab`
- Root Directory: `projects/dart-kam-explorer`
- 환경변수: `DART_API_KEY`, `DART_PROXY_TOKEN`
- 리전: 서울(`icn1`)

Vercel 배포가 끝나면 생성된 `/api/dart_proxy` 주소를 Streamlit의 `DART_PROXY_URL`에 입력합니다.

## 보안과 데이터

- 실제 API 키와 토큰은 `.env` 또는 배포 서비스의 Secrets에만 저장합니다.
- Gemini에는 공개된 KAM 제목·선정 이유·감사 대응 문구만 전송합니다.
- DART 및 AI 결과 캐시는 조회 성능을 위한 임시 파일이며 영구 데이터베이스가 아닙니다.

## 알려진 한계

- DART 문서 구조가 기업마다 달라 일부 공시는 수동 확인이 필요합니다.
- 생성된 쉬운 설명은 원문을 대체하지 않습니다.
- Streamlit의 임시 파일은 재시작이나 재배포 시 사라질 수 있습니다.
- 외부 API 정책과 모델 제공 상태에 따라 설정을 갱신해야 할 수 있습니다.

## 관련 문서

- [PROJECT.md](PROJECT.md)
- [SPEC.md](SPEC.md)
- [DECISIONS.md](DECISIONS.md)
- [TEST_PLAN.md](TEST_PLAN.md)
- [STATUS.md](STATUS.md)
- [RETROSPECTIVE.md](RETROSPECTIVE.md)
- [간단 설계](docs/dart-kam-mvp-simple.md)
- [상세 PRD](docs/dart-kam-prd.md)
