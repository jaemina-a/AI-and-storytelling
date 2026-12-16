#!/usr/bin/env python3
"""md의 변경을 docx에 옮긴다 (보고서 report_ko / report_en 용).

  python sync_docx.py OLD_MD NEW_MD IN_DOCX OUT_DOCX

OLD_MD는 IN_DOCX와 내용이 같은 md다(블록이 1:1로 맞아야 한다). NEW_MD의 블록마다
  - OLD_MD에 같은 블록이 있으면 IN_DOCX의 해당 XML을 그대로 쓴다(자리가 옮겨져도 된다).
  - 비슷한 블록이 있으면 그 XML의 서식을 본떠 글만 바꾼다(표는 칸 단위).
  - 없으면 같은 종류의 가까운 블록을 틀로 삼아 새로 만든다.
끝나면 OUT_DOCX의 글이 NEW_MD와 블록 단위로 같은지 확인한다. lxml이 필요하다.
"""
import copy, difflib, os, re, shutil, sys, tempfile, zipfile
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML = "http://www.w3.org/XML/1998/namespace"


def q(t):
    return "{%s}%s" % (W, t)


# ------------------------------------------------------------------ md
TODO_RE = re.compile(r"(\[TODO-[^\]]*\])")


def parse_inline(s):
    """-> [(text, bold, italic, code, todo)]"""
    out = []
    for part in TODO_RE.split(s):
        if not part:
            continue
        if TODO_RE.fullmatch(part):
            out.append((part, False, False, False, True))
            continue
        b = i = c = False
        buf = ""
        k = 0
        while k < len(part):
            ch = part[k]
            if ch == "`":
                if buf:
                    out.append((buf, b, i, c, False)); buf = ""
                c = not c; k += 1; continue
            if not c and part.startswith("**", k):
                if buf:
                    out.append((buf, b, i, c, False)); buf = ""
                b = not b; k += 2; continue
            if not c and ch == "*":
                if buf:
                    out.append((buf, b, i, c, False)); buf = ""
                i = not i; k += 1; continue
            buf += ch; k += 1
        if buf:
            out.append((buf, b, i, c, False))
    return out


def plain(s):
    return "".join(seg[0] for seg in parse_inline(s))


def norm(s):
    return re.sub(r"\s+", "", s)


def md_blocks(text):
    text = re.sub(r"^\s*<!--.*?-->\s*", "", text, flags=re.S)
    lines = text.split("\n")
    blocks = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1; continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            blocks.append(dict(type="table", rows=[rows[0]] + rows[2:], align=rows[1])); continue
        m = re.match(r"(#{1,3}) (.*)", ln)
        if m:
            lvl, t = len(m.group(1)), m.group(2).strip()
            i += 1
            if lvl == 1 and re.fullmatch(r"1\. (제목|Title)", t):
                continue  # docx에는 이 제목 줄이 없다
            blocks.append(dict(type="h%d" % lvl, text=t)); continue
        if ln.startswith(">"):
            t = ln[1:].strip()
            if t:
                blocks.append(dict(type="quote", text=t))
            i += 1; continue
        if ln.startswith("- "):
            blocks.append(dict(type="li", text=ln[2:].strip())); i += 1; continue
        m = re.match(r"!\[(.*?)\]\((.*?)\)", ln)
        if m:
            blocks.append(dict(type="img", text=m.group(2))); i += 1; continue
        t = ln.strip()
        if re.match(r"\*\*(표|Table) \d+\.", t):
            ty = "tcap"
        elif re.match(r"\*\*(그림|Figure) \d+\.", t):
            ty = "fcap"
        else:
            ty = "para"
        blocks.append(dict(type=ty, text=t)); i += 1
    # 맨 앞의 두 문단은 제목과 저자 줄
    assert blocks[0]["type"] == "para" and blocks[1]["type"] == "para"
    blocks[0]["type"], blocks[1]["type"] = "title", "byline"
    return blocks


def bkey(b):
    if b["type"] == "table":
        return ("table", tuple(tuple(r) for r in b["rows"]))
    return (b["type"], b["text"])


def btext(b):
    if b["type"] == "table":
        return " | ".join(plain(c) for r in b["rows"] for c in r)
    if b["type"] == "img":
        return ""
    return plain(b["text"])


# ------------------------------------------------------------------ docx
def eltext(el):
    return "".join(t.text or "" for t in el.iter(q("t")))


