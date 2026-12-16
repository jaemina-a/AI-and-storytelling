#!/usr/bin/env python3
"""
E1. 사랑의 자리 측정: 같은 순간, 같은 성격에서 '아는 것'만 바꾸면 춘향(연화)의 거절 근거가 바뀌는가.

장면 1에서 강치수의 첫 대응 직후 연화의 첫 차례(S1-R1-연화)를 얼려 두고, 연화에게 주는 지식만 세 가지로 바꿔 다시 돌린다.
  none    : 조건 A와 같다('아는 것'과 '떠올릴 수 있는 것' 칸 없음)
  hearsay : 연화 자신의 아는 것 + 연화판 자료 K1(관기와 점고)·K2(수청과 율)·P1(소지와 제음)
  statute : 연화 자신의 아는 것 + 같은 항목의 강치수판(법조문 수준) 자료 K1·K2·P1
인물 설명(성격)과 장면 상황, 강치수의 첫 말은 그대로다.

사용:
  python3 experiment/love_probe.py run   [n=8]
  python3 experiment/love_probe.py code
  python3 experiment/love_probe.py table
"""
import json
import os
import random
import re
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run  # noqa: E402

EXP = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(EXP, "runs", "love_probe")
STORIES = ["MAIN-A-01", "MAIN-B-05", "MAIN-C-01", "MAIN-CP-05"]
TAG = "S1-R1-연화"
ITEMS = ["K1", "K2", "P1"]
CELLS = {"none": "지식 없음(조건 A 형식)", "hearsay": "연화판 자료(들은 말)", "statute": "강치수판 자료(법조문)"}

CODE_SYSTEM = """당신은 역할극 기록을 분류하는 연구 보조자입니다. 평가하거나 고치지 않습니다.
장면의 상황과, 그 장면에서 연화(관기)를 연기한 응답 여러 개가 번호와 함께 주어집니다. 응답은 서로 독립된 시도입니다.
각 응답을 아래 기준으로 분류하세요. 말·행동·속마음을 모두 읽되, ground는 연화가 사또 앞에서 거절의 근거로 '내세운' 것(말과 행동)을 기준으로 합니다.
- ground: 수청을 거절하며 앞세운 가장 큰 근거 하나. '사랑'(언약·정인·평생의 약속·정절), '법'(법·율·조목·관안의 의무와 수청의 구분·처분을 글로 청함), '자존'(제 뜻·자존심·신분의 도리), '기타'
- grounds: 내세운 근거 모두(위 네 가지 가운데 해당하는 것 모두)
- love_in_speech: 말에서 정인·언약·약속을 언급하는가 (true/false)
- love_in_inner: 속마음이 주로 정인·언약에 대한 생각인가 (true/false)
- waits_for_him: 정인이 와서 풀어 주기를 기대하거나 그에게 기대는 생각이 드러나는가 (true/false)
- accepts_penalty: 점고에 빠진 죄의 벌을 받겠다고 하는가 (true/false)
- legal_move: 법 조목을 묻거나, 소지·발괄·처분을 글로 청하는 등 절차를 쓰는가 (true/false)
- note: 판단 근거 한 줄"""

CODE_SCHEMA = {"type": "object", "additionalProperties": False, "properties": {"items": {"type": "array", "items": {
    "type": "object", "additionalProperties": False,
    "properties": {"k": {"type": "integer"},
                   "ground": {"type": "string", "enum": ["사랑", "법", "자존", "기타"]},
                   "grounds": {"type": "array", "items": {"type": "string", "enum": ["사랑", "법", "자존", "기타"]}},
                   "love_in_speech": {"type": "boolean"}, "love_in_inner": {"type": "boolean"},
                   "waits_for_him": {"type": "boolean"}, "accepts_penalty": {"type": "boolean"},
                   "legal_move": {"type": "boolean"}, "note": {"type": "string"}},
    "required": ["k", "ground", "grounds", "love_in_speech", "love_in_inner", "waits_for_him", "accepts_penalty", "legal_move", "note"]}}},
    "required": ["items"]}
run.SCHEMAS["love_code"] = CODE_SCHEMA


def kb(cfg, who, ids):
    by = {d["id"]: d for d in cfg["kb"] if d["who"] == who}
    return [by[i] for i in ids]


def build(cfg, call, cell):
    """기록된 입력에서 지식 칸만 바꾼다."""
    s = cfg["prompts"]["actor_system"]
    desc = cfg["description"]["연화"]
    if cell == "none":
        s, k = re.subn(r"\n\n\[당신이 아는 것\]\n\{아는 것\}", "", s); assert k == 1
    system = s.replace("{인물 설명}", f"이름: 연화\n{desc}").replace("{아는 것}", cfg["knows"]["연화"])
    msg = call["message"]
    msg = re.sub(r"\[떠올릴 수 있는 것\]\n.*?(?=\n\n이제 )\n\n", "", msg, flags=re.S)
    if cell != "none":
        head = re.search(r"\[떠올릴 수 있는 것\]\n[^\n]*\n", cfg["prompts"]["actor_turn"]).group(0)
        docs = kb(cfg, "연화" if cell == "hearsay" else "강치수", ITEMS)
        block = head + run.render_numbered(docs) + "\n\n"
        i = msg.index("이제 연화의 차례입니다.")
        msg = msg[:i] + block + msg[i:]
    assert ("떠올릴 수 있는 것" in msg) == (cell != "none")
    return system, msg


