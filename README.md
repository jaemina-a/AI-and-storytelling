# 춘향이 세상을 알 때 · When Chunhyang Knows Her World

AI와 스토리텔링(SLA333) 기말 프로젝트 · 4조 Story4AI

인물의 성격은 그대로 두고, 각 인물이 알 만한 조선 후기 지식만 RAG로 나눠 주면 AI 역할극 《춘향전》의 사랑과 악역은 어떻게 달라질까?

## 한 줄 결론

아는 것이 생긴 춘향은 언약을 내려놓지 않았다. 내려놓은 것은 몽룡이 구해 주리라는 기다림이었다.

- **RQ1 (춘향의 사랑, 채트먼):** 지식이 있는 춘향도 약속 때문에 거절했지만, 몽룡을 기다리지 않고 의무·청원·기록이라는 지식으로 직접 싸웠다. 사랑이 줄거리를 정하는 순간은 중반에서 결말로 옮겨 갔다.
- **RQ2 (변학도의 악, 보글러):** 지식이 있는 이야기에서 변학도는 더 일찍 '그림자'에서 '관문 수호자'로 돌아섰다. 그의 악은 매보다 기록에 남지 않는 압박에 있었다.

## 방법

- **역할극:** 감독 AI(Claude Fable 5.2)가 장면을 열고, 배우 AI 네 명(Claude Sonnet 5.5)이 변학도·춘향·몽룡·월매를 연기한다. 장면마다 대사·행동·속마음을 쓴다.
- **지식:** 조선 후기 제도·생활 자료 28개를 인물마다 다르게 풀어 쓰고, BM25 검색으로 장면마다 최대 세 개를 준다. 무엇을 받았고 어디에 썼는지 모두 기록한다.
- **조건:** A(자료 없음), B(단순 RAG), C(쓴 자료는 덜 뽑고 종류를 섞음), C+전파(들은 말도 저장). 조건마다 5편, 모두 20편, 편당 15장면.
- **분석:** 조건을 모르는 AI 독자가 스무 편을 채트먼·보글러 기준으로 두 번 다시 읽었다. 결정적 순간만 다시 돌린 실험도 두 개 했다(춘향의 거절 96회, 변학도의 결정 768회).

## 폴더 구조

| 위치 | 내용 |
|---|---|
| `report/` | 최종 보고서 (`report_en.md`·`report_ko.md`, docx, 그림) |
| `output/pptx/` | 최종 발표 덱(한·영)과 발표 대본 |
| `output/pdf/` | 실험 설계·이야기 생성 과정 그림 |
| `docs/` | 프로젝트 문서: 방향 설정(01–03), 논문 초안(04), **실험 설정의 단일 원본(05)**, 설계 반복 기록(06–07), 이야기 분석(09), 연구 질문 답(10) |
| `docs/research/` | RAG 자료집을 만들 때 쓴 조선 후기 제도·역사 조사 |
| `docs/share/` | 대표 이야기 N04의 전문과 줄거리 |
| `docs/figures/` | 그림 원본과 생성 스크립트 |
| `experiment/` | 실험 코드 (아래) |

## 실험 코드

| 파일 | 하는 일 |
|---|---|
| `experiment/run.py` | 이야기 생성기. `build`(문서에서 설정 추출) · `run <ID>`(이야기 생성) · `check`(점검) |
| `experiment/blind.py` | 조건 표시를 지운 블라인드 판정용 사본 만들기 |
| `experiment/analyze.py` | 자료 사용·지식 전파·시간표 집계 |
| `experiment/love_probe.py` | 춘향의 거절 순간을 지식만 바꿔 다시 돌리기 (실험 2) |
| `experiment/probe.py` | 변학도의 결정 순간을 요소 하나씩 바꿔 다시 돌리기 (실험 3) |
| `experiment/pressure.py` | 이야기 전체에서 변학도의 압박 수위 분류 |
| `experiment/config/config.json` | `docs/05_experiment_setup.md`에서 뽑은 설정 |

**준비:** Python 3 표준 라이브러리만 쓴다. 모델 호출은 API 키가 아니라 로그인된 Claude Code CLI(`claude -p`)로 한다. 실행 파일 위치는 환경변수 `CLAUDE_BIN`으로 지정할 수 있다.

**한 편 돌리기 (N04와 같은 C+전파 조건):**

```bash
export RUN_SET=repro CONDITION=C PROPAGATE=1 SCENES=15 DIRECTOR_MODEL=claude-fable-5-2
export PLACES=1 REVERSAL=1 NEWKB=1 JINYEON=none ONSTAGE=1 ENDING=1 TWIST=1 EXITS=1 DEMAND=1 \
       CARDS=1 FINAL=1 EVENTSTAGE=1 LATE=1 EVENTCHECK=1 VILLAINEND=1 FINALPLACE=1 ARC=1 TRACE=1 PACE=1
python3 experiment/run.py run REPRO-CP-01
```

한 편에 AI 호출 약 120번, 30~40분이 걸린다. 모델 출력은 매번 달라서 같은 이야기가 다시 나오지는 않는다.

## 저장소에 없는 것

- **실험 데이터(`experiment/runs/`, 실행 로그):** 생성된 이야기 원본, 블라인드 판정, 반복 실험 응답은 용량 문제로 올리지 않았다. 대표 이야기 N04는 `docs/share/`에 있다.
- **수업 읽기 자료:** 저작권 문제로 올리지 않았다.
- **영상:** N04를 바탕으로 만든 영상은 완성되면 추가한다.
