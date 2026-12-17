"""참가자명단_백업.xlsx 를 복사해 참가자명단.xlsx 로 꾸민다 (백업 원본은 그대로 둠).
- 머리글: 굵게, 남색 배경, 흰 글자
- 모든 셀 가운데 정렬
- 열 너비: 내용에 맞게
- 명단: 학과 → 학년 → 이름 오름차순 정렬
- 첫 행 고정
- '학과별 인원' 시트에 막대 차트
"""
from collections import Counter
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill

BASE = Path(__file__).parent
SRC = BASE / "참가자명단_백업.xlsx"
OUT = BASE / "참가자명단.xlsx"

HEAD_FONT = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="1F3864")  # 남색
CENTER = Alignment(horizontal="center", vertical="center")


def text_width(v):
    # 한글 등 넓은 글자는 2칸으로 계산
    return sum(2 if ord(ch) > 127 else 1 for ch in str(v if v is not None else ""))


def style(ws):
    for c in ws[1]:
        c.font = HEAD_FONT
        c.fill = HEAD_FILL
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = max(text_width(c.value) for c in col) + 3
    for row in ws.iter_rows():
        for c in row:
            c.alignment = CENTER
    ws.freeze_panes = "A2"


wb = load_workbook(SRC)
ws = wb["명단"]

# 학과 → 학년 → 이름 오름차순 ('미기재' 등 숫자가 아닌 학년은 맨 뒤)
head = [c.value for c in ws[1]]
di, gi, ni = head.index("학과"), head.index("학년"), head.index("이름")
rows = sorted(
    ws.iter_rows(min_row=2, values_only=True),
    key=lambda r: (str(r[di] or ""), (0, r[gi]) if isinstance(r[gi], (int, float)) else (1, 0), str(r[ni] or "")),
)
for i, r in enumerate(rows, start=2):
    for j, v in enumerate(r, start=1):
        ws.cell(i, j, v)

style(ws)

# 학과별 인원 (많은 순)
dept = ws[1].index(next(c for c in ws[1] if c.value == "학과"))
counts = Counter(r[dept] for r in ws.iter_rows(min_row=2, values_only=True) if r[dept])

cs = wb.create_sheet("학과별 인원")
cs.append(["학과", "인원"])
for name, n in counts.most_common():
    cs.append([name, n])
cs.append(["합계", sum(counts.values())])
style(cs)

n = len(counts)
chart = BarChart()
chart.type = "bar"  # 가로 막대: 긴 학과 이름이 잘 보임
chart.title = "학과별 인원"
chart.legend = None
chart.y_axis.title = "인원(명)"
chart.y_axis.majorUnit = 1
chart.x_axis.scaling.orientation = "maxMin"  # 많은 학과가 위로
chart.add_data(Reference(cs, min_col=2, min_row=1, max_row=n + 1), titles_from_data=True)
chart.set_categories(Reference(cs, min_col=1, min_row=2, max_row=n + 1))
chart.series[0].graphicalProperties.solidFill = "1F3864"
chart.width, chart.height = 18, 10
cs.add_chart(chart, "D2")

wb.save(OUT)
print(f"저장: {OUT}")
for name, c in counts.most_common():
    print(f"  {name}: {c}")
print(f"  합계: {sum(counts.values())}")