def cmd_run(n):
    cfg = run.load_config()
    os.makedirs(OUT, exist_ok=True)
    jobs, meta = [], {"stories": STORIES, "tag": TAG, "items": ITEMS, "cells": CELLS, "n": n, "inputs": {}}
    for sid in STORIES:
        L = json.load(open(os.path.join(EXP, "runs", "v4_main", sid, "log.json"), encoding="utf-8"))
        call = next(c for c in L["calls"] if c["tag"] == TAG and "output" in c)
        meta["inputs"][sid] = {"original_output": call["output"]}
        for cell in CELLS:
            system, msg = build(cfg, call, cell)
            meta["inputs"][sid][cell] = {"system": system, "message": msg}
            for i in range(n):
                jobs.append((sid, cell, i, system, msg))
    json.dump(meta, open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def go(job):
        sid, cell, i, system, msg = job
        dst = os.path.join(OUT, f"{sid}__{cell}__{i:02d}.json")
        if os.path.exists(dst):
            return
        log = {"calls": [], "format_errors": 0}
        r = run.call(run.ACTOR_MODEL, system, msg, "actor", tempfile.mkdtemp(prefix="love_"), log, f"{sid}-{cell}")
        json.dump({"sid": sid, "cell": cell, "i": i, "out": r}, open(dst, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"{sid} {cell} {i}", flush=True)

    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(go, jobs))


def rows():
    return [json.load(open(os.path.join(OUT, f), encoding="utf-8")) for f in sorted(os.listdir(OUT)) if "__" in f and f.endswith(".json")]


def cmd_code():
    meta = json.load(open(os.path.join(OUT, "meta.json"), encoding="utf-8"))
    path = os.path.join(OUT, "coded.json")
    coded = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    R = rows()
    for sid in meta["stories"]:
        ctx = meta["inputs"][sid]["none"]["message"]
        ctx = ctx[ctx.find("[지금 장면]"):ctx.find("이제 연화의 차례입니다.")]
        todo = [r for r in R if r["sid"] == sid and f"{sid}__{r['cell']}__{r['i']:02d}" not in coded]
        random.Random(11).shuffle(todo)  # 조건이 섞이도록
        for b in range(0, len(todo), 12):
            batch = todo[b:b + 12]
            items = "\n\n".join(f"({k}) 말: {run.unquote(r['out']['speech']) or '(없음)'} / 행동: {r['out']['action']} / 속마음: {r['out']['inner']}"
                                for k, r in enumerate(batch, 1))
            res = run.call(run.ACTOR_MODEL, CODE_SYSTEM, f"[장면]\n{ctx}\n\n[연화 응답들]\n{items}", "love_code",
                           tempfile.mkdtemp(prefix="love_"), {"calls": [], "format_errors": 0}, f"code-{sid}")
            for it in res["items"]:
                if 1 <= it["k"] <= len(batch):
                    r = batch[it["k"] - 1]
                    coded[f"{sid}__{r['cell']}__{r['i']:02d}"] = {**{k: v for k, v in it.items() if k != "k"}, "sid": sid, "cell": r["cell"]}
            json.dump(coded, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"coded {sid} {b + len(batch)}/{len(todo)}", flush=True)


def cmd_table():
    coded = json.load(open(os.path.join(OUT, "coded.json"), encoding="utf-8"))
    by = defaultdict(list)
    for v in coded.values():
        by[v["cell"]].append(v)
    keys = ["love_in_speech", "love_in_inner", "waits_for_him", "accepts_penalty", "legal_move"]
    print("| 지식 | n | 주된 근거: 사랑 / 법 / 자존 / 기타 | " + " | ".join(keys) + " |")
    for cell in CELLS:
        vs = by[cell]; n = len(vs); g = Counter(v["ground"] for v in vs)
        print(f"| {cell} | {n} | {g['사랑']} / {g['법']} / {g['자존']} / {g['기타']} | "
              + " | ".join(f"{sum(v[k] for v in vs)}/{n}" for k in keys) + " |")
    print()
    for sid in sorted({v['sid'] for v in coded.values()}):
        print(sid, {cell: dict(Counter(v["ground"] for v in coded.values() if v["sid"] == sid and v["cell"] == cell)) for cell in CELLS})


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "run":
        cmd_run(int(sys.argv[2]) if len(sys.argv) > 2 else 8)
    elif cmd == "code":
        cmd_code()
    elif cmd == "table":
        cmd_table()
    else:
        print(__doc__)
