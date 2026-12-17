"""참가자명단.xlsx 의 '명단' 시트를 학과별 파일로 나눈다.
결과: output/학과별/명단_<학과>.xlsx (정렬 순서·머리글 서식·가운데 정렬·열 너비·첫 행 고정 유지)
"""
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

BASE = Path(__file__).parent
SRC = BASE / "참가자명단.xlsx"
OUT_DIR = BASE / "output" / "학과별"

HEAD_FONT = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="1F3864")  # 남색
CENTER = Alignment(horizontal="center", vertical="center")


def text_width(v):
    return sum(2 if ord(ch) > 127 else 1 for ch in str(v if v is not None else ""))


ws = load_workbook(SRC)["명단"]
rows = list(ws.iter_rows(values_only=True))
head, data = rows[0], rows[1:]
di = head.index("학과")

groups = {}
for r in data:
    groups.setdefault(r[di], []).append(r)

OUT_DIR.mkdir(parents=True, exist_ok=True)
for dept, members in groups.items():
    wb = Workbook()
    out = wb.active
    out.title = "명단"
    out.append(head)
    for r in members:
        out.append(r)
    for c in out[1]:
        c.font = HEAD_FONT
        c.fill = HEAD_FILL
    for col in out.columns:
        out.column_dimensions[col[0].column_letter].width = max(text_width(c.value) for c in col) + 3
    for row in out.iter_rows():
        for c in row:
            c.alignment = CENTER
    out.freeze_panes = "A2"
    path = OUT_DIR / f"명단_{dept}.xlsx"
    wb.save(path)
    print(f"{path.name}: {len(members)}명")

print(f"합계: {sum(len(m) for m in groups.values())}명 / {len(groups)}개 파일 → {OUT_DIR}")
