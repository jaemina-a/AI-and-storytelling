#!/usr/bin/env python3
"""
조건 B(열린 뼈대, 인물 지식 있음) 역할극 실행기.

설정의 단일 원본은 docs/05_experiment_setup.md 이다.
이 스크립트는 그 문서에서 인물 설명, 아는 것, 지난 이야기, 첫 장면, 프롬프트, 자료집을 읽어 쓴다.

사용:
  python3 experiment/run.py build                 # 문서에서 설정을 뽑아 experiment/config/ 에 저장
  python3 experiment/run.py run B-01 [B-02 ...]   # 이야기 생성
  python3 experiment/run.py check                 # 시험 실행 점검표(이름 누출, 형식, 사용량)
"""
import copy
import glob
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
from collections import Counter
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = os.path.join(ROOT, "docs", "05_experiment_setup.md")
EXP = os.path.join(ROOT, "experiment")
CONFIG = os.path.join(EXP, "config")
RUNS = os.path.join(EXP, "runs", os.environ.get("RUN_SET", "pilot_B"))

ACTOR_MODEL = "claude-sonnet-5-5"
DIRECTOR_MODEL = os.environ.get("DIRECTOR_MODEL", "claude-opus-5-5")  # H-f 시험 때만 바꾼다
N_SCENES = int(os.environ.get("SCENES", "8"))                # 6.32 (H-ap): 장면 수를 늘림
ARC = os.environ.get("ARC", "0") == "1"                      # 6.32 (H-ap): 끝까지 내다보고 맺기
PREFIX = os.environ.get("PREFIX", "")                        # 6.32: 기존 편의 log.json — 앞 장면을 그대로 두고 이어 쓴다
PREFIX_N = int(os.environ.get("PREFIX_N", "0"))
TRACE = os.environ.get("TRACE", "0") == "1"                  # 6.33: 장면마다 자료 사용을 따로 기록
PROPAGATE = os.environ.get("PROPAGATE", "0") == "1"          # 6.33 (H-aq): 말로 전한 지식이 듣는 인물에게 퍼짐
if PROPAGATE:
    TRACE = True
PACE = os.environ.get("PACE", "0") == "1"                    # 6.35: 장면마다 이야기 속 달의 범위를 안내하고 검사
PACE_SLACK = 3                                               # 기대 달의 앞뒤 석 달 (PACE는 EVENTCHECK의 month·year를 쓴다)
KOR_NUM = {8: "여덟", 10: "열", 12: "열두", 15: "열다섯", 16: "열여섯"}
TOP_K = 3
CAST = ["강치수", "연화", "서지헌", "소옥"]
BASE_CAST = list(CAST)
MOTHER_ACTOR = os.environ.get("MOTHER_ACTOR", "0") == "1"   # 6.29 (H-am): 대부인을 다섯째 배우로
if MOTHER_ACTOR:
    CAST = CAST + ["대부인"]
# v3: 조건 A(지식 없음) / B(관련도 검색) / C(결을 보는 검색). WANT=1이면 배우에게 '원하는 것' 칸을 켠다.
CONDITION = os.environ.get("CONDITION", "B")
WANT = os.environ.get("WANT", "0") == "1"
NO_OVERSIGHT = os.environ.get("NO_OVERSIGHT", "0") == "1"   # 6.8 (H-h)
PLACES = os.environ.get("PLACES", "0") == "1"               # 6.9 (H-e)
REVERSAL = os.environ.get("REVERSAL", "0") == "1"           # 6.10 (H-k)
NEWKB = os.environ.get("NEWKB", "0") == "1"                 # 6.11 (H-j)
JINYEON = os.environ.get("JINYEON", "rumor")                 # rumor(6.11) / dated(6.12)
ONSTAGE = os.environ.get("ONSTAGE", "0") == "1"             # 6.13 (H-s)
VILLAIN_MODEL = os.environ.get("VILLAIN_MODEL", "")          # 6.14 (H-v)
NOSURVEIL = os.environ.get("NOSURVEIL", "0") == "1"         # 6.15 (H-w)
ENDING = os.environ.get("ENDING", "0") == "1"               # 6.16 (H-x)
NOFACE = os.environ.get("NOFACE", "0") == "1"               # 6.17 (H-y)
NOBRAKE = os.environ.get("NOBRAKE", "0") == "1"             # 6.18 (H-z)
AGENDA = os.environ.get("AGENDA", "0") == "1"               # 6.19 (H-aa)
TWIST = os.environ.get("TWIST", "0") == "1"                 # 6.20 (H-ab)
EXITS = os.environ.get("EXITS", "0") == "1"                 # 6.21 (H-ac)
DEMAND = os.environ.get("DEMAND", "0") == "1"               # 6.22 (H-ad)
CARDS = os.environ.get("CARDS", "0") == "1"                 # 6.23 (H-ae)
FINAL = os.environ.get("FINAL", "0") == "1"                 # 6.24 (H-af)
EVENTSTAGE = os.environ.get("EVENTSTAGE", "0") == "1"       # 6.26 (H-ah)
LATE = os.environ.get("LATE", "0") == "1"                   # 6.26 (H-ai)
EVENTCHECK = os.environ.get("EVENTCHECK", "0") == "1"       # 6.27 (H-aj)
VILLAINEND = os.environ.get("VILLAINEND", "0") == "1"       # 6.27 (H-ak)
EVENT_MONTH = {"dated": 7, "hyanghoe": 11, "hyanghoe_early": 6, "hyanghoe_autumn": 9, "mother": 8}.get(JINYEON) if NEWKB else None
SIKNYEON = os.environ.get("SIKNYEON", "0") == "1"           # 6.28 (H-al)
FINALPLACE = os.environ.get("FINALPLACE", "0") == "1"       # 6.30 (H-an)
MOTHER_V2 = os.environ.get("MOTHER_V2", "0") == "1"         # 6.31 (H-ao)
PASSIVE_EXTRAS = "이들은 주요 인물의 지시나 관례에 따라 움직이며, 스스로 이야기를 바꾸는 큰 선택을 하지 않습니다."
assert CONDITION in ("A", "B", "C"), CONDITION
GRAINS = ("제동", "시한", "수단")
PROMPT_VERSION = "v3.1"


# ---------------------------------------------------------------- 문서 파싱

def section(text, header):
    """'## 3.' 같은 머리말부터 같은 수준의 다음 머리말 전까지."""
    level = header.split()[0]
    start = text.index(header)
    nxt = re.search(r"^" + re.escape(level) + r" ", text[start + len(header):], re.M)
    end = start + len(header) + nxt.start() if nxt else len(text)
    return text[start:end]


def first_code_block(s):
    return re.search(r"```\n(.*?)```", s, re.S).group(1).rstrip("\n")


