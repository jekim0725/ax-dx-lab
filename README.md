# AX-DX Lab

AX-DX Lab은 AI와 디지털 기술을 활용해 실제 문제를 해결하고, 그 과정에서 얻은 설계 판단과 검증 방법을 축적하는 개인 프로젝트 저장소입니다.

이 저장소의 목적은 프로젝트 수를 늘리는 것이 아닙니다. 문제를 정확히 정의하고, 적절한 방법을 선택하고, 신뢰할 수 있는 결과를 만드는 과정을 반복 가능하게 만드는 것입니다.

## 핵심 관점

> 좋은 AX·DX 프로젝트는 “AI를 썼다”가 아니라, 문제를 정의하고 적절한 기술을 선택해 해결한 사고 과정을 보여주는 것입니다.

기본 흐름은 다음과 같습니다.

```text
문제 정의 → 설계 판단 → 구현 → 검증 → 한계 인식
```

AI는 문제 해결을 위한 도구입니다. 문제 정의, 기술 선택, 검증 기준, 최종 판단은 사람이 책임집니다.

## 저장소 구조

```text
ax-dx-lab/
├── README.md
├── PLAYBOOK.md
├── AI_COLLABORATION.md
├── templates/
│   ├── PROJECT.md
│   ├── SPEC.md
│   ├── DECISIONS.md
│   ├── TEST_PLAN.md
│   ├── STATUS.md
│   └── RETROSPECTIVE.md
└── projects/
```

- `PLAYBOOK.md`: 모든 프로젝트에 적용하는 철학과 기본 워크플로우
- `AI_COLLABORATION.md`: Claude Code, Codex 등 AI와 함께 일할 때의 공통 규칙
- `templates/`: 새 프로젝트에서 필요한 문서만 복사해 사용하는 템플릿
- `projects/`: 실제 프로젝트와 프로젝트별 기록

## 프로젝트

- [DART KAM Explorer](projects/dart-kam-explorer/README.md): 최신 감사보고서의 핵심감사사항을 구조화하고 초보자가 이해하기 쉬운 설명을 제공합니다. [웹 앱](https://ax-dx-dart-kam.streamlit.app/)
- [KOSPI 200 감사인 교차검증](projects/kospi200-auditor-verifier/README.md): KOSPI 200 기업의 최신 감사인을 OpenDART API와 공시 원문으로 수집하고 검증 상태를 기록합니다.

## 사용 방법

1. `projects/` 아래에 새 프로젝트 폴더를 만듭니다.
2. `templates/`에서 필요한 문서를 복사합니다.
3. 구현 전에 `PROJECT.md`, `SPEC.md`, `TEST_PLAN.md`의 핵심 항목을 먼저 작성합니다.
4. 중요한 선택은 `DECISIONS.md`, 진행 상황은 `STATUS.md`에 기록합니다.
5. 프로젝트가 끝나면 `RETROSPECTIVE.md`로 회고합니다.

모든 템플릿을 의무적으로 채우지는 않습니다. 프로젝트 규모와 위험에 맞게 필요한 문서만 사용합니다.

## 운영 원칙

- 프로젝트는 자유롭게 실험하되, 결과와 실패를 숨기지 않습니다.
- Playbook에는 여러 프로젝트에서 반복 확인된 원칙만 반영합니다.
- 새 문서나 규칙은 실제 필요가 생겼을 때만 추가합니다.
- 구현 결과보다 판단의 근거와 검증 가능성을 우선합니다.
