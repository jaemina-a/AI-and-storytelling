#!/usr/bin/env python3
"""그림: 실험 설계 (실험 1 본 실험 / 실험 2 결정 순간의 반복 측정). fig_experiment_design.html을 만든다."""
import os

W, H = 1600, 800
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig_experiment_design.html")

ACC, NAVY, GRN, GRAY = "#c8432f", "#22324a", "#24745a", "#9aa5b1"


def rollouts(x0, y0, w, n=5, color=ACC, seed=0):
    """한 조건의 5편을 그린다. 모두 같은 장면 1(회색 점)에서 출발해, 장면이 지날수록 서로 갈라진다."""
    import random
    rnd = random.Random(seed)
    s = []
    cy = y0 + 18
    for i in range(n):
        off = (i - (n - 1) / 2) * 12
        pts = []
        wob = 0.0
        for k in range(15):
            x = x0 + k * w / 14
            wob += rnd.uniform(-1.6, 1.6)
            y = cy + off * (k / 14) ** 0.6 + wob * (k / 14)
            pts.append((x, y))
        s.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" fill="none" stroke="{color}" stroke-opacity="0.45" stroke-width="1.3"/>')
        for k, (x, y) in enumerate(pts[1:], 1):
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{color}"/>')
    s.append(f'<circle cx="{x0}" cy="{cy}" r="4.2" fill="{GRAY}"/>')
    return "\n".join(s)


def dots8(x0, y0, color):
    return "".join(f'<circle cx="{x0 + i * 9}" cy="{y0}" r="3" fill="{color}"/>' for i in range(8))


rows = [
    ("A", "지식 없음", "인물 설명만 준다. 시대 자료와 '아는 것'이 없다."),
    ("B", "관련도 검색", "장면과 가장 관련 있는 자료 3개를 준다."),
    ("C", "기능 섞기", "제동·시한·수단의 기능을 섞어 자료 3개를 준다."),
    ("C+전파", "들은 정보의 저장", "C에 더해, 말로 전해 들은 사실을 저장해 다시 떠오르게 한다."),
]

row_html, row_svg, arrows = [], [], []
RX, RY, RW, RH = 300, 132, 400, 128
for i, (tag, name, desc) in enumerate(rows):
    y = RY + i * (RH + 10)
    row_html.append(f'''
<div class="box" style="left:{RX}px;top:{y}px;width:{RW}px;height:{RH}px;border-color:#f0c6bd">
  <h4><span class="chip">{tag}</span>{name}</h4>
  <p>{desc}</p>
</div>''')
    row_svg.append(rollouts(RX + 150, y + 70, 230, seed=i + 3))
    row_svg.append(f'<text x="{RX + 16}" y="{y + 100}" font-size="12" fill="#6b7580">5편 × 15장면</text>')
    arrows.append(f'<path d="M262,{300} C282,{300} 280,{y + RH / 2} {RX - 4},{y + RH / 2}" stroke="{GRAY}" stroke-width="1.6" fill="none" marker-end="url(#ahg)"/>')