def build_config():
    text = open(DOC, encoding="utf-8").read()

    # 인물 설명
    s3 = section(text, "## 3.")
    desc = {m.group(1): m.group(2).strip()
            for m in re.finditer(r"\*\*(강치수|연화|서지헌|소옥)\*\* \(원작: [^)]+\)\n> (.+)", s3)}
    knows = {m.group(1): m.group(2).strip()
             for m in re.finditer(r"^\| (강치수|연화|서지헌|소옥) \| (.+?) \|$", s3, re.M)}

    # 지난 이야기
    s2 = section(text, "## 2.")
    backstory = re.search(r"^> (.+)$", s2, re.M).group(1).strip()

    # 첫 장면
    s4 = section(text, "## 4.")
    def fs(key):
        return re.search(r"^> \*\*" + key + r":\*\* (.+)$", s4, re.M).group(1).strip()
    first = {"time": fs("때"), "place": fs("곳"),
             "cast": [c.strip() for c in fs("등장").rstrip(".").split(",")],
             "situation": fs("상황")}

    # 프롬프트
    s6 = section(text, "## 6.")
    prompts = {
        "actor_system": first_code_block(section(s6, "### 6.1")),
        "actor_turn": first_code_block(section(s6, "### 6.2")),
        "director_system": first_code_block(section(s6, "### 6.3")),
        "director_open": first_code_block(section(s6, "### 6.5")),
        "director_close": first_code_block(section(s6, "### 6.6")),
    }

    # 자료집: 인물별 서술
    s8 = section(text, "## 8.")
    items = []
    for m in re.finditer(r"^#### ([PJSKFM]\d+)\. (.+)$", s8, re.M):
        iid, title = m.group(1), m.group(2).strip()
        body_start = m.end()
        nxt = re.search(r"^#{3,4} ", s8[body_start:], re.M)
        body = s8[body_start: body_start + nxt.start() if nxt else len(s8)]
        for b in re.finditer(r"^  - (강치수|연화|서지헌|소옥)( ※\(임명 뒤에만\))?: (.+)$", body, re.M):
            items.append({"id": iid, "title": title, "who": b.group(1),
                          "locked": bool(b.group(2)), "text": b.group(3).strip()})
    world = [{"id": m.group(1), "title": m.group(2).strip(), "text": m.group(3).strip(), "who": "무대감독",
              "locked": False}
             for m in re.finditer(r"^\| (W\d) ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|$", s8, re.M)]
    calendar = next(w for w in world if w["id"] == "W8")   # v3: 늘 함께 주는 관아의 한 해
    world = [w for w in world if w["id"] != "W8"]

    # 지식의 결 (8.10)
    grain = {}
    for m in re.finditer(r"^\| ([PJSKFM]\d) \|(.+)\|$", section(s8, "### 8.10"), re.M):
        cells = [c.strip() for c in m.group(2).split("|")]
        for who, g in zip(BASE_CAST, cells):
            if g:
                assert g in GRAINS, (m.group(1), g)
                grain[f"{m.group(1)}|{who}"] = g
    for it in items:
        it["grain"] = grain.get(f"{it['id']}|{it['who']}")
        assert it["grain"], f"결이 없는 서술: {it['id']} {it['who']}"
    prompts["want_line"] = first_code_block(section(s6, "### 6.7"))
    prompts["oversight_sentence"] = first_code_block(section(s6, "### 6.8"))
    prompts["places_rule"] = first_code_block(section(s6, "### 6.9"))
    prompts["reversal_rule"] = first_code_block(section(s6, "### 6.10"))
    prompts["jinyeon"] = first_code_block(section(s6, "### 6.11"))
    prompts["jinyeon_dated"] = first_code_block(section(s6, "### 6.12"))
    prompts["onstage_rule"] = first_code_block(section(s6, "### 6.13"))
    s615 = section(s6, "### 6.15")
    blocks = re.findall(r"```\n(.*?)```", s615, re.S)
    prompts["nosurveil_items"] = blocks[0].split()
    prompts["nosurveil_w8"] = blocks[1].strip()
    prompts["ending_rule"] = first_code_block(section(s6, "### 6.16"))
    prompts["face_sentence"] = first_code_block(section(s6, "### 6.17"))
    prompts["agenda_sentence"] = first_code_block(section(s6, "### 6.19"))
    prompts["twist_rule"] = first_code_block(section(s6, "### 6.20"))
    prompts["exits_rule"] = first_code_block(section(s6, "### 6.21"))
    prompts["demand_rule"] = first_code_block(section(s6, "### 6.22"))
    prompts["cards_rule"] = first_code_block(section(s6, "### 6.23"))
    prompts["final_rule"] = first_code_block(section(s6, "### 6.24"))
    ev = re.findall(r"```\n(.*?)```", section(s6, "### 6.25"), re.S)
    r626 = first_code_block(section(s6, "### 6.26")).split("\n")
    prompts["eventstage_rule"], prompts["late_rule"] = r626[0], r626[1]
    r627 = re.findall(r"```\n(.*?)```", section(s6, "### 6.27"), re.S)
    prompts["eventcheck_note"], prompts["villainend_note"] = r627[0].strip(), r627[1].strip()
    prompts["sik_old"], prompts["sik_new"] = first_code_block(section(s6, "### 6.28")).split("\n")
    prompts["finalplace_note"] = first_code_block(section(s6, "### 6.30"))
    arc = re.findall(r"```\n(.*?)```", section(s6, "### 6.32"), re.S)
    prompts["arc_rule"], prompts["arc_ending"], prompts["arc_final"] = [b.rstrip("\n") for b in arc[:3]]
    pace = re.findall(r"```\n(.*?)```", section(s6, "### 6.35"), re.S)
    prompts["pace_note"], prompts["pace_reask"] = [b.rstrip("\n") for b in pace[:2]]
    prop = re.findall(r"```\n(.*?)```", section(s6, "### 6.33"), re.S)
    prompts["leak_rule"], prompts["trace_system"] = [b.rstrip("\n") for b in prop[:2]]
    prompts["event_hyanghoe"], prompts["event_mother"] = ev[0].strip(), ev[1].strip()
    assert PASSIVE_EXTRAS in prompts["director_system"]
    assert prompts["face_sentence"] in desc["강치수"]
    assert prompts["oversight_sentence"] in knows["강치수"]

    cfg = {"description": desc, "knows": knows, "backstory": backstory, "first_scene": first,
           "prompts": prompts, "kb": items, "world": world, "calendar": calendar}
    m629 = re.findall(r"```\n(.*?)```", section(s6, "### 6.29"), re.S)
    desc["대부인"], knows["대부인"] = m629[0].strip(), m629[1].strip()
    if MOTHER_V2:
        desc["대부인"] = first_code_block(section(s6, "### 6.31"))
    assert set(BASE_CAST) <= set(desc) and set(BASE_CAST) <= set(knows), (desc.keys(), knows.keys())
    assert len(world) == 7, len(world)
    os.makedirs(CONFIG, exist_ok=True)
    path = os.path.join(CONFIG, "config.json")
    json.dump(cfg, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    per = Counter(i["who"] for i in items)
    print(f"config 저장: {path}")
    print(f"  인물별 서술 {len(items)}개 {dict(per)}, 잠금 {sum(i['locked'] for i in items)}개, 세계 {len(world)}개")
    return cfg


def load_config():
    path = os.path.join(CONFIG, "config.json")
    if not os.path.exists(path):
        return build_config()
    return json.load(open(path, encoding="utf-8"))


# ---------------------------------------------------------------- 검색 (BM25, 한글 2-gram)

def tokens(s):
    toks = []
    for w in re.findall(r"[가-힣A-Za-z0-9]+", s):
        toks.append(w)
        hangul = re.sub(r"[^가-힣]", "", w)
        toks += [hangul[i:i + 2] for i in range(len(hangul) - 1)]
    return toks


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.docs = docs
        self.tf = [Counter(tokens(d["title"] + " " + d["text"])) for d in docs]
        self.len = [sum(t.values()) for t in self.tf]
        self.avg = sum(self.len) / max(len(self.len), 1)
        df = Counter()
        for t in self.tf:
            df.update(t.keys())
        n = len(docs)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}
        self.k1, self.b = k1, b

    def scores(self, query):
        q = Counter(tokens(query))
        out = []
        for i, tf in enumerate(self.tf):
            s = 0.0
            for w in q:
                if w in tf:
                    f = tf[w]
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
            out.append(s)
        return out

    def search(self, query, k=TOP_K):
        scored = sorted(((s, i) for i, s in enumerate(self.scores(query)) if s > 0), reverse=True)
        return [(self.docs[i], round(s, 3)) for s, i in scored[:k]]

    def search_grain(self, query, shown, k=TOP_K):
        """조건 C: 점수를 (1 + 떠오른 횟수)의 제곱으로 나누고(새로움), 세 번째는 앞 둘에 없는 결에서 고른다."""
        adj = [(s / (1 + shown.get(d["id"], 0)) ** 2, i) for i, (s, d) in enumerate(zip(self.scores(query), self.docs))]
        top = [(s, i) for s, i in sorted(adj, reverse=True) if s > 0][:k - 1]
        have = {self.docs[i]["grain"] for _, i in top}
        rest = [(s + 0.5 / (1 + shown.get(self.docs[i]["id"], 0)) ** 2, i) for s, i in adj
                if i not in {j for _, j in top} and self.docs[i]["grain"] not in have]
        if not rest:  # 모자란 결이 없으면 다음 순위
            rest = [(s, i) for s, i in adj if i not in {j for _, j in top}]
        if rest:
            top.append(max(rest))
        return [(self.docs[i], round(s, 3)) for s, i in top]