def docx_units(body, spacers=None):
    """본문 블록을 차례로 돌려준다. 빈 문단(표 뒤, 목록 뒤의 간격)은 블록으로 세지 않고 spacers에 틀로 모은다."""
    units = []
    for el in body:
        tag = etree.QName(el).localname
        if tag == "sectPr":
            break
        if tag == "tbl":
            units.append(dict(kind="table", el=el)); continue
        assert tag == "p", tag
        if el.find(".//" + q("drawing")) is not None:
            units.append(dict(kind="img", el=el)); continue
        if not eltext(el):
            if spacers is not None and units:
                spacers.setdefault("table" if units[-1]["kind"] == "table" else "list", el)
            continue
        units.append(dict(kind="p", el=el))
    return units


def unit_text(u):
    if u["kind"] == "table":
        return " | ".join(eltext(tc) for tr in u["el"].findall(q("tr")) for tc in tr.findall(q("tc")))
    return eltext(u["el"])


def check_aligned(blocks, units, what):
    assert len(blocks) == len(units), f"{what}: md 블록 {len(blocks)}개, docx 블록 {len(units)}개"
    for n, (b, u) in enumerate(zip(blocks, units)):
        kind = {"table": "table", "img": "img"}.get(b["type"], "p")
        assert kind == u["kind"], f"{what} #{n}: 종류가 다르다 {b['type']} / {u['kind']}"
        a, c = norm(btext(b)), norm(unit_text(u))
        assert a == c, f"{what} #{n} ({b['type']}): 글이 다르다\n  md  : {a[:90]}\n  docx: {c[:90]}"


CODE_FONTS = '<w:rFonts xmlns:w="%s" w:ascii="Menlo" w:eastAsia="맑은 고딕" w:hAnsi="Menlo"/>' % W


def base_rpr(p_el, keep_bold=False, fallback=None):
    cand = None
    for r in p_el.findall(q("r")):
        rpr = r.find(q("rPr"))
        if rpr is None or rpr.find(q("highlight")) is not None:
            continue
        f = rpr.find(q("rFonts"))
        if f is not None and f.get(q("ascii")) == "Menlo":
            continue
        if rpr.find(q("b")) is None and rpr.find(q("i")) is None:
            cand = rpr; break
        if cand is None:
            cand = rpr
    if cand is None:
        cand = fallback
    rpr = copy.deepcopy(cand) if cand is not None else etree.Element(q("rPr"))
    for t in (("i", "iCs") if keep_bold else ("b", "bCs", "i", "iCs")):
        for e in rpr.findall(q(t)):
            rpr.remove(e)
    return rpr


def make_run(text, rb, bold, italic, code, todo):
    r = etree.Element(q("r"))
    rpr = copy.deepcopy(rb)
    fonts = rpr.find(q("rFonts"))
    if code:
        new = etree.fromstring(CODE_FONTS)
        if fonts is not None:
            rpr.replace(fonts, new)
        else:
            rpr.insert(0, new)
        fonts = new
    pos = (list(rpr).index(fonts) + 1) if fonts is not None else 0
    add = []
    if bold and rpr.find(q("b")) is None:
        add += ["b", "bCs"]
    if italic:
        add += ["i", "iCs"]
    for k, t in enumerate(add):
        rpr.insert(pos + k, etree.Element(q(t)))
    if todo:
        for t in ("sz", "szCs"):
            e = rpr.find(q(t))
            if e is not None:
                e.set(q("val"), "18")
        h = etree.SubElement(rpr, q("highlight")); h.set(q("val"), "yellow")
    if len(rpr):
        r.append(rpr)
    t = etree.SubElement(r, q("t"))
    t.set("{%s}space" % XML, "preserve")
    t.text = text
    return r


def set_par_text(p_el, md_text, keep_bold=False, fallback=None):
    rb = base_rpr(p_el, keep_bold=keep_bold, fallback=fallback)
    for ch in list(p_el):
        if etree.QName(ch).localname != "pPr":
            p_el.remove(ch)
    for text, b, i, c, todo in parse_inline(md_text):
        p_el.append(make_run(text, rb, b, i, c, todo))


def any_body_rpr(tbl):
    for tr in tbl.findall(q("tr"))[1:]:
        for r in tr.iter(q("r")):
            rpr = r.find(q("rPr"))
            if rpr is not None:
                return rpr
    return None


