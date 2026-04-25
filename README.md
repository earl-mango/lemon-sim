# lemon-solver

> AI 페어프로그래밍 방식으로 알고리즘 + 웹 자동화 연구를 위해 작성된 프로젝트입니다.

![example.gif](./example.gif)

브라우저 안의 숫자 격자에서 **합이 정확히 10이 되는 직사각형**을 반복해서 골라내야 하는 [레몬 게임](https://wwme.kr/lemon/play?mode=normal)을 Playwright와 Python 솔버로 자동 플레이하는 실험입니다.
이 문제는 사실상 고전 *"Fruit Box"* 퍼즐과 동형이며, **최적해를 구하는 것이 NP-hard에 가까운 조합 최적화 문제**입니다.
`lemon-solver`는 이 문제를 현실적 시간 안에 얼마나 잘 풀 수 있는지를 측정하기 위한 베이스라인입니다.

---

## 이 프로젝트가 다루는 것

| 분야 | 내용 |
| ------ | ------ |
| **웹 자동화** | Svelte 기반 DOM의 상태를 단일 `page.evaluate`로 추출 → 좌표 계산 → 실제 포인터 이벤트로 드래그 |
| **탐색/휴리스틱** | 2D prefix sum으로 직사각형 합을 O(1)에 질의, 후보를 점수 기준으로 정렬해 Greedy 선택 |
| **실험 인프라** | 오프라인 솔버 유닛테스트(0.05s) + 실 브라우저 스모크, 결과를 JSONL로 축적해 튜닝 |

## 연구 목적에 대한 선

> **이 저장소는 기술 실험용이며, 타인이 운영하는 서비스의 랭킹/경쟁 환경을 교란할 의도가 없습니다.**

구체적으로 다음은 **범위 밖**이며 의도적으로 구현하지 않습니다:

- 외부 플랫폼 로그인 자동화
- 공개 리더보드 / 대회 점수 제출
- 봇 탐지 회피, 사용자 지문 위조, 레이트리밋 우회
- 사이트 운영자의 중단 요청에 반하는 재배포

합리적인 사용 범위는 **로컬에서 알고리즘 비교, 웹 자동화 학습, 퍼즐 탐색 연구**입니다.
이 외 용도로의 포크·개작은 권장하지 않으며, 본인 책임 영역입니다.

---

## 게임을 한 줄로

```text
10x17 격자 · 각 칸에 1~9 숫자 · 일부는 "레몬" (+4점 보너스)
직사각형을 드래그 선택 → 합이 정확히 10이면 전부 0으로 사라짐 → 점수 획득
제한시간 2분 · 합 10을 만들 수 없으면 보드 자동 리셋
```

## 왜 어려운가

- 격자에 총 170셀, 가능한 직사각형 수는 이론상 `C(11,2) × C(18,2) = 55 × 153 = 8,415`개.
- 각 이동이 보드 상태를 변경하므로 **후속 수가 동적으로 바뀜** — 지금 최적처럼 보이는 선택이 미래 기회를 잘라낸다.
- 완전 탐색은 `O(k!)` 수준의 수 조합으로 발산. 근사/휴리스틱이 필수.

## 접근 방법 — 현재 구현된 솔버

**GreedySolver (v1)** — 매 턴, 가능한 모든 합-10 직사각형을 열거한 뒤 아래 점수로 최선 1개 선택:

```text
score = (제거되는 비어있지 않은 셀 수) + 4 × (제거되는 레몬 개수)
동점 시 → 면적이 작은 순(빨리 클릭 가능) → (r1, c1, r2, c2) 사전식 순
```

핵심 특성:

- **연산 속도**: 2D prefix sum 덕에 rect 합 조회가 O(1). 한 턴 선택에 수 ms.
- **현재 관측 점수**: 1판 약 **500–600점 / 192무브 / 2분**. 이것이 갱신 대상 베이스라인입니다.
- **교체 용이성**: `Solver` Protocol로 분리 — 탐색 깊이를 늘린 `BeamSolver`, 몬테카를로 롤아웃 솔버 등이 `browser.py` 수정 없이 플러그 인 가능.

## 프로세스 플로우

```mermaid
flowchart TD
    A([CLI 실행]) --> B[Playwright Chromium 기동]
    B --> C[레몬 게임 페이지 진입]
    C --> D{입력 모드<br/>버튼 라벨 확인}
    D -->|버튼: 드래그| E[드래그 모드로 전환]
    D -->|버튼: 클릭| F[이미 드래그 모드]
    E --> G[게임 시작 클릭]
    F --> G
    G --> H[카운트다운 끝날 때까지<br/>셀 값 채워질 때까지 폴링]
    H --> I[/board = read_board<br/>page.evaluate 1회 왕복/]
    I --> J[solver.next_move board]
    J --> K{move 있음?}
    K -->|있음| L[perform_move<br/>mousedown→move→up]
    L --> M{is_game_over?}
    K -->|없음 = 판 리셋 대기| N[200ms 휴면]
    N --> M
    M -->|false| I
    M -->|true| O[점수/이동 기록 저장]
    O --> P{남은 runs?}
    P -->|있음| Q[다시하기 클릭]
    Q --> H
    P -->|없음| R[브라우저 유지<br/>사용자가 닫을 때까지 대기]
    R --> S([종료])
```

핵심 포인트:

- 보드는 DOM이지만 상태는 **단일 `page.evaluate` 왕복**으로 한 번에 추출(10×17=170 셀 + 레몬 플래그).
- 드래그는 Playwright의 mouse API로 `mousedown → 중간 스텝 move → mouseup`. 게임은 `slow_mo` 지연에 민감해 기본값 0ms 필요.
- 규칙 다이얼로그, 3-2-1 카운트다운, 판 리셋, 게임 종료 네 가지 전이 상태 모두 폴링으로 검출.

## 아키텍처

```text
 ┌──────────────────────── cli.py ────────────────────────┐
 │  argparse → _async_main                                │
 │    ▼                                                   │
 │  GameClient (Playwright)        Solver (pure Python)   │
 │   open_game                      GreedySolver          │
 │   read_board  ─────► Board ────►  next_move            │
 │   perform_move ◄───── Move  ◄────                      │
 │   is_game_over                                         │
 │   wait_for_close                                       │
 └────────────────────────────────────────────────────────┘
```

- **`board.py`** — `Cell`, `Move`, `Board` 데이터 모델 + 2D prefix sum.
- **`solver.py`** — `Solver` 프로토콜 + `GreedySolver`. **브라우저 의존성 0**이라 pytest가 0.05초.
- **`browser.py`** — Playwright 래퍼만. DOM 읽기/마우스 입력 외의 로직 금지.
- **`runner.py`** — `play_one_game` 한 판 오케스트레이션.
- **`cli.py`** — argparse + 다판 반복 + 결과 직렬화.

## Quick Start

```bash
# 의존성 설치 (uv 사용)
uv sync --all-extras
uv run playwright install chromium

# 1판 자동 플레이 (기본: 브라우저가 보이고, 끝나도 창을 닫을 때까지 대기)
uv run lemon-solver

# 5판 연속 + 결과 로그
uv run lemon-solver --runs 5 --out results.jsonl

# CI / 헤드리스
uv run lemon-solver --runs 10 --headless --no-wait

# 순수 로직 테스트 (브라우저 없이)
uv run pytest
```

### 출력 예시

```text
run 1/5: score=587 moves=192 elapsed=119.9s
run 2/5: score=612 moves=201 elapsed=119.8s
...
summary: avg=598.4 best=612
[ready] 브라우저를 닫으면 종료됩니다.
```

## GUI 시뮬레이터 (오프라인)

브라우저에서 Greedy 알고리즘과 2D prefix sum을 시각적으로 관찰할 수 있는 독립 시뮬레이터가 `web/` 디렉터리에 있습니다. Playwright 봇과는 별개로 동작합니다.

```bash
cd web
pnpm install
pnpm dev          # → http://localhost:5173
pnpm test:unit --run   # vitest (단위 + parity)
pnpm build        # 정적 SPA
```

### 주요 기능

- **Seed 기반 결정적 보드 생성** (재현 가능한 실험).
- **Play / Step / Reset** — 자동 재생, 한 수씩 실행, 초기 상태 복귀.
- **Scan 모드** — Greedy 4중 루프의 의미 있는 이벤트(candidate / skip-break)를 색으로 시각화.
- **Prefix sum 오버레이** — 11×18 누적합 격자 표시 토글.
- **Top-N 후보 오버레이** — 정렬된 상위 3개를 파란 계열 투명도로 구분.
- **키보드**: Space=Play/Pause, →=Step, R=Reset, N=New seed, S=Scan 토글.

### 배포 (Vercel)

`web/`는 순수 SPA (`@sveltejs/adapter-static`)로 빌드됩니다.

1. Vercel 프로젝트 생성 시 **Root Directory**를 `web`으로 설정.
2. `web/vercel.json`에 framework/output 지정이 있어 자동 감지됨.
3. Preview URL에서 Play/Step/Reset이 모두 브라우저 내에서 동작 (서버 호출 없음).
4. 로컬 확인: `cd web && pnpm build && pnpm preview` → <http://localhost:4173>.

### 배포 (GitHub Pages)

`.github/workflows/deploy-pages.yml`이 `main` 브랜치 push 시 자동으로 `web/`을 빌드해 GitHub Pages에 배포합니다.

**최초 1회 수동 설정**:

1. GitHub 저장소 → **Settings → Pages**.
2. **Build and deployment → Source**를 **"GitHub Actions"** 로 변경.
3. (`gh-pages` 브랜치를 만들 필요 없음 — Actions가 직접 업로드합니다.)

**동작**:

- `BASE_PATH=/<repo-name>`이 빌드 시 주입되어 에셋 경로가 `https://<user>.github.io/<repo-name>/` 기준으로 생성됩니다.
- `main`에 push되거나 Actions 탭에서 수동 실행(`workflow_dispatch`)하면 배포됩니다.
- 배포된 URL은 Actions 로그의 `environment: github-pages` 블록에서 확인 가능.

Vercel과 GitHub Pages는 **공존 가능**합니다 — Vercel은 `BASE_PATH` 없이 배포되어 `/` 루트 기준으로 작동하고, GitHub Pages는 `/<repo>` 하위에서 작동합니다.

### Python ↔ TS 동등성

`tests/fixtures/boards.json`이 Python과 TS의 공통 계약입니다. `scripts/gen_parity_fixtures.py`로 재생성 가능. `uv run pytest tests/test_parity.py`와 `cd web && pnpm test:unit --run parity`가 모두 통과해야 합니다.

## 프로젝트 구조

```text
lemon-solver/
├── lemon_solver/
│   ├── board.py        # Cell, Move, Board + 2D prefix sum
│   ├── solver.py       # Solver Protocol + GreedySolver
│   ├── browser.py      # Playwright GameClient
│   ├── runner.py       # play_one_game 오케스트레이션
│   └── cli.py          # argparse 엔트리
├── tests/              # 25개 오프라인 테스트
├── scripts/            # 진단/스모크 스크립트
└── docs/superpowers/specs/
    └── 2026-04-23-lemon-solver-design.md
```

## 한계 & 앞으로

- **Greedy는 로컬 옵티멈에 갇힐 수 있음** — 큰 레몬 조합을 위해 작은 이동을 쌓는 전략은 못함.
- **다음 실험**: `BeamSolver` (N수 앞 시뮬레이션), 몬테카를로 롤아웃, 보드 분할 후 부분 최적화.
- **오프라인 벤치**: 실제 플레이에서 수집한 보드 스냅샷 세트에 대해 각 솔버의 평균 점수 비교 (현재 파이프라인이 이를 지원하도록 설계됨 — `results.jsonl` 포맷이 회귀 기준).

## 참조 및 출처

- 참조 대상 게임: [wwme.kr 레몬 게임](https://wwme.kr/lemon/play?mode=normal) (덥덥미 운영).
- 퍼즐은 널리 알려진 *Fruit Box / Apple Game*과 동형 — 본 프로젝트는 해당 사이트의 구현을 **플레이 대상**으로만 사용합니다.

## 라이선스

연구/학습 용도 한정, 무보증. 2차 배포 시 원 사이트 운영자의 입장을 존중할 것.
