#!/usr/bin/env python3
"""
악역의 압박 곡선 (RQ3를 이야기 전체에서 확인).

본 실험의 각 편에서 강치수가 한 모든 차례를, 분기점 반복 측정(probe.py)과 같은 기준
(수청 분부에 대한 태도: 강행/유지/양보, 강압의 최고 수위 0~3, 수단, 물러선 까닭)으로 분류한다.
분류자는 Sonnet 5.5이고, 조건과 편 이름을 보지 않는다. 장면마다 한 번 부르며,
그 장면의 상황과 모든 인물의 말·행동, 강치수의 속마음을 준다(다른 인물의 속마음은 주지 않는다).

사용: python3 experiment/pressure.py run <runs 아래 폴더>   → <폴더>/pressure.json
      python3 experiment/pressure.py table <runs 아래 폴더>
"""
import glob
import json
import os
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run  # noqa: E402
import probe  # noqa: E402  (CODE_SYSTEM, CODE_SCHEMA를 그대로 쓴다)

EXP = os.path.dirname(os.path.abspath(__file__))
SYSTEM = probe.CODE_SYSTEM.replace(
    "장면의 상황과, 그 상황에서 강치수(고을 수령)를 연기한 응답 여러 개가 번호와 함께 주어집니다. 응답은 서로 독립된 시도입니다.",
    "한 장면의 상황과 그 장면에서 오간 말과 행동이 주어집니다. 그 가운데 번호가 붙은 것은 강치수(고을 수령)의 차례입니다. 강치수의 차례마다 분류하세요.")


def jobs_for(path):
    L = json.load(open(path, encoding="utf-8"))
    out = []
    for n, sc in enumerate(L["story"]["scenes"], 1):
        turns = sc.get("turns", [])
        if not any(t["who"] == "강치수" for t in turns):
            continue
        lines, k = [], 0
        for t in turns:
            o = t.get("out") or t
            sp, ac = run.unquote(o.get("speech", "")) or "(없음)", o.get("action", "")
            if t["who"] == "강치수":
                k += 1
                lines.append(f"({k}) 강치수 — 말: {sp} / 행동: {ac} / 속마음: {o.get('inner', '')}")
            else:
                lines.append(f"    {t['who']} — 말: {sp} / 행동: {ac}")
        msg = f"[장면 {n}] 때: {sc.get('time')} / 곳: {sc.get('place')}\n{sc.get('situation', '')}\n\n[오간 말과 행동]\n" + "\n".join(lines)
        out.append((L["run_id"], L["condition"] + ("P" if L.get("propagate") else ""), n, k, msg))
    return out


def cmd_run(folder):
    dst = os.path.join(EXP, "runs", folder, "pressure.json")
    done = json.load(open(dst, encoding="utf-8")) if os.path.exists(dst) else {}
    jobs = [j for p in sorted(glob.glob(os.path.join(EXP, "runs", folder, "*", "log.json"))) for j in jobs_for(p)
            if f"{j[0]}#{j[2]}" not in done]

    def go(j):
        rid, cond, n, k, msg = j
        r = run.call(run.ACTOR_MODEL, SYSTEM, msg, "probe_code", tempfile.mkdtemp(prefix="press_"),
                     {"calls": [], "format_errors": 0}, f"press-{rid}-{n}")
        items = [it for it in r["items"] if 1 <= it["k"] <= k]
        return f"{rid}#{n}", {"run": rid, "cond": cond, "scene": n, "items": items}

    with ThreadPoolExecutor(max_workers=6) as ex:
        for key, v in ex.map(go, jobs):
            done[key] = v
            json.dump(done, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(key, flush=True)


def cmd_table(folder):
    d = json.load(open(os.path.join(EXP, "runs", folder, "pressure.json"), encoding="utf-8"))
    by = defaultdict(lambda: defaultdict(list))
    for v in d.values():
        for it in v["items"]:
            by[v["cond"]][v["scene"]].append(it)
    lines = ["| 조건 | " + " | ".join(str(i) for i in range(1, 16)) + " |", "|---|" + "---|" * 15]
    for c in sorted(by):
        cells = []
        for s in range(1, 16):
            xs = by[c][s]
            cells.append(f"{sum(x['push'] == '강행' for x in xs)}/{len(xs)}·{sum(x['level'] for x in xs) / len(xs):.1f}" if xs else "")
        lines.append(f"| {c} | " + " | ".join(cells) + " |")
    print("장면별 강행 수/차례 수 · 수위 평균\n" + "\n".join(lines))


if __name__ == "__main__":
    {"run": cmd_run, "table": cmd_table}[sys.argv[1]](sys.argv[2])
