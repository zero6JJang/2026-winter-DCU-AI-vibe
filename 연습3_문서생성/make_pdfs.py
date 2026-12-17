"""output/수료증/*.docx → output/수료증_PDF/*.pdf
(Word·LibreOffice가 없어 fpdf2로 직접 그림: docx의 문단·가운데 정렬·굵게·글자 크기·용지·여백을 읽어 재현)
"""
import logging
import re
import zipfile
from html import unescape
from pathlib import Path
from fpdf import FPDF

logging.getLogger("fontTools").setLevel(logging.ERROR)  # 'MERG NOT subset' 무해한 경고 숨김

BASE = Path(__file__).parent
SRC_DIR = BASE / "output" / "수료증"
OUT_DIR = BASE / "output" / "수료증_PDF"
FONT = "C:/Windows/Fonts/malgun.ttf"
FONT_B = "C:/Windows/Fonts/malgunbd.ttf"

BASE_SIZE = 13      # Normal 스타일 13pt (sz=26)
LINE = 1.15 * 1.33  # 줄 간격 1.15 × 맑은 고딕 줄 높이 비율
AFTER = 10          # 문단 뒤 간격 10pt (after=200)


def twip(v):
    return int(v) / 20  # twip → pt


def render(docx, pdf_path):
    xml = zipfile.ZipFile(docx).read("word/document.xml").decode("utf-8")
    pg = re.search(r'<w:pgSz w:w="(\d+)" w:h="(\d+)"', xml)
    mar = dict(re.findall(r'w:(top|right|bottom|left)="(\d+)"', re.search(r"<w:pgMar[^>]*>", xml).group(0)))

    pdf = FPDF(unit="pt", format=(twip(pg[1]), twip(pg[2])))
    pdf.set_margins(twip(mar["left"]), twip(mar["top"]), twip(mar["right"]))
    pdf.set_auto_page_break(False)
    pdf.add_font("malgun", "", FONT)
    pdf.add_font("malgun", "B", FONT_B)
    pdf.add_page()

    for p in re.findall(r"<w:p/>|<w:p>.*?</w:p>", xml, re.S):
        text = unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)))
        sz = re.search(r'<w:sz w:val="(\d+)"', p)
        size = int(sz[1]) / 2 if sz else BASE_SIZE
        bold = "<w:b/>" in p
        align = "C" if 'w:jc w:val="center"' in p else "L"
        pdf.set_font("malgun", "B" if bold else "", size)
        pdf.cell(0, size * LINE, text, align=align, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(AFTER)
    pdf.output(pdf_path)


OUT_DIR.mkdir(parents=True, exist_ok=True)
docs = sorted(SRC_DIR.glob("*.docx"))
for d in docs:
    render(d, OUT_DIR / (d.stem + ".pdf"))
print(f"docx {len(docs)}개 → pdf {len(list(OUT_DIR.glob('*.pdf')))}개 ({OUT_DIR})")