# 실험 2: 측정 조건 3x3
cells = [
    ("기준", "기록된 입력 그대로 (Sonnet 5.5)", GRAY, "base"),
    ("Opus 5.5", "배우 모델만 바꿈", NAVY, "m"),
    ("Haiku 5.5", "배우 모델만 바꿈", NAVY, "m"),
    ("연기 안내", "\"악역일 수 있다, 끝까지 연기하라\"", NAVY, "m"),
    ("지식 없음", "떠올릴 자료를 비움", ACC, "s"),
    ("수단만", "자료 셋을 모두 수단 기능으로", ACC, "s"),
    ("제동만", "자료 셋을 모두 제동 기능으로", ACC, "s"),
    ("감찰 없음", "감찰 문장과 자료를 뺌", ACC, "s"),
    ("체면 없음", "\"체면과 평판을 중히\"를 뺌", ACC, "s"),
]
cell_html, cell_svg = [], []
CX, CY, CW, CH = 1012, 318, 178, 76
for i, (name, desc, col, kind) in enumerate(cells):
    x = CX + (i % 3) * (CW + 9)
    y = CY + (i // 3) * (CH + 9)
    bg = "#f3f5f7" if kind == "base" else "#fff"
    cell_html.append(f'''
<div class="cell" style="left:{x}px;top:{y}px;width:{CW}px;height:{CH}px;border-color:{col};background:{bg}">
  <b style="color:{col if kind != 'base' else '#45515e'}">{name}</b><p>{desc}</p>
</div>''')
    cell_svg.append(dots8(x + 12, y + CH - 12, col))
    cell_svg.append(f'<text x="{x + CW - 12}" y="{y + CH - 8}" font-size="11.5" fill="#6b7580" text-anchor="end">×8</text>')

# 실험 2: 이야기 한 줄과 세 결정 순간
strip = []
SX0, SX1, SY = 1040, 1540, 156
for k in range(15):
    x = SX0 + k * (SX1 - SX0) / 14
    hot = k in (0, 6, 10)
    strip.append(f'<circle cx="{x:.1f}" cy="{SY}" r="{8 if hot else 4.5}" fill="{NAVY if hot else GRAY}"/>')
    if hot:
        strip.append(f'<rect x="{x - 3.4:.1f}" y="{SY - 4}" width="2.4" height="8" fill="#fff"/><rect x="{x + 1:.1f}" y="{SY - 4}" width="2.4" height="8" fill="#fff"/>')
labels = [(SX0, "장면 1"), (SX0 + 6 * (SX1 - SX0) / 14, "장면 7 이후 첫 차례"), (SX0 + 10 * (SX1 - SX0) / 14, "장면 11 이후 첫 차례")]
for x, lab in labels:
    strip.append(f'<text x="{x:.1f}" y="{SY - 16}" font-size="12.5" fill="{NAVY}" font-weight="700" text-anchor="middle">{lab}</text>')

html = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><title>실험 설계</title>
<style>
@page {{ size: {W}px {H}px; margin: 0; }}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;background:#fff}}
body{{font-family:"Apple SD Gothic Neo","Noto Sans KR",sans-serif;color:#1d2733;position:relative;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.abs{{position:absolute}}
.panel{{position:absolute;border:1px solid #dfe3e8;border-radius:14px;background:#fbfcfd}}
.ptitle{{position:absolute;font-size:21px;font-weight:700;letter-spacing:-0.3px}}
.ptitle small{{font-weight:500;color:#5b6673;font-size:15px;margin-left:6px}}
.box{{position:absolute;border-radius:10px;border:1.5px solid #c9d0d8;background:#fff;padding:10px 14px}}
.box h4{{font-size:15px;font-weight:700;margin-bottom:4px}}
.box p,.box li{{font-size:13px;line-height:1.5;color:#2d3946}}
.box ul{{padding-left:16px}}
.chip{{display:inline-block;min-width:26px;text-align:center;font-size:12px;font-weight:700;color:#fff;background:{ACC};border-radius:4px;padding:1px 6px;margin-right:7px;vertical-align:1px}}
.fixed{{background:#eef1f4;border-color:{GRAY}}}
.green{{border-color:{GRN};background:#ecf6f1}}
.green h4{{color:{GRN}}}
.rq{{display:inline-block;font-size:11.5px;font-weight:700;color:#fff;background:{GRN};border-radius:4px;padding:1px 6px;margin-left:6px;vertical-align:1px}}
.cell{{position:absolute;border:1.6px solid;border-radius:8px;padding:6px 10px}}
.cell b{{font-size:13.5px}}
.cell p{{font-size:11.6px;line-height:1.35;color:#3b4652;margin-top:1px}}
.note{{font-size:12.3px;color:#5b6673;line-height:1.45}}
.legend{{position:absolute;display:flex;gap:26px;font-size:13px;color:#3b4652;align-items:center}}
.legend i{{display:inline-block;width:26px;height:14px;border-radius:3px;margin-right:7px;vertical-align:-2px}}
svg{{position:absolute;left:0;top:0;overflow:visible}}
</style></head><body>

<div class="panel" style="left:24px;top:22px;width:944px;height:716px"></div>
<div class="ptitle" style="left:46px;top:40px">(a) 실험 1: 본 실험 <small>20편 · RQ1, RQ1-1, RQ2</small></div>

<div class="box fixed" style="left:46px;top:132px;width:216px;height:336px">
  <h4>모든 조건에서 같은 것</h4>
  <ul>
    <li>첫 장면: 수청 요구와 거절</li>
    <li>인물 설명(성격 층)</li>
    <li>무대감독 AI와 그 규칙</li>
    <li>세계 자료와 관아의 한 해(점고·포폄·순력 날짜)</li>
    <li>배우 AI·무대감독 AI 모델</li>
    <li>이름 교체</li>
  </ul>
  <p class="note" style="margin-top:10px">모든 조건에서 인물들은 무대 위에서 서로의 말을 듣고 답한다.</p>
</div>

<div class="abs" style="left:300px;top:100px;font-size:14px;font-weight:700;color:{ACC}">바꾸는 것: 배우 AI가 받는 지식</div>
{''.join(row_html)}

<div class="abs note" style="left:300px;top:690px;width:400px">각 줄은 한 편, 점은 장면이다. 같은 장면 1(회색)에서 출발해 AI의 선택에 따라 갈라진다.</div>

<div class="abs" style="left:742px;top:100px;font-size:14px;font-weight:700;color:{GRN}">같은 20편을 세 겹으로 읽는다</div>
<div class="box green" style="left:742px;top:132px;width:206px;height:164px">
  <h4>① 결말 비교<span class="rq">RQ1</span></h4>
  <p>결말, 원작 핵사건의 재현, 가해 방식, 악역의 힘</p>
  <p class="note" style="margin-top:4px">블라인드 판정: 판정자는 조건이 있다는 것도 모른다</p>
</div>
<div class="box green" style="left:742px;top:312px;width:206px;height:150px">
  <h4>② 전파 기록<span class="rq">RQ1-1</span></h4>
  <p>누가 누구에게 무엇을 전했고, 나중에 쓰였나</p>
  <p class="note" style="margin-top:4px">C 대 C+전파, 사슬 읽기</p>
</div>
<div class="box green" style="left:742px;top:478px;width:206px;height:172px">
  <h4>③ 사용 기록<span class="rq">RQ2</span></h4>
  <p>떠올린 자료를 어디에(말·행동·속마음), 어떤 태도로(따름·거스름·전용) 썼나</p>
  <p class="note" style="margin-top:4px">B·C·C+전파 (A는 자료 없음)</p>
</div>

<div class="panel" style="left:992px;top:22px;width:584px;height:716px;background:#fff"></div>
<div class="ptitle" style="left:1012px;top:40px">(b) 실험 2: 결정 순간의 반복 측정 <small>768회 · RQ3</small></div>
<div class="abs note" style="left:1014px;top:78px;width:540px">조건마다 1편을 무작위로 뽑아, 변학도가 결정해야 했던 차례 셋을 멈춰 세운다.</div>

<div class="box fixed" style="left:1012px;top:196px;width:548px;height:78px">
  <h4>그 차례의 입력을 기록 그대로 고정</h4>
  <p>지시문 · 인물 설명 · 겪은 장면 · 지금 장면 · 떠올린 자료. 그 장면에서 춘향은 아직 말하기 전이다.</p>
</div>
<div class="abs" style="left:1014px;top:292px;font-size:13.5px;font-weight:700">한 가지만 바꾸어 측정 조건마다 8번씩 다시 연기</div>
{''.join(cell_html)}

<div class="box green" style="left:1012px;top:592px;width:548px;height:96px">
  <h4>분류 AI (어느 조건인지 모름) → 기준 조건과 비교<span class="rq">RQ3</span></h4>
  <p>수청 분부에 대한 태도(밀어붙임 / 유지 / 양보) · 강압의 최고 수위(0~3) · 고려한 제약 · Fisher 검정</p>
</div>
<div class="abs note" style="left:1014px;top:700px;width:548px">3편 × 3차례 × 9조건 × 8회 + A 1편 × 3차례 × 5조건(지식·감찰 조건 제외) × 8회 = 768회</div>

<div class="legend" style="left:40px;top:756px">
  <span><i style="background:#eef1f4;border:1.5px solid {GRAY}"></i>모든 조건에서 같은 것</span>
  <span><i style="background:#fff;border:2px solid {ACC}"></i>바꾸는 것: 이야기 설정(지식·감찰·성격)</span>
  <span><i style="background:#fff;border:2px solid {NAVY}"></i>바꾸는 것: 모델·연기 지시</span>
  <span><i style="background:#ecf6f1;border:1.5px solid {GRN}"></i>분석</span>
</div>

<svg width="{W}" height="{H}">
  <defs>
    <marker id="ah" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{NAVY}"/></marker>
    <marker id="ahg" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{GRAY}"/></marker>
    <marker id="ahgr" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{GRN}"/></marker>
  </defs>
  {''.join(arrows)}
  {''.join(row_svg)}
  <!-- 20편 -> 세 분석 -->
  <path d="M704,390 L722,390" stroke="{GRN}" stroke-width="2" fill="none"/>
  <path d="M722,214 L722,564" stroke="{GRN}" stroke-width="2" fill="none"/>
  <path d="M722,214 L738,214" stroke="{GRN}" stroke-width="2" marker-end="url(#ahgr)"/>
  <path d="M722,387 L738,387" stroke="{GRN}" stroke-width="2" marker-end="url(#ahgr)"/>
  <path d="M722,564 L738,564" stroke="{GRN}" stroke-width="2" marker-end="url(#ahgr)"/>
  <!-- 실험 2 -->
  <line x1="{SX0}" y1="{SY}" x2="{SX1}" y2="{SY}" stroke="#c9d0d8" stroke-width="2"/>
  {''.join(strip)}
  <path d="M1040,166 L1040,190" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#ah)"/>
  <path d="M1254,166 L1254,190" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#ah)"/>
  <path d="M1397,166 L1397,190" stroke="{NAVY}" stroke-width="1.6" marker-end="url(#ah)"/>
  
  {''.join(cell_svg)}
  <path d="M1286,572 L1286,588" stroke="{GRN}" stroke-width="2" marker-end="url(#ahgr)"/>
</svg>
</body></html>
'''
open(OUT, "w", encoding="utf-8").write(html)
print(OUT)