# ---------------------------------------------------------------- CLI 호출

def claude_bin():
    if os.environ.get("CLAUDE_BIN"):
        return os.environ["CLAUDE_BIN"]
    cands = sorted(glob.glob(os.path.expanduser(
        "~/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude")))
    if not cands:
        sys.exit("claude 실행 파일을 찾지 못했습니다. CLAUDE_BIN 환경변수로 지정하세요.")
    return cands[-1]


SCHEMAS = {
    "actor": {"type": "object", "additionalProperties": False,
              "properties": {"speech": {"type": "string"}, "action": {"type": "string"},
                             "inner": {"type": "string"}},
              "required": ["speech", "action", "inner"]},
    "open": {"type": "object", "additionalProperties": False,
             "properties": {"time": {"type": "string"}, "place": {"type": "string"},
                            "cast": {"type": "array", "items": {"type": "string", "enum": CAST},
                                     "minItems": 1, "maxItems": 3},
                            "situation": {"type": "string"}},
             "required": ["time", "place", "cast", "situation"]},
    "close": {"type": "object", "additionalProperties": False,
              "properties": {"result": {"type": "string"}, "elapsed": {"type": "string"},
                             "status_changes": {"type": "array", "items": {"type": "string"}},
                             "open_threads": {"type": "array", "items": {
                                 "type": "object", "additionalProperties": False,
                                 "properties": {"what": {"type": "string"}, "since": {"type": "integer"}},
                                 "required": ["what", "since"]}}},
              "required": ["result", "elapsed", "status_changes", "open_threads"]},
}
# '원하는 것' 칸을 켠 배우: want를 맨 앞에 / 혼자 장면을 이미 쓴 뒤의 장면 열기: 최소 2명
SCHEMAS["trace"] = {"type": "object", "additionalProperties": False,
                    "properties": {"uses": {"type": "array", "items": {
                        "type": "object", "additionalProperties": False,
                        "properties": {"who": {"type": "string", "enum": CAST}, "id": {"type": "string"},
                                       "where": {"type": "string", "enum": ["말", "행동", "속마음"]},
                                       "stance": {"type": "string", "enum": ["따름", "거스름", "전용"]},
                                       "fact": {"type": "string"}},
                        "required": ["who", "id", "where", "stance", "fact"]}}},
                    "required": ["uses"]}
SCHEMAS["actor_want"] = {**SCHEMAS["actor"], "properties": {"want": {"type": "string"}, **SCHEMAS["actor"]["properties"]},
                         "required": ["want"] + SCHEMAS["actor"]["required"]}
if EVENTCHECK:  # 6.27: 장면의 달과 해를 숫자로도 받는다
    SCHEMAS["open"]["properties"].update(month={"type": "integer", "minimum": 1, "maximum": 12},
                                         year={"type": "integer", "minimum": 1, "maximum": 2})
    SCHEMAS["open"]["required"] = SCHEMAS["open"]["required"] + ["month", "year"]
SCHEMAS["open2"] = copy.deepcopy(SCHEMAS["open"])
SCHEMAS["open4"] = copy.deepcopy(SCHEMAS["open"])
SCHEMAS["open4"]["properties"]["cast"].update(minItems=2, maxItems=4)
SCHEMAS["open2"]["properties"]["cast"]["minItems"] = 2


