#!/usr/bin/env python3
"""
본 실험 결과 집계 (05 §6.33~6.35).

편마다 log.json에서 다음을 뽑는다.
- 시간표: 장면별 이야기 속 달(EVENTCHECK의 month·year)과 다시 물은 횟수
- 자료 사용(TRACE): 인물 × 쓴 곳(말/행동/속마음) × 태도(따름/거스름/전용), 검색된 자료 가운데 쓰인 비율
- 지식 전파(PROPAGATE): 누가 누구에게 무엇을 언제 전했는지, 들은 것이 나중에 다시 떠올라 쓰였는지

사용: python3 experiment/analyze.py <runs 아래 폴더 또는 log.json> ... [--md 출력.md]
"""
import json
import os
import sys
from collections import Counter, defaultdict

EXP = os.path.dirname(os.path.abspath(__file__))


def logs_from(args):
    for a in args:
        p = a if os.path.isabs(a) else os.path.join(EXP, "runs", a)
        if os.path.isfile(p):
            yield p
        else:
            for root, _, files in os.walk(p):
                if "log.json" in files:
                    yield os.path.join(root, "log.json")


def ym(sc):
    if "month" not in sc:
        return None
    y = sc.get("year", 1)
    return f"{'' if y == 1 else '이듬해 '}{sc['month']}월"


def one(path):
    L = json.load(open(path, encoding="utf-8"))
    scenes = L["story"]["scenes"]
    rid = L["run_id"]
    out = {"run": rid, "condition": L["condition"], "propagate": L.get("propagate"), "scenes": len(scenes),
           "finished": bool(L.get("finished"))}
    out["timeline"] = [ym(sc) for sc in scenes]
    # 걸린 시간과 호출 (발표용)
    from datetime import datetime
    out["hours"] = round((datetime.fromisoformat(L["finished"]) - datetime.fromisoformat(L["started"])).total_seconds() / 3600, 2) if L.get("finished") else None
    role = lambda t: "무대감독" if ("-open" in t or "-close" in t) else ("기록자" if "trace" in t else "배우")
    out["calls"] = dict(Counter(role(c["tag"]) for c in L["calls"]))
    out["call_minutes"] = {k: round(sum(c.get("seconds", 0) for c in L["calls"] if role(c["tag"]) == k) / 60, 1) for k in out["calls"]}
    out["reasks"] = len(L.get("reasks", []))
    # 자료 사용
    recalled = Counter()
    used = Counter()
    by = Counter()
    for i, sc in enumerate(scenes, 1):
        for who, hs in sc.get("recalled", {}).items():
            recalled[who] += len(hs)
        for u in sc.get("uses", []):
            used[u["who"]] += 1
            by[(u["who"], u["where"], u["stance"])] += 1
    out["recalled"], out["used"] = dict(recalled), dict(used)
    out["use_table"] = {f"{w}/{p}/{s}": c for (w, p, s), c in sorted(by.items())}
    # 지식 전파
    spread = L.get("spread", [])
    out["spread_n"] = len(spread)
    later = []
    for e in spread:
        hid, to, n0 = e["id"], e["to"], e["scene"]
        rec_after = [i for i, sc in enumerate(scenes, 1) if i > n0 and any(h["id"] == hid for h in sc.get("recalled", {}).get(to, []))]
        use_after = [i for i, sc in enumerate(scenes, 1) if i > n0 and any(u["who"] == to and u["id"] == hid for u in sc.get("uses", []))]
        later.append({**e, "recalled_in": rec_after, "used_in": use_after})
    out["spread"] = later
    out["spread_used"] = sum(1 for e in later if e["used_in"])
    return out


def md(rows):
    lines = ["# 집계", ""]
    lines += ["| 편 | 조건 | 전파 | 장면 | 걸린 시간 | 호출(감독/배우/기록) | 다시 물음 | 시간표 | 떠올림/씀 | 전파 수 | 전파 후 쓰임 |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        rec, use = sum(r["recalled"].values()), sum(r["used"].values())
        tl = " → ".join(t or "?" for t in r["timeline"])
        cl = "/".join(str(r["calls"].get(k, 0)) for k in ("무대감독", "배우", "기록자"))
        hrs = f"{r['hours'] * 60:.0f}분" if r["hours"] is not None else ""
        lines.append(f"| {r['run']} | {r['condition']} | {'○' if r['propagate'] else ''} | {r['scenes']}{'' if r['finished'] else ' (미완)'} | {hrs} | {cl} | {r['reasks']} | {tl} | {rec}/{use} | {r['spread_n']} | {r['spread_used']} |")
    done = [r for r in rows if r["hours"] is not None]
    if done:
        lines += ["", f"완성 {len(done)}편: 편당 평균 {sum(r['hours'] for r in done) / len(done) * 60:.0f}분, 호출 {sum(sum(r['calls'].values()) for r in done) / len(done):.0f}회, 합계 {sum(r['hours'] for r in done):.1f}시간(동시 실행이므로 실제 경과 시간은 이보다 짧음)"]
    tot = Counter()
    for r in rows:
        for k, v in r["use_table"].items():
            w, p, s = k.split("/")
            tot[(p, s)] += v
    lines += ["", "## 자료 사용: 쓴 곳 × 태도 (전체)", "", "| | 따름 | 거스름 | 전용 |", "|---|---|---|---|"]
    for p in ("말", "행동", "속마음"):
        lines.append(f"| {p} | " + " | ".join(str(tot[(p, s)]) for s in ("따름", "거스름", "전용")) + " |")
    for r in rows:
        if r["spread"]:
            lines += ["", f"## 지식 전파: {r['run']}", "", "| 장면 | 전한 이 → 들은 이 | 자료 | 전한 사실 | 나중에 떠오름 | 나중에 쓰임 |", "|---|---|---|---|---|---|"]
            for e in r["spread"]:
                lines.append(f"| {e['scene']} | {e['from']} → {e['to']} | {e['id']} | {e['fact']} | {e['recalled_in'] or ''} | {e['used_in'] or ''} |")
    return "\n".join(lines) + "\n"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    rows = [one(p) for p in sorted(set(logs_from(args)))]
    if "--md" in sys.argv:
        dst = sys.argv[sys.argv.index("--md") + 1]
        open(dst, "w", encoding="utf-8").write(md(rows))
        print(f"→ {dst}")
    else:
        print(md(rows))


if __name__ == "__main__":
    main()
