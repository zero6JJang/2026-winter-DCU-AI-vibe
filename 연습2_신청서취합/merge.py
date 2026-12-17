"""신청서/*.xlsx 를 하나로 합쳐 신청서_취합.xlsx 로 저장한다.
- '전화번호' 열 이름은 '연락처'로 통일
- 빈 행은 버림
- 이름+연락처(숫자만 비교)가 같으면 중복: 처음 나온 행만 남김
- 버린 행은 '삭제된행' 시트에 사유와 함께 기록
원본 파일은 수정하지 않는다.
"""
import re
from pathlib import Path
from openpyxl import Workbook, load_workbook

BASE = Path(__file__).parent
SRC = BASE / "신청서"
OUT = BASE / "신청서_취합.xlsx"
COLS = ["이름", "학과", "학년", "연락처", "신청일"]
RENAME = {"전화번호": "연락처"}


def digits(s):
    return re.sub(r"\D", "", str(s or ""))


kept, removed, seen = [], [], {}

for f in sorted(SRC.glob("*.xlsx")):
    ws = load_workbook(f, data_only=True).active
    rows = list(ws.iter_rows(values_only=True))
    # 제목 행 찾기: '이름'으로 시작하는 첫 행 (20번처럼 큰 제목이 위에 있는 경우 대비)
    h = next(i for i, r in enumerate(rows) if r and r[0] == "이름")
    header = [RENAME.get(c, c) for c in rows[h]]
    idx = [header.index(c) for c in COLS]

    for rnum, r in enumerate(rows[h + 1:], start=h + 2):
        vals = [r[i] if i < len(r) else None for i in idx]
        src = [f.name, rnum]
        if all(v is None or str(v).strip() == "" for v in vals):
            removed.append(src + ["빈 행", ""] + vals)
            continue
        key = (str(vals[0]).strip(), digits(vals[3]))
        if key in seen:
            removed.append(src + ["중복", f"{seen[key][0]} {seen[key][1]}행과 같음"] + vals)
            continue
        seen[key] = src
        kept.append(vals + src)

wb = Workbook()
ws = wb.active
ws.title = "취합"
ws.append(COLS + ["원본파일", "원본행"])
for r in kept:
    ws.append(r)

ws2 = wb.create_sheet("삭제된행")
ws2.append(["원본파일", "원본행", "사유", "남긴 행"] + COLS)
for r in removed:
    ws2.append(r)

for s in (ws, ws2):
    s.freeze_panes = "A2"
    for col in s.columns:
        width = max(len(str(c.value or "")) for c in col)
        s.column_dimensions[col[0].column_letter].width = width * 1.8 + 2

wb.save(OUT)
blank = sum(r[2] == "빈 행" for r in removed)
dup = len(removed) - blank
print(f"저장: {OUT}")
for r in removed:
    print("  삭제:", r)
print()
print(f"원본 총 행 수: {len(kept) + len(removed)} (제목 행 제외, 빈 행 {blank}개 포함)")
print(f"중복 수: {dup}")
print(f"최종 인원: {len(kept)}")