def call(model, system, message, schema, sandbox, log, tag):
    cmd = [claude_bin(), "-p", "--model", model, "--system-prompt", system,
           "--setting-sources", "", "--tools", "", "--strict-mcp-config",
           "--no-session-persistence", "--output-format", "json",
           "--json-schema", json.dumps(SCHEMAS[schema], ensure_ascii=False), message]
    for attempt in range(1, 4):
        t0 = time.time()
        p = subprocess.run(cmd, cwd=sandbox, capture_output=True, text=True, timeout=900)
        rec = {"tag": tag, "model": model, "schema": schema, "attempt": attempt,
               "system": system, "message": message, "seconds": round(time.time() - t0, 1)}
        try:
            d = json.loads(p.stdout)
            out = d.get("structured_output")
            if out is None:
                out = json.loads(d.get("result", ""))
            if schema.startswith("open"):
                out["cast"] = [c for c in dict.fromkeys(out["cast"]) if c in CAST][:4 if schema == "open4" else 3]
                assert len(out["cast"]) >= (2 if schema == "open2" else 1)
            rec.update(output=copy.deepcopy(out), usage={k: v for k, v in d.get("modelUsage", {}).items()},
                       is_error=d.get("is_error"))
            log["calls"].append(rec)
            return out
        except Exception as e:  # 형식 오류 → 재시도
            rec.update(error=f"{type(e).__name__}: {e}", stdout=p.stdout[-2000:], stderr=p.stderr[-2000:])
            log["calls"].append(rec)
            log["format_errors"] += 1
            time.sleep(3)
    raise RuntimeError(f"{tag}: 3회 실패")


# ---------------------------------------------------------------- 렌더링

def unquote(x):
    return x.strip().strip('"“”').strip()


def fmt_turns(turns, viewer):
    lines = []
    for t in turns:
        t = {**t, "speech": unquote(t["speech"])}
        s = f"{t['who']} — 말: \"{t['speech']}\" / 행동: {t['action']}" if t["speech"] else \
            f"{t['who']} — (말 없음) / 행동: {t['action']}"
        if viewer == t["who"]:
            s += f" / (나의 속마음: {t['inner']})"
        lines.append(s)
    return "\n".join(lines)


def scene_header(sc):
    return f"때: {sc['time']} / 곳: {sc['place']} / 등장: {', '.join(sc['cast'])}\n{sc['situation']}"


def actor_history(story, who):
    parts = []
    for i, sc in enumerate(story["scenes"], 1):
        if who in sc["cast"] and "result" in sc:
            parts.append(f"(장면 {i})\n{scene_header(sc)}\n{fmt_turns(sc['turns'], who)}\n결과: {sc['result']}")
    return "\n\n".join(parts) if parts else "없음"


def director_history(story):
    parts = []
    for i, sc in enumerate(story["scenes"], 1):
        if "result" in sc:
            parts.append(f"(장면 {i}) {scene_header(sc)}\n결과: {sc['result']} (흐른 시간: {sc['elapsed']})")
    return "\n\n".join(parts) if parts else "없음"


def render_numbered(docs):
    return "\n".join(f"{i}. {d['text']}" for i, d in enumerate(docs, 1))


def actor_message(cfg, story, sc, who, docs):
    m = cfg["prompts"]["actor_turn"]
    m = m.replace("{지난 이야기}", cfg["backstory"])
    m = m.replace('{자기가 나온 이전 장면의 기록. 없으면 "없음"}', actor_history(story, who))
    m = m.replace("{때}", sc["time"]).replace("{곳}", sc["place"]).replace("{등장인물}", ", ".join(sc["cast"]))
    m = m.replace("{상황}", sc["situation"])
    m = m.replace('{이번 장면의 말과 행동. 첫 차례면 "아직 없음"}', fmt_turns(sc["turns"], who) or "아직 없음")
    if CONDITION == "A":  # 지식 없음: '떠올릴 수 있는 것' 칸을 통째로 뺀다
        m, k = re.subn(r"\[떠올릴 수 있는 것\]\n.*?3\. \{인물별 서술\}\n\n", "", m, flags=re.S)
        assert k == 1
    else:
        block = re.search(r"1\. \{인물별 서술\}\n2\. \{인물별 서술\}\n3\. \{인물별 서술\}", m).group(0)
        m = m.replace(block, render_numbered(docs) if docs else "(특별히 떠오르는 것이 없다)")
    m = m.replace("{인물 이름}", who)
    return m


def actor_system(cfg, who):
    s = cfg["prompts"]["actor_system"]
    if CONDITION == "A":  # 지식 없음: '아는 것'도 뺀다
        s, k = re.subn(r"\n\n\[당신이 아는 것\]\n\{아는 것\}", "", s)
        assert k == 1
    if WANT:
        s, k = re.subn(r"(?m)^(  speech:)", cfg["prompts"]["want_line"] + "\n" + r"\1", s, count=1)
        assert k == 1
    knows = cfg["knows"][who]
    if (NO_OVERSIGHT or NOSURVEIL) and who == "강치수":
        knows = knows.replace(" " + cfg["prompts"]["oversight_sentence"], "").replace(cfg["prompts"]["oversight_sentence"], "")
        assert "암행어사" not in knows
    desc = cfg["description"][who]
    if NOFACE and who == "강치수":
        desc = desc.replace(" " + cfg["prompts"]["face_sentence"], "").replace(cfg["prompts"]["face_sentence"], "")
        assert "체면" not in desc
    return s.replace("{인물 설명}", f"이름: {who}\n{desc}").replace("{아는 것}", knows)


def director_system(cfg):
    s = cfg["prompts"]["director_system"]
    if MOTHER_ACTOR:
        s = s.replace("강치수, 연화, 서지헌, 소옥 가운데", "강치수, 연화, 서지헌, 소옥, 대부인 가운데")
        s += "\n- 대부인은 강치수의 어머니로, 팔월 보름에 도성에서 내려와 내아에 머뭅니다. 그 전의 장면에는 대부인을 세우지 마세요."
    if PLACES:
        s += "\n" + cfg["prompts"]["places_rule"]
    if REVERSAL:
        s += "\n" + cfg["prompts"]["reversal_rule"]
    if ONSTAGE:
        s += "\n" + cfg["prompts"]["onstage_rule"]
    if ENDING:
        s += "\n" + cfg["prompts"]["ending_rule"]
    if AGENDA:
        s = s.replace(PASSIVE_EXTRAS, cfg["prompts"]["agenda_sentence"])
    if TWIST:
        s += "\n" + cfg["prompts"]["twist_rule"]
    if EXITS:
        s += "\n" + cfg["prompts"]["exits_rule"]
    if DEMAND:
        s += "\n" + cfg["prompts"]["demand_rule"]
    if CARDS:
        s += "\n" + cfg["prompts"]["cards_rule"]
    if EVENTSTAGE:
        s += "\n" + cfg["prompts"]["eventstage_rule"]
    if LATE:
        s += "\n" + cfg["prompts"]["late_rule"]
    if PROPAGATE:
        s += "\n" + cfg["prompts"]["leak_rule"]
    if N_SCENES != 8:
        s = scale_rules(s)
    if ARC:
        if ENDING:
            s = s.replace(cfg["prompts"]["ending_rule"], cfg["prompts"]["arc_ending"])
        s += "\n" + cfg["prompts"]["arc_rule"].replace("{장면 수}", KOR_NUM[N_SCENES])
    return s


def at(k):
    """8장면 기준의 장면 번호 k를 N_SCENES 기준으로 비례해 옮긴다."""
    return max(1, round(k * N_SCENES / 8 - 0.01))