def sync_table(old_tbl, new_rows, old_rows=None):
    tbl = copy.deepcopy(old_tbl)
    trs = tbl.findall(q("tr"))
    ncols = len(new_rows[0])
    assert len(trs[0].findall(q("tc"))) == ncols, "표의 열 수가 달라졌다"
    fb = any_body_rpr(tbl)
    body = trs[1:]
    for j, row in enumerate(new_rows):
        if j == 0:
            tr = trs[0]
        elif j - 1 < len(body):
            tr = body[j - 1]
        else:
            tr = copy.deepcopy(body[-1]); body[-1].addnext(tr); body.append(tr)
            for tc in tr.findall(q("tc")):
                set_par_text(tc.find(q("p")), "", fallback=fb)
        fresh = old_rows is None or j >= len(old_rows)
        for k, tc in enumerate(tr.findall(q("tc"))):
            if not fresh and old_rows[j][k] == row[k]:
                continue
            set_par_text(tc.find(q("p")), row[k], keep_bold=(j == 0), fallback=fb)
    for tr in body[len(new_rows) - 1:]:
        tbl.remove(tr)
    return tbl


def sync(old_md, new_md, in_docx, out_docx):
    old = md_blocks(open(old_md, encoding="utf-8").read())
    new = md_blocks(open(new_md, encoding="utf-8").read())
    tmp = tempfile.mkdtemp(prefix="sync_")
    zipfile.ZipFile(in_docx).extractall(tmp)
    dp = os.path.join(tmp, "word", "document.xml")
    tree = etree.parse(dp)
    body = tree.getroot().find(q("body"))
    spacers = {}
    units = docx_units(body, spacers)
    check_aligned(old, units, "기존 md와 docx")
    sect = body.find(q("sectPr"))

    # 1) 같은 블록은 그대로
    pool = {}
    for n, b in enumerate(old):
        pool.setdefault(bkey(b), []).append(n)
    plan = [None] * len(new)
    used = set()
    for n, b in enumerate(new):
        lst = pool.get(bkey(b))
        if lst:
            o = lst.pop(0); plan[n] = ("reuse", o); used.add(o)
    # 2) 비슷한 블록은 글만 바꾼다
    pairs = []
    for n, b in enumerate(new):
        if plan[n] is not None or b["type"] == "img":
            continue
        tn = btext(b)
        for o, ob in enumerate(old):
            if o in used or ob["type"] != b["type"]:
                continue
            if b["type"] == "table" and len(ob["rows"][0]) != len(b["rows"][0]):
                continue
            pairs.append((difflib.SequenceMatcher(None, btext(ob), tn, autojunk=False).ratio(), n, o))
    pairs.sort(reverse=True)
    for ratio, n, o in pairs:
        if plan[n] is None and o not in used and ratio >= (0.3 if new[n]["type"] == "table" else 0.5):
            plan[n] = ("modify", o); used.add(o)

    # 3) 새 본문을 차례로 만든다
    out_els = []
    last_of_type = {}
    first_of_type = {}
    for o, ob in enumerate(old):
        first_of_type.setdefault(ob["type"], o)
    stats = {"reuse": 0, "modify": 0, "create": 0}
    for n, b in enumerate(new):
        act = plan[n]
        if act is None:
            tpl = last_of_type.get(b["type"], first_of_type.get(b["type"]))
            assert tpl is not None and b["type"] != "img", f"틀이 없다: {b['type']} {btext(b)[:40]}"
            act = ("create", tpl)
        kind, o = act
        stats[kind] += 1
        u = units[o]
        if b["type"] == "table":
            if kind == "reuse":
                el = u["el"]
            else:
                el = sync_table(u["el"], b["rows"], old[o]["rows"] if kind == "modify" else None)
            out_els.append(el)
            out_els.append(copy.deepcopy(spacers["table"]))
        else:
            if kind == "reuse":
                el = u["el"]
            else:
                el = copy.deepcopy(u["el"])
                set_par_text(el, b["text"])
            out_els.append(el)
            if b["type"] == "li" and (n + 1 == len(new) or new[n + 1]["type"] != "li"):
                out_els.append(copy.deepcopy(spacers["list"]))  # 목록 끝의 간격
        last_of_type[b["type"]] = o
    for ch in list(body):
        body.remove(ch)
    for el in out_els:
        body.append(el)
    body.append(sect)

    check_aligned(new, docx_units(body), "새 md와 만든 docx")
    tree.write(dp, xml_declaration=True, encoding="UTF-8", standalone=True)
    names = [n for n in zipfile.ZipFile(in_docx).namelist() if not n.endswith("/")]
    with zipfile.ZipFile(out_docx, "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            z.write(os.path.join(tmp, n), n)
    shutil.rmtree(tmp)
    dropped = len(old) - len(used)
    print(f"{os.path.basename(out_docx)}: 그대로 {stats['reuse']}, 글만 바꿈 {stats['modify']}, 새로 만듦 {stats['create']}, 뺀 블록 {dropped}")


if __name__ == "__main__":
    sync(*sys.argv[1:5])
