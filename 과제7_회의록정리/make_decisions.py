"""회의록/*.docx 의 '결정 사항'을 모아 결정사항정리.xlsx 로 저장한다.

회의록마다 결정 사항을 적은 형식이 달라서 세 가지 형식을 모두 읽는다.
  - 글머리표:   "내용 (담당: 이름, 기한: 11/10)"
  - 표:         | 결정 내용 | 담당자 | 기한 |
  - 번호 문단:  "1) 내용 / 담당 이름 / 12/20까지"
"결정된 사항이 없다" 는 0건으로 센다. 어느 형식에도 맞지 않는 줄이 있으면 경고를 출력한다.

기한에는 연도가 없어서, 회의 연도를 붙이고 회의 날짜보다 이르면 다음 해로 본다
(예: 2026-12-02 회의의 '3/06' → 2027-03-06).

사용법:  py make_decisions.py
"""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

BASE = Path(__file__).parent
SRC = BASE / "회의록"
OUT = BASE / "결정사항정리.xlsx"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

BULLET = re.compile(r"^(?P<내용>.+?)\s*\(담당:\s*(?P<담당>[^,]+?),\s*기한:\s*(?P<기한>\d{1,2}/\d{1,2})\)$")
NUMBERED = re.compile(r"^\d+\)\s*(?P<내용>.+?)\s*/\s*담당\s+(?P<담당>.+?)\s*/\s*(?P<기한>\d{1,2}/\d{1,2})\s*까지$")
NONE = re.compile(r"결정된 사항이 없")


def text(el):
    return "".join(t.text or "" for t in el.iter(W + "t")).strip()


def style(p):
    s = p.find(f"{W}pPr/{W}pStyle")
    return s.get(W + "val") if s is not None else ""


def to_date(md, meeting):
    m, d = map(int, md.split("/"))
    due = date(meeting.year, m, d)
    return due if due >= meeting else date(meeting.year + 1, m, d)


def read_minutes(path):
    body = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml")).find(W + "body")
    meeting, rows, kinds, unknown = None, [], set(), []
    in_section = False
    for el in body:
        tag = el.tag.replace(W, "")
        if tag == "p":
            t = text(el)
            if not meeting and (m := re.search(r"일시:\s*(\d{4})-(\d{2})-(\d{2})", t)):
                meeting = date(*map(int, m.groups()))
            if style(el).startswith("Heading"):
                in_section = bool(re.fullmatch(r"결정\s*사항", t))
                continue
            if not in_section or not t:
                continue
            if m := BULLET.match(t):
                kinds.add("글머리표")
            elif m := NUMBERED.match(t):
                kinds.add("번호 문단")
            elif NONE.search(t):
                kinds.add("결정 사항 없음")
                continue
            else:
                unknown.append(t)
                continue
            rows.append((m["내용"].strip(), m["담당"].strip(), m["기한"]))
        elif tag == "tbl" and in_section:
            kinds.add("표")
            trs = [[text(tc) for tc in tr.iter(W + "tc")] for tr in el.iter(W + "tr")]
            head = trs[0]
            i, j, k = (head.index(c) for c in ("결정 내용", "담당자", "기한"))
            rows += [(r[i], r[j], r[k]) for r in trs[1:] if any(r)]
    return meeting, [(c, who, to_date(md, meeting)) for c, who, md in rows], kinds, unknown


def main():
    files = sorted(SRC.glob("*.docx"))
    all_rows, counts, warned = [], [], False
    for f in files:
        meeting, rows, kinds, unknown = read_minutes(f)
        for t in unknown:
            print(f"  ⚠ {f.name}: 형식을 알 수 없는 줄 → {t}")
            warned = True
        all_rows += [(meeting, *r) for r in rows]
        counts.append((f.name, meeting, ", ".join(sorted(kinds)) or "결정 사항 칸 없음", len(rows)))

    all_rows.sort(key=lambda r: (r[3], r[0]))  # 기한 → 회의날짜

    wb = Workbook()
    ws = wb.active
    ws.title = "결정사항"
    ws.append(["회의날짜", "결정내용", "담당자", "기한"])
    for r in all_rows:
        ws.append(list(r))

    ws2 = wb.create_sheet("회의록별 건수")
    ws2.append(["회의록 파일", "회의날짜", "결정 사항 형식", "건수"])
    for r in counts:
        ws2.append(list(r))
    total = len(counts) + 2
    ws2.append(["합계", None, None, f"=SUM(D2:D{total - 1})"])

    thin = Side(style="thin", color="999999")
    for s, widths in ((ws, [12, 46, 16, 12]), (ws2, [26, 12, 18, 8])):
        for row in s.iter_rows():
            for c in row:
                c.border = Border(left=thin, right=thin, top=thin, bottom=thin)
                if isinstance(c.value, date):
                    c.number_format = "yyyy-mm-dd"
                    c.alignment = Alignment(horizontal="center")
        for c in s[1]:
            c.font = Font(bold=True)
            c.fill = PatternFill("solid", fgColor="DDEBF7")
            c.alignment = Alignment(horizontal="center")
        for col, w in zip("ABCD", widths):
            s.column_dimensions[col].width = w
        s.freeze_panes = "A2"
    for c in ws2[total]:
        c.font = Font(bold=True)
    for row in ws2.iter_rows(min_row=2, min_col=4, max_col=4):
        row[0].alignment = Alignment(horizontal="center")

    wb.save(OUT)

    print(f"저장: {OUT}")
    print(f"\n{'회의록':<24}{'형식':<14}건수")
    for name, _, kind, n in counts:
        print(f"{name:<26}{kind:<14}{n}")
    print(f"합계 {sum(c[3] for c in counts)}건 / 엑셀 행 {len(all_rows)}건")
    if warned:
        sys.exit(1)


if __name__ == "__main__":
    main()