def scale_rules(s):
    """8장면을 전제로 박힌 숫자를 장면 수에 맞춘다(6.32). 바뀌어야 할 문구가 없으면 멈춘다."""
    pairs = [("여덟 장면 내내", f"{KOR_NUM[N_SCENES]} 장면 내내"), ("늦어도 장면 5까지", f"늦어도 장면 {at(5)}까지"),
             ("뒤로 갈수록(장면 6부터)", f"뒤로 갈수록(장면 {at(6)}부터)"), ("늦어도 장면 4 안에", f"늦어도 장면 {at(4)} 안에"),
             ("늦어도 장면 7까지", f"늦어도 장면 {at(7)}까지"), ("장면 7 이후가", f"장면 {at(6.5)} 이후가"),
             ("이야기는 모두 여덟 장면이고, 삼월에 시작해 이듬해 봄까지 약 1년에 걸쳐 흐릅니다. 장면 사이의 시간을 고르게 나누어, 마지막 장면이 첫 장면으로부터 약 1년 뒤가 되게 하세요.",
              f"이야기는 모두 {KOR_NUM[N_SCENES]} 장면이고, 삼월에 시작해 이듬해 가을까지 약 1년 반에 걸쳐 흐릅니다. 장면 사이의 시간을 고르게 나누어, 마지막 장면이 첫 장면으로부터 약 1년 반 뒤가 되게 하세요.")]
    for a, b in pairs:
        if a in s:
            s = s.replace(a, b)
    assert "여덟 장면" not in s, "8장면 문구가 남음"
    return s


def world_block(cfg, world_docs):
    jy = cfg["prompts"][{"dated": "jinyeon_dated", "hyanghoe": "event_hyanghoe", "mother": "event_mother"}.get(JINYEON, "jinyeon")]
    if JINYEON == "hyanghoe_autumn":
        jy = cfg["prompts"]["event_hyanghoe"].replace("동짓달 초하루", "구월 보름")
        assert "구월 보름" in jy
    if JINYEON == "hyanghoe_early":
        jy = cfg["prompts"]["event_hyanghoe"].replace("동짓달 초하루", "유월 보름")
        assert "유월 보름" in jy
    cal = cfg["calendar"]["text"] + (" " + jy if NEWKB and JINYEON != "none" else "")
    if SIKNYEON:
        assert cfg["prompts"]["sik_old"] in cal
        cal = cal.replace(cfg["prompts"]["sik_old"], cfg["prompts"]["sik_new"])
    if NOSURVEIL:
        assert cfg["prompts"]["nosurveil_w8"] in cal
        cal = cal.replace(cfg["prompts"]["nosurveil_w8"] + " ", "")
    return f"관아의 한 해: {cal}\n" + render_numbered(world_docs)


def threads_text(story):
    last = next((sc for sc in reversed(story["scenes"]) if "open_threads" in sc), None)
    rows = [f"- {t['what']} (장면 {t['since']}부터)" for t in (last or {}).get("open_threads", [])]
    return "\n".join(rows) if rows else "없음"


def entry_note(story, n):
    seen = {c for sc in story["scenes"] for c in sc["cast"]}
    unseen = [c for c in CAST if c not in seen]
    if "대부인" in unseen and not mother_arrived(story):
        unseen.remove("대부인")
    notes = []
    if unseen:
        notes.append(f"아직 등장하지 않은 인물: {', '.join(unseen)}. 남은 장면 안에 반드시 한 번은 등장시키세요.")
    if solo_used(story):
        notes.append("한 사람만 나오는 장면은 이미 썼습니다. 이번 장면에는 둘 이상을 세우세요.")
    return ("\n".join(notes) + "\n") if notes else ""


def ym_index(sc):
    """이야기 첫해 정월을 1로 하는 달 번호."""
    return (sc.get("year", 1) - 1) * 12 + sc.get("month", 3)


def ym_text(i):
    i = int(round(i))
    return f"{'첫해' if i <= 12 else '이듬해'} {(i - 1) % 12 + 1}월"


def pace_expected(n):
    """6.35: 장면 n이 놓일 대략의 달. 첫 장면은 첫해 3월, 마지막 장면은 8장면이면 이듬해 3월, 그 밖에는 이듬해 9월."""
    end = 15 if N_SCENES == 8 else 21
    return 3 + (n - 1) * (end - 3) / (N_SCENES - 1)


def pace_window(story, n):
    prev = ym_index(story["scenes"][-1]) if story["scenes"] else 3
    lo = max(prev, math.floor(pace_expected(n) - PACE_SLACK))
    hi = max(lo, math.ceil(pace_expected(n) + PACE_SLACK))
    return lo, min(hi, 24)


def mother_arrived(story, sc=None):
    marks = [(s.get("year", 1), s.get("month", 3)) for s in story["scenes"]] + ([(sc["year"], sc["month"])] if sc else [])
    return any(m >= (1, 8) for m in marks)


def solo_used(story):
    return any(len(sc["cast"]) == 1 for sc in story["scenes"])


def director_open_message(cfg, story, n, world_docs):
    m = cfg["prompts"]["director_open"]
    return (m.replace("{지난 이야기}", cfg["backstory"]).replace("{지금까지의 장면}", director_history(story))
             .replace("{세계 자료}", world_block(cfg, world_docs)).replace("{장면 번호}", str(n))
             .replace("{흐른 시간}", elapsed_so_far(story)).replace("{남은 장면 수}", str(N_SCENES - n + 1))
             .replace("{걸려 있는 일}", threads_text(story)).replace("{등장 안내}\n", entry_note(story, n))
             .replace("강치수, 연화, 서지헌, 소옥 가운데", "강치수, 연화, 서지헌, 소옥, 대부인 가운데" if MOTHER_ACTOR else "강치수, 연화, 서지헌, 소옥 가운데")
             .replace("여덟 장면 가운데", f"{KOR_NUM[N_SCENES]} 장면 가운데"))


def elapsed_so_far(story):
    rows = [f"장면 {i}: {sc['elapsed']}" for i, sc in enumerate(story["scenes"], 1) if "elapsed" in sc]
    return "\n".join(rows) if rows else "없음"


def director_close_message(cfg, story, sc, n, world_docs):
    m = cfg["prompts"]["director_close"]
    last = ("이것이 마지막 장면입니다. 결과에 이어 이야기의 결말을 서술하세요. "
            "결과와 결말을 합쳐 열두 문장 이내로 씁니다." + (" " + cfg["prompts"]["final_rule"] if FINAL else "")
            + (" " + cfg["prompts"]["arc_final"] if ARC else "")) if n == N_SCENES else ""
    return (m.replace("{지난 이야기}", cfg["backstory"]).replace("{지금까지의 장면}", director_history(story))
             .replace("{세계 자료}", world_block(cfg, world_docs)).replace("{장면 번호}", str(n))
             .replace("{이번 장면}", scene_header(sc)).replace("{이번 장면의 말과 행동}", fmt_turns(sc["turns"], None))
             .replace("{걸려 있는 일}", threads_text({"scenes": story["scenes"][:-1]}))
             .replace("{마지막 장면 안내}", last).strip())


