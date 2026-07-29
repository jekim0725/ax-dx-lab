# KOSPI 200 감사인 교차검증

KOSPI 200 구성 기업의 최신 감사인을 일괄 조회하고, OpenDART의 구조화 API와 사업보고서 원문에서 얻은 결과를 비교하는 프로젝트입니다.

단순히 200개 행을 채우는 것이 아니라, 각 값의 출처와 자동검증 수준을 함께 남기는 것이 목적입니다.

## 결과

2026년 7월 28일에 2025사업연도 기준으로 실행한 결과입니다.

| 검증 상태 | 기업 수 | 의미 |
|---|---:|---|
| `verified` | 167 | API와 감사보고서 원문이 일치합니다. |
| `api_only` | 6 | API에서만 감사인을 확인했습니다. |
| `document_only` | 5 | 원문에서만 감사인을 확인했습니다. |
| `mismatch` | 22 | API와 원문 자동 추출 결과가 다릅니다. |
| 합계 | 200 | 최종 감사인 값은 200건 모두 존재합니다. |

결과 파일은 [outputs/kospi200_auditors_2025.csv](outputs/kospi200_auditors_2025.csv)에 있습니다. `mismatch`는 자동검증 완료가 아니라 수동 검토 대상입니다.

## 처리 흐름

```text
KOSPI 200 종목코드
→ DART 고유번호 매칭
→ 최신 유효 사업보고서 선택
→ 감사인 API 조회
→ 공시 원문에서 감사인 추출
→ 감사인명 정규화 및 비교
→ 검증 상태와 근거 저장
```

최종 감사인은 구조화된 OpenDART API 값을 우선합니다. 원문 ZIP에는 당기·전기·자회사 감사인이 함께 포함될 수 있으므로, 원문에서 값을 찾았다는 사실만으로 정답이라고 판단하지 않습니다.

## 검증 상태

- `verified`: API와 원문이 정규화 후 일치합니다.
- `api_only`: API 값은 있지만 원문을 확정하지 못했습니다.
- `document_only`: API 값이 없고 원문에서만 확인했습니다.
- `mismatch`: 두 출처의 값이 다릅니다.
- `not_found`: 두 출처 모두 값을 확인하지 못했습니다.

## 실행 방법

### 1. 환경 준비

Python 3.11 이상이 필요합니다.

```bash
python -m venv .venv
python -m pip install -e .
```

`.env.example`을 `.env`로 복사한 뒤 [OpenDART](https://opendart.fss.or.kr/)에서 발급받은 인증키를 입력합니다.

```text
DART_API_KEY=발급받은_인증키
```

인증키와 캐시 파일은 Git에 포함되지 않습니다.

### 2. 전체 실행

```bash
kospi200-auditors \
  --input data/kospi200_companies_2026-07-28.csv \
  --output outputs/kospi200_auditors_latest.csv
```

Windows PowerShell에서는 한 줄로 입력하시면 됩니다.

```powershell
kospi200-auditors --input data/kospi200_companies_2026-07-28.csv --output outputs/kospi200_auditors_latest.csv
```

중단 후 이어서 실행하려면 `--resume`을 사용합니다.

```powershell
kospi200-auditors --input data/kospi200_companies_2026-07-28.csv --output outputs/kospi200_auditors_latest.csv --resume
```

원문 교차검증 없이 API만 빠르게 조회하려면 `--api-only`를 추가합니다.

## 주의사항

- KOSPI 200 구성 종목은 정기적으로 바뀝니다. 포함된 입력 파일은 2026년 7월 28일 작업 당시의 스냅샷입니다.
- OpenDART API 응답과 공시 내용은 정정공시 등에 따라 달라질 수 있습니다.
- 원문 파서는 모호한 경우 감사인을 임의로 선택하지 않습니다.
- `mismatch`, `api_only`, `document_only`는 필요에 따라 DART 원문 링크에서 직접 확인해야 합니다.
- 짧은 시간에 요청을 몰아서 보내지 않도록 기본 요청 간격을 0.75초로 설정했습니다.

## 공식 API

이 프로젝트는 OpenDART의 [고유번호](https://opendart.fss.or.kr/guide/detail.do?apiGrpCd=DS001&apiId=2019018), [공시검색](https://opendart.fss.or.kr/guide/detail.do?apiGrpCd=DS001&apiId=2019001), [회계감사인의 명칭 및 감사의견](https://opendart.fss.or.kr/guide/detail.do?apiGrpCd=DS002&apiId=2020009), [공시서류 원본파일](https://opendart.fss.or.kr/guide/detail.do?apiGrpCd=DS001&apiId=2019003)을 사용합니다.

## 프로젝트 문서

- [PROJECT.md](PROJECT.md): 문제, 사용자, 목표와 범위
- [SPEC.md](SPEC.md): 입출력과 실패 동작
- [DECISIONS.md](DECISIONS.md): 핵심 설계 판단
- [TEST_PLAN.md](TEST_PLAN.md): 검증 계획과 결과
- [STATUS.md](STATUS.md): 현재 상태와 다음 작업
- [RETROSPECTIVE.md](RETROSPECTIVE.md): 시행착오와 배운 점
