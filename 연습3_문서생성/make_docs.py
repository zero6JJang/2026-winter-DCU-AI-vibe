"""수료증_템플릿.docx + 참가자명단.xlsx → 사람마다 수료증 docx.
결과: output/수료증/수료증_<이름>.docx (동명이인은 _2, _3 …)

사용법:
    py make_docs.py          # 전체
    py make_docs.py 3        # 앞에서 3명만 (확인용)
"""
import sys
import zipfile
from html import escape
from pathlib import Path
from openpyxl import load_workbook

BASE = Path(__file__).parent
TEMPLATE = BASE / "templates" / "수료증_템플릿.docx"
SRC = BASE / "참가자명단.xlsx"
OUT_DIR = BASE / "output" / "수료증"

과정명 = "AI 부트캠프 중급과정"  # 명단에 없는 값: 과제5 템플릿의 과정명을 사용
발급일 = "2026년 12월 17일"

limit = int(sys.argv[1]) if len(sys.argv) > 1 else None

ws = load_workbook(SRC)["명단"]
rows = list(ws.iter_rows(values_only=True))
head, data = rows[0], rows[1:]
people = [dict(zip(head, r)) for r in data if r[head.index("이름")]]

with zipfile.ZipFile(TEMPLATE) as z:
    parts = {n: z.read(n) for n in z.namelist()}
    infos = z.infolist()
doc_xml = parts["word/document.xml"].decode("utf-8")

OUT_DIR.mkdir(parents=True, exist_ok=True)
seen = {}
for p in people[:limit]:
    name = str(p["이름"]).strip()
    seen[name] = seen.get(name, 0) + 1
    fname = f"수료증_{name}.docx" if seen[name] == 1 else f"수료증_{name}_{seen[name]}.docx"

    xml = doc_xml
    grade = p["학년"]
    if not isinstance(grade, (int, float)):  # '미기재' → "학년" 부분 생략
        xml = xml.replace(" {{학년}}학년", "")
    values = {"이름": name, "학과": p["학과"], "학년": grade, "과정명": 과정명, "발급일": 발급일}
    for k, v in values.items():
        xml = xml.replace("{{" + k + "}}", escape(str(v)))

    with zipfile.ZipFile(OUT_DIR / fname, "w", zipfile.ZIP_DEFLATED) as out:
        for info in infos:
            data_ = xml.encode("utf-8") if info.filename == "word/document.xml" else parts[info.filename]
            out.writestr(info, data_)
    print(fname)

print(f"{len(people[:limit])}명 → {OUT_DIR}")