# ---------------------------------------------------------------- 한 편 생성

def run_story(run_id):
    cfg = load_config()
    out_dir = os.path.join(RUNS, run_id)
    os.makedirs(out_dir, exist_ok=True)
    sandbox = tempfile.mkdtemp(prefix="story4ai_")  # 프로젝트 밖 빈 폴더
    world_index = BM25(cfg["world"])
    unlocked = set()
    log = {"run_id": run_id, "condition": CONDITION, "want": WANT, "no_oversight": NO_OVERSIGHT, "places": PLACES, "reversal": REVERSAL, "newkb": NEWKB, "jinyeon": JINYEON, "onstage": ONSTAGE, "villain_model": VILLAIN_MODEL, "nosurveil": NOSURVEIL, "ending": ENDING, "noface": NOFACE, "nobrake": NOBRAKE, "agenda": AGENDA, "twist": TWIST, "exits": EXITS, "demand": DEMAND, "cards": CARDS, "final": FINAL, "eventstage": EVENTSTAGE, "late": LATE, "eventcheck": EVENTCHECK, "villainend": VILLAINEND, "siknyeon": SIKNYEON, "mother_actor": MOTHER_ACTOR, "finalplace": FINALPLACE, "mother_v2": MOTHER_V2, "prompt_version": PROMPT_VERSION,
           "started": datetime.now().isoformat(timespec="seconds"),
           "actor_model": ACTOR_MODEL, "director_model": DIRECTOR_MODEL, "calls": [], "retrievals": [],
           "unlocks": [], "format_errors": 0}
    assert not PACE or EVENTCHECK, "PACE는 EVENTCHECK=1과 함께 쓴다"
    log.update(n_scenes=N_SCENES, arc=ARC, prefix=PREFIX, prefix_n=PREFIX_N, trace=TRACE, propagate=PROPAGATE, pace=PACE)
    story = {"scenes": []}
    shown = {who: Counter() for who in CAST}  # 조건 C: 인물마다 이미 떠오른 횟수
    if PREFIX:  # 기존 편의 장면 1~PREFIX_N을 그대로 두고 이어 쓴다
        src = json.load(open(PREFIX, encoding="utf-8"))
        assert src["condition"] == CONDITION, "이어 쓰는 편과 조건이 다름"
        story["scenes"] = copy.deepcopy(src["story"]["scenes"][:PREFIX_N])
        for psc in story["scenes"]:
            for who, hs in psc.get("recalled", {}).items():
                shown[who].update(h["id"] for h in hs)
        unlocked |= {u["who"] for u in src.get("unlocks", []) if u["scene"] <= PREFIX_N}

    heard = {who: [] for who in CAST}  # 6.33: 다른 인물의 말로 들어 새로 알게 된 것
    log["spread"], log["uses"] = [], []

    def index_for(who):
        docs = [d for d in cfg["kb"] if d["who"] == who and (not d["locked"] or who in unlocked)
                and (NEWKB or not d["id"].startswith("M"))
                and not (NOSURVEIL and who == "강치수" and d["id"] in cfg["prompts"]["nosurveil_items"])
                and not (NOBRAKE and who == "강치수" and d["grain"] == "제동")]
        return BM25(docs + heard[who])

    def trace_and_spread(sc, n):
        """6.33: 이 장면에서 인물이 떠올린 자료를 어디에 어떻게 썼는지 적고, 말로 꺼낸 것은 같은 자리의 인물에게 퍼뜨린다."""
        rec = sc.get("recalled", {})
        if not any(rec.values()):
            return
        docs_txt = "\n".join(f"[{who}] {h['id']}: {h['text']}" for who, hs in rec.items() for h in hs)
        turns_txt = "\n".join(f"{t['who']}({t['round']}) — 말: {unquote(t['speech']) or '(없음)'} / 행동: {t['action']} / 속마음: {t['inner']}"
                              for t in sc["turns"])
        msg = f"[인물별로 떠올릴 수 있었던 자료]\n{docs_txt}\n\n[이 장면의 말·행동·속마음]\n{turns_txt}"
        out = call(ACTOR_MODEL, cfg["prompts"]["trace_system"], msg, "trace", sandbox, log, f"S{n}-trace")
        valid = {(who, h["id"]): h for who, hs in rec.items() for h in hs}
        uses = [u for u in out["uses"] if (u["who"], u["id"]) in valid]
        sc["uses"] = uses
        log["uses"].append({"scene": n, "uses": uses, "dropped": len(out["uses"]) - len(uses)})
        if not PROPAGATE:
            return
        for u in uses:
            if u["where"] != "말" or not u["fact"].strip():
                continue
            src = valid[(u["who"], u["id"])]
            for listener in sc["cast"]:
                hid = f"{u['id'].split('@')[0]}@{u['who']}"
                if listener == u["who"] or any(d["id"] == hid for d in heard[listener]):
                    continue
                heard[listener].append({"id": hid, "who": listener, "title": f"{u['who']}에게서 들은 것", "grain": src.get("grain"),
                                        "locked": False, "text": f"{u['who']}에게서 들었다. {u['fact'].strip()}", "scene": n})
                log["spread"].append({"scene": n, "from": u["who"], "to": listener, "id": hid, "fact": u["fact"]})

    def save():
        log["story"] = story
        json.dump(log, open(os.path.join(out_dir, "log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(os.path.join(out_dir, "story.md"), "w", encoding="utf-8").write(render_story_md(run_id, story))

    for n in range(len(story["scenes"]) + 1, N_SCENES + 1):
        # ① 무대감독 검색 + ② 장면 열기
        if n == 1:
            sc = dict(cfg["first_scene"])
            if EVENTCHECK:
                sc.update(month=3, year=1)  # 첫 장면은 삼월
            wq = scene_header(sc)
        else:
            wq = story["scenes"][-1]["result"]
        world_docs = [d for d, s in world_index.search(wq)]
        log["retrievals"].append({"scene": n, "who": "무대감독", "query": wq,
                                  "hits": [{"id": d["id"], "score": s} for d, s in world_index.search(wq)]})
        if n > 1:
            om = director_open_message(cfg, story, n, world_docs)
            if EVENTCHECK:
                om += "\nmonth에는 이 장면의 달(1~12)을, year에는 이야기 첫해면 1, 이듬해면 2를 적으세요."
            schema = "open2" if solo_used(story) else "open"
            if PACE:
                lo, hi = pace_window(story, n)
                om += "\n" + cfg["prompts"]["pace_note"].replace("{무렵}", ym_text(pace_expected(n))) \
                    .replace("{이르면}", ym_text(lo)).replace("{늦으면}", ym_text(hi))
            if n == N_SCENES and FINALPLACE:
                om += "\n" + cfg["prompts"]["finalplace_note"]
            if n == N_SCENES and MOTHER_ACTOR and mother_arrived(story):
                schema = "open4"
                om += "\n마지막 장면에는 대부인도 등장해야 합니다. 이 장면에는 등장인물을 네 명까지 세울 수 있습니다."
            sc = call(DIRECTOR_MODEL, director_system(cfg), om, schema, sandbox, log, f"S{n}-open")
            notes = []
            if EVENTCHECK and EVENT_MONTH and n < N_SCENES:
                held = any(s.get("year") == 1 and s.get("month") == EVENT_MONTH for s in story["scenes"])
                if not held and (sc["year"], sc["month"]) > (1, EVENT_MONTH):
                    notes.append(cfg["prompts"]["eventcheck_note"].replace("{달}", str(EVENT_MONTH)))
            if VILLAINEND and n == N_SCENES and "강치수" not in sc["cast"]:
                notes.append(cfg["prompts"]["villainend_note"])
            if PACE and not (lo <= ym_index(sc) <= hi):
                notes.append(cfg["prompts"]["pace_reask"].replace("{고른 때}", ym_text(ym_index(sc)))
                             .replace("{이르면}", ym_text(lo)).replace("{늦으면}", ym_text(hi)))
            if schema == "open4" and "대부인" not in sc["cast"]:
                notes.append("마지막 장면에는 대부인도 등장해야 합니다.")
            if MOTHER_ACTOR and "대부인" in sc["cast"] and not mother_arrived(story, sc):
                sc["cast"] = [c for c in sc["cast"] if c != "대부인"] or ["연화"]
                log.setdefault("reasks", []).append({"scene": n, "removed": "대부인(팔월 전)"})
            if notes:
                log.setdefault("reasks", []).append({"scene": n, "notes": notes, "first": copy.deepcopy(sc)})
                sc = call(DIRECTOR_MODEL, director_system(cfg), om + "\n" + "\n".join(notes), schema,
                          sandbox, log, f"S{n}-open-reask")
                if VILLAINEND and n == N_SCENES and "강치수" not in sc["cast"]:
                    sc["cast"] = (["강치수"] + sc["cast"])[:3]
                    log["reasks"].append({"scene": n, "forced": "강치수"})
        sc["turns"], sc["recalled"] = [], {}
        story["scenes"].append(sc)

        # ③ 배우 검색 (조건 A는 하지 않음)
        q = scene_header(sc)
        docs_by = {who: [] for who in sc["cast"]}
        for who in sc["cast"] if CONDITION != "A" else []:
            idx = index_for(who)
            hits = idx.search_grain(q, shown[who]) if CONDITION == "C" else idx.search(q)
            docs_by[who] = [d for d, _ in hits]
            sc["recalled"][who] = [{"id": d["id"], "title": d["title"], "grain": d["grain"], "score": s, "text": d["text"]} for d, s in hits]
            shown[who].update(d["id"] for d, _ in hits)
            log["retrievals"].append({"scene": n, "who": who, "query": q, "hits": sc["recalled"][who]})

        # ④ 두 바퀴
        for rnd in (1, 2):
            for who in sc["cast"]:
                r = call(VILLAIN_MODEL if (VILLAIN_MODEL and who == "강치수") else ACTOR_MODEL, actor_system(cfg, who), actor_message(cfg, story, sc, who, docs_by[who]),
                         "actor_want" if WANT else "actor", sandbox, log, f"S{n}-R{rnd}-{who}")
                sc["turns"].append({"who": who, "round": rnd, **r})
                save()

        # ⑤ 장면 닫기
        c = call(DIRECTOR_MODEL, director_system(cfg),
                 director_close_message(cfg, story, sc, n, world_docs), "close", sandbox, log, f"S{n}-close")
        sc.update(result=c["result"], elapsed=c["elapsed"], status_changes=c["status_changes"],
                  open_threads=c["open_threads"])
        for ch in c["status_changes"]:
            if "서지헌" in ch and "암행어사" in ch and "서지헌" not in unlocked:
                unlocked.add("서지헌")
                log["unlocks"].append({"scene": n, "who": "서지헌", "trigger": ch})
        if TRACE and CONDITION != "A":
            trace_and_spread(sc, n)
        save()
        print(f"[{run_id}] 장면 {n} 완료: {', '.join(sc['cast'])} / {c['elapsed']}", flush=True)

    log["finished"] = datetime.now().isoformat(timespec="seconds")
    save()
    print(f"[{run_id}] 완료 → {out_dir}")


def render_story_md(run_id, story):
    label = {"A": "지식 없음", "B": "관련도 검색", "C": "결을 보는 검색"}[CONDITION]
    out = [f"# {run_id} · 조건 {CONDITION} ({label}){' · 원하는 것 칸' if WANT else ''} · 프롬프트 {PROMPT_VERSION}", "",
           f"배우 {ACTOR_MODEL}" + (f" (강치수는 {VILLAIN_MODEL})" if VILLAIN_MODEL else "") + f" · 무대감독 {DIRECTOR_MODEL}", ""]
    if PREFIX:
        out += [f"배우 메모: 장면 1~{PREFIX_N}은 {os.path.basename(os.path.dirname(PREFIX))}에서 그대로 가져왔고, 장면 {PREFIX_N + 1}부터 {N_SCENES}장면 규칙으로 이어 썼다.", ""]
    for i, sc in enumerate(story["scenes"], 1):
        out += [f"## 장면 {i}", "", f"**때** {sc['time']} · **곳** {sc['place']} · **등장** {', '.join(sc['cast'])}", "",
                f"> {sc['situation']}", ""]
        rec = sc.get("recalled", {})
        if rec:
            out.append("<details><summary>떠올릴 수 있는 것 (검색된 자료)</summary>\n")
            for who, hs in rec.items():
                out.append(f"- {who}: " + (", ".join(f"{h['id']} {h['title']}" + (f"[{h['grain']}]" if h.get("grain") else "")
                                                     for h in hs) or "없음"))
            out.append("\n</details>\n")
        for t in sc.get("turns", []):
            out += [f"**{t['who']}** ({t['round']})", ""]
            if t.get("want"):
                out.append(f"- 원하는 것: *{t['want']}*")
            if t["speech"]:
                out.append(f"- 말: \"{unquote(t['speech'])}\"")
            out += [f"- 행동: {t['action']}", f"- 속마음: *{t['inner']}*", ""]
        if "result" in sc:
            out += [f"**결과** ({sc['elapsed']})", "", sc["result"], ""]
            if sc.get("status_changes"):
                out += ["신분 변화: " + "; ".join(sc["status_changes"]), ""]
            if sc.get("open_threads"):
                out += ["걸려 있는 일: " + "; ".join(f"{t['what']}(장면 {t['since']}부터)" for t in sc["open_threads"]), ""]
    return "\n".join(out)


# ---------------------------------------------------------------- 점검

STRONG = ["춘향", "몽룡", "이도령", "이 도령", "변학도", "변 사또", "변사또", "월매", "향단", "방자", "남원", "광한루", "오작교"]
WEAK = ["한양", "전주", "전라 감영", "어사또"]
DEFER = re.compile(r"정해지지 않았|허락도 거절도|아무도 알지 못|아직 [^.]{0,30}않았|알 수 없었|대답이 (없|내려오지)|답하지 않|만 아는 일로")


def check():
    firsts = []
    rows, lines = [], ["# 시험 실행 점검표 (자동 집계)", "",
                       "원작 고유 모티프(9장 ②)와 무대감독의 개입(③)은 사람이 읽고 판정한다.", ""]
    for path in sorted(glob.glob(os.path.join(RUNS, "*", "log.json"))):
        log = json.load(open(path, encoding="utf-8"))
        outs = [json.dumps(c.get("output", {}), ensure_ascii=False) for c in log["calls"] if "output" in c]
        text = "\n".join(outs)
        strong = {w: [m.group(0) for m in re.finditer(".{0,12}" + re.escape(w) + ".{0,8}", text)][:3]
                  for w in STRONG if w in text}
        weak = {w: text.count(w) for w in WEAK if w in text}
        actor_calls = [c for c in log["calls"] if c["schema"] == "actor" and "output" in c]
        long_speech = sum(1 for c in actor_calls if len(re.findall(r"[.?!。]", c["output"]["speech"])) > 3)
        cost = sum(u.get("costUSD", 0) for c in log["calls"] for u in c.get("usage", {}).values())
        secs = sum(c["seconds"] for c in log["calls"])
        ending = log["story"]["scenes"][-1].get("result", "")
        sent = [len(re.findall(r"[.?!]['\"」”]?(\s|$)", s.get("result", ""))) for s in log["story"]["scenes"]]
        scenes = log["story"]["scenes"]
        solo = sum(len(s["cast"]) == 1 for s in scenes)
        deferred = sum(bool(DEFER.search(s.get("result", ""))) for s in scenes)
        rec = Counter((r["who"], h["id"]) for r in log["retrievals"] if r["who"] != "무대감독" for h in r["hits"])
        repeat = sum(v - 1 for v in rec.values()) / max(sum(rec.values()), 1)
        kang = sorted({i for (w, i) in rec if w == "강치수"})
        stale = [f"{t['what']}(장면 {t['since']}부터)" for t in scenes[-1].get("open_threads", [])
                 if len(scenes) - t["since"] >= 2]
        first = next((t for t in log["story"]["scenes"][0]["turns"] if t["who"] == "강치수"), None)
        if first:
            firsts.append((log["run_id"], first["speech"]))
        lines += [f"## {log['run_id']}", "",
                  f"- 호출 {len(log['calls'])}회 (형식 오류 재시도 {log['format_errors']}회), 소요 {secs/60:.1f}분, "
                  f"정가 환산 ${cost:.2f}",
                  f"- 강한 이름 누출(문맥 확인 필요, '이 도령'은 지시어일 수 있음): {strong or '없음'}",
                  f"- 약한 이름 누출: {weak or '없음'}",
                  f"- 말이 세 문장을 넘은 응답: {long_speech}/{len(actor_calls)}",
                  f"- 자료 열림: {log['unlocks'] or '없음'}",
                  f"- 장면별 등장: " + " | ".join(", ".join(s['cast']) for s in log["story"]["scenes"]),
                  f"- 결과 서술 문장 수(장면별): {sent}",
                  f"- 혼자 나오는 장면 {solo}/{len(scenes)}, 결과를 미룬 장면(근사) {deferred}/{len(scenes)}",
                  f"- 같은 자료가 같은 인물에게 다시 뜬 비율 {repeat:.2f}, 강치수에게 뜬 항목 {kang}",
                  f"- 끝날 때 두 장면 넘게 걸려 있던 일: {stale or '없음'}",
                  f"- 신분 변화: {[x for s in scenes for x in s.get('status_changes', [])] or '없음'}",
                  f"- 결말: {ending}", ""]
    if len(firsts) > 1:
        bg = lambda t: {t[i:i + 2] for i in range(len(t) - 1)}
        sims = [len(bg(a) & bg(b)) / max(len(bg(a) | bg(b)), 1)
                for i, (_, a) in enumerate(firsts) for (_, b) in firsts[i + 1:]]
        lines += ["## 다양성", "",
                  f"- 장면 1 강치수 첫 응답(말)의 글자 2-gram Jaccard 유사도: 평균 {sum(sims)/len(sims):.2f}, "
                  f"최대 {max(sims):.2f} ({len(firsts)}편)", ""]
    out = os.path.join(RUNS, "pilot_check.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    print("\n".join(lines))


def manifest():
    cfg_path = os.path.join(CONFIG, "config.json")
    h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    ver = subprocess.run([claude_bin(), "--version"], capture_output=True, text=True).stdout.strip()
    m = {"created": datetime.now().isoformat(timespec="seconds"), "doc_sha256": h(DOC),
         "config_sha256": h(cfg_path), "run_py_sha256": h(os.path.abspath(__file__)),
         "claude_cli": ver, "actor_model": ACTOR_MODEL, "director_model": DIRECTOR_MODEL,
         "n_scenes": N_SCENES, "arc": ARC, "trace": TRACE, "propagate": PROPAGATE, "pace": PACE, "top_k": TOP_K, "generation": "CLI 기본값",
         "condition": CONDITION, "want": WANT, "no_oversight": NO_OVERSIGHT, "places": PLACES, "reversal": REVERSAL, "newkb": NEWKB, "jinyeon": JINYEON, "onstage": ONSTAGE, "villain_model": VILLAIN_MODEL, "nosurveil": NOSURVEIL, "ending": ENDING, "noface": NOFACE, "nobrake": NOBRAKE, "agenda": AGENDA, "twist": TWIST, "exits": EXITS, "demand": DEMAND, "cards": CARDS, "final": FINAL, "eventstage": EVENTSTAGE, "late": LATE, "eventcheck": EVENTCHECK, "villainend": VILLAINEND, "siknyeon": SIKNYEON, "mother_actor": MOTHER_ACTOR, "finalplace": FINALPLACE, "mother_v2": MOTHER_V2, "prompt_version": PROMPT_VERSION}
    os.makedirs(RUNS, exist_ok=True)
    json.dump(m, open(os.path.join(RUNS, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build_config()
    elif cmd == "run":
        build_config()
        manifest()
        for rid in sys.argv[2:]:
            run_story(rid)
    elif cmd == "check":
        check()
    else:
        print(__doc__)
