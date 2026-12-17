"""수료번호 부여: 연습3_문서생성/참가자명단.xlsx → 과제5_수료증번호/수료번호.xlsx

번호 규칙
- 형식: DCU-AI-2026-001 (기관-과정-연도-일련번호 3자리)
- 순서: 이름 가나다순. 동명이인은 학과 → 학년 → 연락처 순으로 정해 매번 같은 번호가 나오게 함
- 참가자명단.xlsx 는 읽기만 함
"""
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

BASE = Path(__file__).parent
SRC = BASE.parent / "연습3_문서생성" / "참가자명단.xlsx"
OUT = BASE / "수료번호.xlsx"
PREFIX = "DCU-AI-2026-"

HEAD_FONT = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="1F3864")  # 남색
CENTER = Alignment(horizontal="center", vertical="center")


def text_width(v):
    return sum(2 if ord(ch) > 127 else 1 for ch in str(v if v is not None else ""))


ws = load_workbook(SRC)["명단"]
rows = list(ws.iter_rows(values_only=True))
head, data = list(rows[0]), [r for r in rows[1:] if r[0]]
ix = {h: i for i, h in enumerate(head)}

data.sort(key=lambda r: tuple(str(r[ix[k]] or "") for k in ("이름", "학과", "학년", "연락처")))

wb = Workbook()
out = wb.active
out.title = "수료번호"
out.append(["수료번호"] + head)
for n, r in enumerate(data, start=1):
    out.append([f"{PREFIX}{n:03d}"] + list(r))

for c in out[1]:
    c.font = HEAD_FONT
    c.fill = HEAD_FILL
for col in out.columns:
    out.column_dimensions[col[0].column_letter].width = max(text_width(c.value) for c in col) + 3
    for c in col:
        c.alignment = CENTER
out.freeze_panes = "A2"

wb.save(OUT)
print(f"{len(data)}명 → {OUT}")
