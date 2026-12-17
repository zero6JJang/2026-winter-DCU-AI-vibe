"""수료증_번호_템플릿.docx + 수료번호.xlsx → 번호 붙은 수료증 docx.
결과: output/수료증/수료증_<이름>.docx (수료번호 순, 동명이인은 _2, _3 …)
      발급대장.xlsx (수료번호, 이름, 학과, 발급일, 파일이름 — 만든 파일만 기록)

사용법:
    py number.py             # 먼저 수료번호.xlsx 만들기
    py make_docs.py          # 전체
    py make_docs.py 3        # 앞에서 3명만 (확인용)
"""
import sys
import zipfile
from html import escape
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

BASE = Path(__file__).parent
TEMPLATE = BASE / "수료증_번호_템플릿.docx"
SRC = BASE / "수료번호.xlsx"
OUT_DIR = BASE / "output" / "수료증"
LEDGER = BASE / "발급대장.xlsx"

발급일 = "2026년 12월 17일"

limit = int(sys.argv[1]) if len(sys.argv) > 1 else None

rows = list(load_workbook(SRC).active.iter_rows(values_only=True))
head, data = rows[0], rows[1:]
people = [dict(zip(head, r)) for r in data if r[0]]

# 파일 이름은 전체 기준으로 정해 둠 (3명만 만들어도 동명이인 번호가 같게)
seen = {}
for p in people:
    name = str(p["이름"]).strip()
    seen[name] = seen.get(name, 0) + 1
    p["파일"] = f"수료증_{name}.docx" if seen[name] == 1 else f"수료증_{name}_{seen[name]}.docx"

with zipfile.ZipFile(TEMPLATE) as z:
    parts = {n: z.read(n) for n in z.namelist()}
    infos = z.infolist()
doc_xml = parts["word/document.xml"].decode("utf-8")

OUT_DIR.mkdir(parents=True, exist_ok=True)
for p in people[:limit]:
    xml = doc_xml
    grade = p["학년"]
    if not isinstance(grade, (int, float)):  # '미기재' → "학년" 부분 생략
        xml = xml.replace(" {{학년}}학년", "")
    values = {"수료번호": p["수료번호"], "이름": p["이름"], "학과": p["학과"], "학년": grade, "발급일": 발급일}
    for k, v in values.items():
        xml = xml.replace("{{" + k + "}}", escape(str(v)))

    with zipfile.ZipFile(OUT_DIR / p["파일"], "w", zipfile.ZIP_DEFLATED) as out:
        for info in infos:
            out.writestr(info, xml.encode("utf-8") if info.filename == "word/document.xml" else parts[info.filename])
    print(p["수료번호"], p["파일"])

# 발급대장: 이번에 만든 파일만
wb = Workbook()
ws = wb.active
ws.title = "발급대장"
ws.append(["수료번호", "이름", "학과", "발급일", "파일이름"])
for p in people[:limit]:
    ws.append([p["수료번호"], p["이름"], p["학과"], 발급일, p["파일"]])
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="1F3864")  # 남색
for col in ws.columns:
    ws.column_dimensions[col[0].column_letter].width = max(
        sum(2 if ord(ch) > 127 else 1 for ch in str(c.value or "")) for c in col) + 3
    for c in col:
        c.alignment = Alignment(horizontal="center", vertical="center")
ws.freeze_panes = "A2"
wb.save(LEDGER)

print(f"{len(people[:limit])}명 → {OUT_DIR}")
print(f"발급대장 {ws.max_row - 1}행 → {LEDGER}")
