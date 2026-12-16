#!/usr/bin/env python3
"""그림: RAG 체계의 구조 (자료집 → 인물별 검색 → 3개 고르기 → 배우 프롬프트 → 기록·전파).

fig_rag_system.html(한국어)과 fig_rag_system_en.html(영어)을 만든다.
내용은 experiment/run.py의 검색 부분(BM25, search_grain, trace_and_spread)과
experiment/config/config.json의 자료집(28항목, 인물별 서술 77개)을 그대로 따른다.

PNG로 바꾸기 (Chrome 헤드리스, 이 폴더에서):
  CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
  shot() {  # 이름, 높이
    "$CHROME" --headless=new --hide-scrollbars --window-size=1100,$2 --force-device-scale-factor=1 \
        --screenshot=$1.png "file://$PWD/$1.html"
    "$CHROME" --headless=new --hide-scrollbars --window-size=1100,$2 --force-device-scale-factor=2 \
        --screenshot=$1@2x.png "file://$PWD/$1.html"
  }
  shot fig_rag_system 532; shot fig_rag_system_en 588
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
W = 1100
# 언어마다 글 길이가 달라 상자 높이를 따로 둔다: (전체 높이, ① 자료집, ② 검색, ④ 프롬프트)
GEOM = {"ko": (532, 452, 196, 206), "en": (588, 508, 196, 236)}

T = {
    "ko": {
        "file": "fig_rag_system.html",
        "lang": "ko",
        "font": '"Apple SD Gothic Neo","Noto Sans KR",sans-serif',
        "title": "RAG 체계의 구조",
        "c1": "자료집",
        "c1_tag": "연구팀이 만들어 고정",
        "c1_lead": "조선 후기 제도·생활 <b>28항목</b>. 항목마다 확인한 사실 하나를, 인물이 알 법한 방식으로 다시 썼다.",
        "item": "K2 수청과 율",
        "fact_l": "사실",
        "fact": "관리가 창기와 자면 장 60(『대명률』). 수청은 관행.",
        "v": [
            ("byeon", "변학도", "법조문으로 안다", "제동", "g-j", "“…율문에는 관리가 창기와 자면 장 60이라는 조항이 있고…”"),
            ("chunhyang", "춘향", "들은 말로 안다", "수단", "g-s", "“…그것이 법으로 정해진 일인지는 모른다.”"),
            ("wolmae", "월매", "오랜 경험으로 안다", "수단", "g-s", "“…율에는 벼슬아치가 기생과 자면 매를 맞는다는 조문이 있다고…”"),
            ("mongryong", "이몽룡", "이 항목은 열람 범위 밖", "", "", ""),
        ],
        "c1_foot": "<b>인물별 서술 77개</b> · 변학도 23, 춘향 17, 이몽룡 15(+2), 월매 20<br><b>기능 표시</b> · 제동 27, 시한 7, 수단 43",
        "c2": "검색",
        "c2_tag": "장면마다 · 등장하는 배우마다",
        "q_l": "질의",
        "q": "무대감독이 쓴 장면 머리글<br><span class='k'>때 · 곳 · 등장인물 · 상황</span>",
        "idx_l": "대상",
        "idx": "그 인물의 서술만<br><span class='k'>다른 인물의 서술은 보이지 않는다</span>",
        "bm_l": "방식",
        "bm": "BM25 점수<br><span class='k'>한글 글자 2-gram, 제목과 본문</span>",
        "c3": "3개 고르기",
        "c3_tag": "조건마다 다름",
        "conds": [
            ("A", "검색하지 않는다. ‘아는 것’도 뺀다."),
            ("B", "점수가 높은 3개."),
            ("C", "이미 떠오른 자료는 점수를 (1+떠오른 횟수)²로 나누고, 셋째는 앞의 둘에 없는 기능에서 고른다."),
            ("C+전파", "C와 같고, 들은 말도 검색 대상에 든다."),
        ],
        "c4": "배우 프롬프트",
        "c4_tag": "배우 AI · Sonnet 5.5",
        "p_fixed": "인물 설명 · 아는 것 · 겪은 장면 · 지금 장면",
        "p_recall": "[떠올릴 수 있는 것]",
        "p_line": "“쓸지 말지는 당신이 인물로서 판단하세요.”",
        "p_items": ["자료 1", "자료 2", "자료 3"],
        "out": "말 · 행동 · 속마음",
        "c5": "기록",
        "c5_tag": "모든 장면",
        "log1": "<b>검색 기록</b> · 장면, 인물, 질의, 자료, 점수",
        "log2": "<b>기록자 AI</b> · 쓴 자료마다 어디에(말·행동·속마음), 어떻게(따름·거스름·전용)",
        "log3": "<b>전파</b> · 말로 꺼낸 사실은 “○○에게서 들었다”로 저장해, 듣는 인물의 검색 대상에 더한다 (C+전파)",
        "spread": "C+전파: 들은 말이 검색 대상에 더해진다",
        "legend": [("fixed", "고정한 것"), ("acc", "조건마다 바뀌는 것"), ("grn", "남기는 기록")],
    },
    "en": {
        "file": "fig_rag_system_en.html",
        "lang": "en",
        "font": '"Helvetica Neue","Arial",sans-serif',
        "title": "Structure of the RAG system",
        "c1": "Knowledge base",
        "c1_tag": "built and frozen by the team",
        "c1_lead": "<b>28 items</b> on late-Joseon institutions and life. Each checked fact is rewritten as each character would know it.",
        "item": "K2 Bedchamber service and the law",
        "fact_l": "Fact",
        "fact": "An official who sleeps with a courtesan: 60 strokes (Great Ming Code). Service is a custom.",
        "v": [
            ("byeon", "Byeon", "knows the statute", "brake", "g-j", "“…the code has an article giving sixty strokes to an official who sleeps with a courtesan…”"),
            ("chunhyang", "Chunhyang", "knows by hearsay", "means", "g-s", "“…I do not know whether it is law.”"),
            ("wolmae", "Wolmae", "knows by experience", "means", "g-s", "“…the code even has an article saying an official who sleeps with a courtesan is beaten…”"),
            ("mongryong", "Mongryong", "no access to this item", "", "", ""),
        ],
        "c1_foot": "<b>77 character versions</b> · Byeon 23, Chunhyang 17, Mongryong 15 (+2), Wolmae 20<br><b>Function tags</b> · brake 27, deadline 7, means 43",
        "c2": "Retrieval",
        "c2_tag": "every scene · every actor on stage",
        "q_l": "Query",
        "q": "The director's scene header<br><span class='k'>time · place · cast · situation</span>",
        "idx_l": "Pool",
        "idx": "That character's versions only<br><span class='k'>others' versions stay hidden</span>",
        "bm_l": "Scoring",
        "bm": "BM25 over title and text<br><span class='k'>Korean character bigrams</span>",
        "c3": "Pick three",
        "c3_tag": "differs by condition",
        "conds": [
            ("A", "No retrieval. Basic knowledge is removed too."),
            ("B", "The three highest scores."),
            ("C", "Scores are divided by (1 + times already recalled)²; the third item comes from a function the first two lack."),
            ("C+Spread", "As C, and heard facts join the pool."),
        ],
        "c4": "Actor prompt",
        "c4_tag": "Actor AI · Sonnet 5.5",
        "p_fixed": "Character sheet · basic knowledge · past scenes · current scene",
        "p_recall": "[Things you may recall]",
        "p_line": "“Whether to use them is your decision as the character.”",
        "p_items": ["Item 1", "Item 2", "Item 3"],
        "out": "speech · action · inner thought",
        "c5": "Records",
        "c5_tag": "every scene",
        "log1": "<b>Retrieval log</b> · scene, character, query, items, scores",
        "log2": "<b>Recorder AI</b> · for each item used: where (speech, action, inner thought) and how (follow, go against, repurpose)",
        "log3": "<b>Spread</b> · a fact said aloud is stored as “heard from …” and joins each listener's pool (C+Spread)",
        "spread": "C+Spread: heard facts join the pool",
        "legend": [("fixed", "held fixed"), ("acc", "changes by condition"), ("grn", "records kept")],
    },
}

CROP = {
    "byeon": "width:125%;left:-12%;top:-4%",
    "chunhyang": "width:150%;left:-25%;top:-2%",
    "mongryong": "width:150%;left:-25%;top:-6%",
    "wolmae": "width:140%;left:-22%;top:-2%",
}

CSS = """
@page { size: %(W)dpx %(H)dpx; margin: 0; }
:root{
  --ink:#1d2733; --sub:#5b6673; --line:#c9d0d8; --fixed:#eef1f4; --fixed-b:#9aa5b1;
  --navy:#22324a; --acc:#c8432f; --acc-bg:#fdf1ee; --grn:#24745a; --grn-bg:#ecf6f1;
}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:%(W)dpx;height:%(H)dpx;background:#fff}
body{font-family:%(font)s;color:var(--ink);position:relative;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.box{position:absolute;border-radius:10px;border:1.6px solid var(--navy);background:#fff;padding:10px 13px}
.box h4{font-size:16.5px;font-weight:700;letter-spacing:-0.2px;margin-bottom:6px;white-space:nowrap}
.num{display:inline-block;width:23px;height:23px;border-radius:50%%;background:var(--navy);color:#fff;font-size:13.5px;font-weight:700;text-align:center;line-height:23px;margin-right:7px}
.tag{font-weight:600;font-size:12px;color:var(--sub);margin-left:7px}
p,li{font-size:13.6px;line-height:1.45;color:#2d3946}
*{word-break:%(wb)s}
.k{color:var(--sub);font-size:12.6px}
.fixedbox{background:var(--fixed);border-color:var(--fixed-b)}
.accbox{border-color:var(--acc);border-width:2px}
.accbox .num{background:var(--acc)}
.grnbox{border-color:var(--grn);background:var(--grn-bg)}
.grnbox .num{background:var(--grn)}
.card{border:1px solid #d5dae0;border-radius:8px;background:#fff;padding:7px 9px;margin-top:7px}
.card .it{font-size:14px;font-weight:700}
.fact{font-size:12.8px;line-height:1.4;color:#2d3946;background:#f6f7f8;border-radius:5px;padding:4px 7px;margin:5px 0 4px}
.fact b{color:var(--sub);margin-right:5px}
.ver{display:flex;gap:8px;align-items:flex-start;padding:5px 0;border-top:1px dashed #dfe3e8}
.avatar{flex:0 0 34px;width:34px;height:34px;border-radius:50%%;overflow:hidden;background:#f1ede6;box-shadow:0 0 0 1.3px var(--line);position:relative}
.avatar img{position:relative}
.ver .who{font-size:13.2px;font-weight:700}
.ver .how{font-size:12.4px;color:var(--sub);margin-left:4px}
.ver .tx{font-size:12.6px;line-height:1.38;color:#23303c;margin-top:1px}
.g{font-size:11.4px;font-weight:700;border-radius:3px;padding:0 5px;margin-left:5px}
.g-s{background:#e3eefa;color:#2b5d94}.g-j{background:#fbe7e2;color:#a3301c}
.row{display:flex;gap:9px;padding:5px 0;border-top:1px dashed #dfe3e8}
.row:first-of-type{border-top:none}
.row .l{flex:0 0 %(lw)dpx;font-size:12.6px;font-weight:700;color:var(--navy);padding-top:1px}
.cond{display:flex;gap:8px;padding:4px 0;align-items:flex-start}
.chip{flex:0 0 auto;min-width:26px;text-align:center;font-size:12.2px;font-weight:700;color:#fff;background:var(--acc);border-radius:4px;padding:1px 6px;margin-top:1px}
.chip.a{background:#8c96a1}
.prompt{border:1px solid #d5dae0;border-radius:8px;padding:6px 9px;background:#fff}
.prompt .fx{font-size:12.4px;color:var(--sub);background:var(--fixed);border-radius:5px;padding:3px 7px}
.prompt .rc{margin-top:6px;border:1.8px solid var(--acc);background:var(--acc-bg);border-radius:6px;padding:5px 8px}
.prompt .rc b{font-size:13.2px;color:#8f2412}
.prompt .rc .ln{font-size:12.4px;color:#23303c;margin:2px 0 5px}
.pills{display:flex;gap:6px}
.pills span{flex:1;text-align:center;font-size:12.2px;font-weight:700;color:#8f2412;background:#fff;border:1px solid #e9b6ab;border-radius:5px;padding:2px 0}
.out{margin-top:7px;font-size:13.4px;font-weight:700;text-align:center;color:var(--navy)}
.out small{display:block;font-weight:500;color:var(--sub);font-size:12px}
.spread{position:absolute;font-size:13px;font-weight:600;color:#8f2412;text-align:center}
.legend{position:absolute;display:flex;gap:22px;font-size:12.6px;color:#3b4652;align-items:center}
.legend i{display:inline-block;width:22px;height:13px;border-radius:3px;margin-right:6px;vertical-align:-2px;border:1.4px solid}
.legend .fixed{background:var(--fixed);border-color:var(--fixed-b)}
.legend .acc{background:var(--acc-bg);border-color:var(--acc)}
.legend .grn{background:var(--grn-bg);border-color:var(--grn)}
svg{position:absolute;left:0;top:0;overflow:visible}
"""


def build(lang):
    t = T[lang]
    lw = 44 if lang == "ko" else 58
    H, H1, H2, H4 = GEOM[lang]
    css = CSS % {"W": W, "H": H, "font": t["font"], "lw": lw, "wb": "keep-all" if lang == "ko" else "normal"}

    vers = []
    for key, who, how, tag, cls, tx in t["v"]:
        g = f'<span class="g {cls}">{tag}</span>' if tag else ""
        body = f'<div class="tx">{tx}</div>' if tx else ""
        dim = "" if tx else ' style="opacity:.55"'
        vers.append(
            f'<div class="ver"{dim}><div class="avatar"><img src="assets/cast_{key}.png" style="{CROP[key]}"></div>'
            f'<div><span class="who">{who}</span><span class="how">{how}</span>{g}{body}</div></div>'
        )
    conds = "".join(
        f'<div class="cond"><span class="chip{" a" if c == "A" else ""}">{c}</span><p>{d}</p></div>' for c, d in t["conds"]
    )
    pills = "".join(f"<span>{x}</span>" for x in t["p_items"])
    legend = "".join(f'<span><i class="{c}"></i>{x}</span>' for c, x in t["legend"])

    # 좌표
    X1, W1 = 18, 348
    X2, W2 = 398, 312
    X3, W3 = 742, 340
    TOP = 16
    Y3 = TOP + H2 + 22
    H3 = TOP + H1 - Y3
    Y5 = TOP + H4 + 22
    BOT = TOP + H1

    html = f"""<!doctype html>
<html lang="{t['lang']}"><head><meta charset="utf-8">
<title>{t['title']}</title>
<style>{css}</style></head><body>

<div class="box fixedbox" style="left:{X1}px;top:{TOP}px;width:{W1}px;height:{H1}px">
  <h4><span class="num">1</span>{t['c1']}<span class="tag">{t['c1_tag']}</span></h4>
  <p>{t['c1_lead']}</p>
  <div class="card">
    <div class="it">{t['item']}</div>
    <div class="fact"><b>{t['fact_l']}</b>{t['fact']}</div>
    {''.join(vers)}
  </div>
  <p class="k" style="margin-top:8px;line-height:1.5">{t['c1_foot']}</p>
</div>

<div class="box" style="left:{X2}px;top:{TOP}px;width:{W2}px;height:{H2}px">
  <h4><span class="num">2</span>{t['c2']}<span class="tag">{t['c2_tag']}</span></h4>
  <div class="row"><div class="l">{t['q_l']}</div><p>{t['q']}</p></div>
  <div class="row"><div class="l">{t['idx_l']}</div><p>{t['idx']}</p></div>
  <div class="row"><div class="l">{t['bm_l']}</div><p>{t['bm']}</p></div>
</div>

<div class="box accbox" style="left:{X2}px;top:{Y3}px;width:{W2}px;height:{H3}px">
  <h4><span class="num">3</span>{t['c3']}<span class="tag">{t['c3_tag']}</span></h4>
  {conds}
</div>

<div class="box" style="left:{X3}px;top:{TOP}px;width:{W3}px;height:{H4}px">
  <h4><span class="num">4</span>{t['c4']}<span class="tag">{t['c4_tag']}</span></h4>
  <div class="prompt">
    <div class="fx">{t['p_fixed']}</div>
    <div class="rc"><b>{t['p_recall']}</b><div class="ln">{t['p_line']}</div><div class="pills">{pills}</div></div>
  </div>
  <div class="out">↓<br>{t['out']}</div>
</div>

<div class="box grnbox" style="left:{X3}px;top:{Y5}px;width:{W3}px;height:{BOT - Y5}px">
  <h4><span class="num">5</span>{t['c5']}<span class="tag">{t['c5_tag']}</span></h4>
  <p>{t['log1']}</p>
  <p style="margin-top:5px">{t['log2']}</p>
  <p style="margin-top:5px">{t['log3']}</p>
</div>

<svg width="{W}" height="{H}">
  <defs>
    <marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#22324a"/></marker>
    <marker id="ahr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#c8432f"/></marker>
  </defs>
  <!-- ① → ② -->
  <path d="M{X1 + W1 + 2},{TOP + 62} L{X2 - 4},{TOP + 62}" stroke="#22324a" stroke-width="2" fill="none" marker-end="url(#ah)"/>
  <!-- ② → ③ -->
  <path d="M{X2 + W2 / 2},{TOP + H2 + 1} L{X2 + W2 / 2},{Y3 - 4}" stroke="#22324a" stroke-width="2" fill="none" marker-end="url(#ah)"/>
  <!-- ③ → ④ -->
  <path d="M{X2 + W2 + 2},{Y3 + 44} C{X2 + W2 + 20},{Y3 + 44} {X3 - 22},{TOP + 118} {X3 - 4},{TOP + 118}" stroke="#c8432f" stroke-width="2.2" fill="none" marker-end="url(#ahr)"/>
  <!-- ④ → ⑤ -->
  <path d="M{X3 + W3 / 2},{TOP + H4 + 1} L{X3 + W3 / 2},{Y5 - 4}" stroke="#22324a" stroke-width="2" fill="none" marker-end="url(#ah)"/>
  <!-- ⑤ → ② (전파) -->
  <path d="M{X3 + W3 / 2},{BOT + 2} L{X3 + W3 / 2},{BOT + 22} L{X2 - 22},{BOT + 22} L{X2 - 22},{TOP + 118} L{X2 - 4},{TOP + 118}" stroke="#c8432f" stroke-width="2" stroke-dasharray="6 4" fill="none" marker-end="url(#ahr)"/>
</svg>
<div class="spread" style="left:{X2 - 10}px;top:{BOT + 30}px;width:{X3 + W3 / 2 - X2 + 20}px">{t['spread']}</div>
<div class="legend" style="left:{X1 + 4}px;top:{BOT + 32}px">{legend}</div>
</body></html>
"""
    out = os.path.join(HERE, t["file"])
    open(out, "w", encoding="utf-8").write(html)
    print("wrote", out)


if __name__ == "__main__":
    for lang in ("ko", "en"):
        build(lang)
