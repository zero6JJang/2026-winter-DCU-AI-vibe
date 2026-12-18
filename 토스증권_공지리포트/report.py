"""notices.json에서 최근 공지 5개의 제목과 마감일을 뽑아 weekly_notice.md로 저장한다."""
import html
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "notices.json"
OUT = HERE / "weekly_notice.md"

KEYWORDS = ("마감", "종료", "까지", "기한")
DATE_RE = re.compile(
    r"(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일(?:\s*\([^)]*\))?"
    r"(?:\s*(오전|오후)?\s*(\d{1,2})시(?:\s*(\d{1,2})분)?)?"
)


def to_lines(contents):
    text = re.sub(r"</p>|<br\s*/?>|</li>|</tr>", "\n", contents)
    return [l.strip() for l in html.unescape(re.sub(r"<[^>]+>", "", text)).splitlines() if l.strip()]


def extract_deadline(contents):
    # shortcut: 마감 관련 단어가 있는 줄의 첫 날짜만 잡음, 형식이 다양해지면 규칙 추가
    for line in to_lines(contents):
        if not any(k in line for k in KEYWORDS):
            continue
        m = DATE_RE.search(line)
        if not m:
            continue
        y, mo, d, ampm, h, mi = m.groups()
        s = f"{y}.{int(mo):02d}.{int(d):02d}"
        if h:
            s += f" {ampm + ' ' if ampm else ''}{int(h)}:{int(mi or 0):02d}"
        return s
    return "없음"


def main():
    if not SRC.exists():
        sys.exit("notices.json이 없습니다. collect.py를 먼저 실행하세요.")
    notices = json.loads(SRC.read_text(encoding="utf-8"))
    latest = sorted((n for n in notices if not n["pinned"]), key=lambda n: n["date"], reverse=True)[:5]

    today = date.today()
    monday = (today - timedelta(days=today.weekday())).isoformat()
    this_week = sum(n["date"] >= monday for n in latest)

    rows = [
        f"| {i} | [{n['title']}]({n['url']}) | {n['date'].replace('-', '.')} | {extract_deadline(n['contents'])} |"
        for i, n in enumerate(latest, 1)
    ]
    md = "\n".join([
        f"# 토스증권 최근 공지사항 ({today.isoformat()} 기준)",
        "",
        "출처: https://corp.tossinvest.com/notice (서비스 안내 탭, 고정 공지 제외)",
        "",
        f"이번 주({monday}~) 게시된 공지: {this_week}개",
        "",
        "| # | 제목 | 게시일 | 마감일 |",
        "|---|---|---|---|",
        *rows,
        "",
    ])
    OUT.write_text(md, encoding="utf-8")
    print(f"저장: {OUT}")


def selftest():
    assert extract_deadline("<p>종료 일시: 2026년 12월 6일 23시 59분</p>") == "2026.12.06 23:59"
    assert extract_deadline("<p>마지막 매매는 2026년 12월 30일 오전 9시 50분까지입니다.</p>") == "2026.12.30 오전 9:50"
    # 실제 공지에서 연도가 <strong>2</strong><strong>026년 처럼 쪼개져 있던 경우
    assert extract_deadline("<p>마지막 매매는 <strong>2</strong><strong>026년 12월 30일 오전 9시 50분까지</strong></p>") == "2026.12.30 오전 9:50"
    assert extract_deadline("<p>2026년 12월 7일(월)부터 변경</p>") == "없음"
    assert extract_deadline("<p>신청은 2027년 1월 5일(화)까지</p>") == "2027.01.05"
    print("selftest ok")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
