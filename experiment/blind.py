#!/usr/bin/env python3
"""
블라인드 판정용 사본 만들기.

AO 엔진의 조건 A·B·C 이야기를 모아, 조건이 드러나는 곳(머리말, 모델 줄, '떠올릴 수 있는 것' 칸)을 지우고
무작위 번호(S01, S02, ...)로 이름을 바꿔 experiment/runs/blind/ 에 둔다.
번호와 원본의 대응표는 experiment/runs/blind_key.json 에 따로 둔다(판정자에게 주지 않는다).

사용: python3 experiment/blind.py [시드]
"""
import glob
import json
import os
import random
import re
import sys

EXP = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(EXP, "runs")
SOURCES = {
    "A": sorted(glob.glob(os.path.join(RUNS, "v3_1_ao_condA", "AO-A-*", "story.md"))),
    "B": sorted(glob.glob(os.path.join(RUNS, "v3_1_ao_condB", "AO-B-*", "story.md"))),
    "C": sorted(glob.glob(os.path.join(RUNS, "v3_1_ao_mother", "AO-*", "story.md"))),
}


def strip(text):
    text = re.sub(r"<details>.*?</details>\n*", "", text, flags=re.S)  # 검색 자료 칸
    lines = text.split("\n")
    lines = [l for l in lines if not l.startswith("# ") and not l.startswith("배우 ")]
    return "\n".join(lines).strip() + "\n"


def main():
    # 사용: python3 blind.py [시드] [접두어]
    # 접두어가 S가 아니면, 이미 다른 대응표(blind_key*.json)에 들어간 편은 빼고 새 편만 그 접두어로 섞는다.
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20261128
    prefix = sys.argv[2] if len(sys.argv) > 2 else "S"
    items = [(c, p) for c, ps in SOURCES.items() for p in ps]
    if prefix != "S":
        done = set()
        for kf in glob.glob(os.path.join(RUNS, "blind_key*.json")):
            done |= {v["source"] for v in json.load(open(kf, encoding="utf-8"))["key"].values()}
        items = [(c, p) for c, p in items if os.path.relpath(p, EXP) not in done]
    random.Random(seed).shuffle(items)
    out_dir = os.path.join(RUNS, "blind")
    os.makedirs(out_dir, exist_ok=True)
    for f in glob.glob(os.path.join(out_dir, f"{prefix}*.md")):
        os.remove(f)
    key = {}
    for i, (c, p) in enumerate(items, 1):
        sid = f"{prefix}{i:02d}"
        body = strip(open(p, encoding="utf-8").read())
        assert "떠올릴 수 있는 것" not in body and "조건" not in body.split("\n")[0]
        open(os.path.join(out_dir, f"{sid}.md"), "w", encoding="utf-8").write(f"# {sid}\n\n" + body)
        key[sid] = {"condition": c, "source": os.path.relpath(p, EXP)}
    kname = "blind_key.json" if prefix == "S" else f"blind_key_{prefix}.json"
    json.dump({"seed": seed, "key": key}, open(os.path.join(RUNS, kname), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"{len(items)}편 → {out_dir} (조건별 {[(c, len(ps)) for c, ps in SOURCES.items()]})")


if __name__ == "__main__":
    main()
