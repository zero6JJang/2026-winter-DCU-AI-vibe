"""수료증_전체.pdf 에 쪽 번호 / '사본' 워터마크를 넣어 새 파일로 저장한다. 원본은 건드리지 않는다.

  수료증_전체_쪽번호.pdf   : 모든 쪽 아래 가운데에 '1/10' 형식 쪽 번호
  수료증_전체_사본.pdf     : 모든 쪽 가운데에 연한 회색 '사본' (비스듬히)
                             글자 '아래'에 깔아서 이름·내용 글자를 가리지 않는다.

사용법:
  py stamp.py           # 두 파일 모두 만들기
  py stamp.py --first   # 첫 쪽만 만들어 확인용 (파일 이름 끝에 _첫쪽확인)
"""
import io
import logging
import sys
from pathlib import Path

from fpdf import FPDF
from pypdf import PdfReader, PdfWriter

BASE = Path(__file__).parent
SRC = BASE / "수료증_전체.pdf"
FONT = "C:/Windows/Fonts/malgun.ttf"
logging.getLogger("fontTools").setLevel(logging.ERROR)  # 'MERG NOT subset' 무해한 경고 숨김

WM_TEXT = "사본"
WM_SIZE = 150          # pt
WM_GRAY = 215          # 0(검정)~255(흰색): 연한 회색
WM_ANGLE = 35          # 도, 왼쪽 아래 → 오른쪽 위
NUM_SIZE = 10
NUM_FROM_BOTTOM = 30   # pt, 쪽 번호의 아래 여백


def overlay(w, h, draw):
    """w×h pt 크기 한 쪽짜리 PDF를 fpdf로 그려 pypdf 페이지로 돌려준다."""
    pdf = FPDF(unit="pt", format=(w, h))
    pdf.set_auto_page_break(False)
    pdf.set_margin(0)
    pdf.add_font("malgun", fname=FONT)
    pdf.add_page()
    draw(pdf, w, h)
    return PdfReader(io.BytesIO(bytes(pdf.output()))).pages[0]


def draw_number(text):
    def draw(pdf, w, h):
        pdf.set_font("malgun", size=NUM_SIZE)
        pdf.set_text_color(80)
        pdf.set_xy(0, h - NUM_FROM_BOTTOM - NUM_SIZE)
        pdf.cell(w, NUM_SIZE, text, align="C")
    return draw


def draw_watermark(pdf, w, h):
    pdf.set_font("malgun", size=WM_SIZE)
    pdf.set_text_color(WM_GRAY)
    tw = pdf.get_string_width(WM_TEXT)
    with pdf.rotation(WM_ANGLE, x=w / 2, y=h / 2):
        pdf.text(w / 2 - tw / 2, h / 2 + WM_SIZE * 0.35, WM_TEXT)


def build(kind, out, pages):
    reader = PdfReader(SRC)
    writer = PdfWriter()
    total = len(reader.pages)
    for i in pages:
        page = writer.add_page(reader.pages[i])  # writer에 먼저 붙인 뒤 도장 찍기
        w, h = float(page.mediabox.width), float(page.mediabox.height)
        if kind == "num":
            page.merge_page(overlay(w, h, draw_number(f"{i + 1}/{total}")))
        else:
            page.merge_page(overlay(w, h, draw_watermark), over=False)  # 글자 아래에 깔기
    writer.write(out)
    print(f"저장: {out.name} ({len(pages)}쪽)")


def main():
    first = "--first" in sys.argv
    n = len(PdfReader(SRC).pages)
    pages = [0] if first else range(n)
    tag = "_첫쪽확인" if first else ""
    build("num", BASE / f"수료증_전체_쪽번호{tag}.pdf", pages)
    build("wm", BASE / f"수료증_전체_사본{tag}.pdf", pages)


if __name__ == "__main__":
    main()
