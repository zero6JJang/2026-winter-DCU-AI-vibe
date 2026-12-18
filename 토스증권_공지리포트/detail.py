"""notices.json에서 최근 공지 5개의 상세 정보를 notices_detail.csv로 저장한다."""
import csv
import json
import re
import sys

from report import HERE, SRC, extract_deadline, to_lines

OUT = HERE / "notices_detail.csv"
GREETINGS = ("안녕하세요", "토스증권입니다", "감사")


def summarize(contents, limit=80):
    # shortcut: 인사말을 건너뛴 본문 첫 문장을 잘라 쓰는 추출식 요약, 더 나은 요약이 필요하면 LLM으로 교체
    for line in to_lines(contents):
        line = re.sub(r"\s+", " ", line)
        if len(line) < 10 or any(g in line for g in GREETINGS):
            continue
        first = re.split(r"(?<=[.!?])\s", line, maxsplit=1)[0]
        return first if len(first) <= limit else first[: limit - 1] + "…"
    return ""


def main():
    if not SRC.exists():
        sys.exit("notices.json이 없습니다. collect.py를 먼저 실행하세요.")
    notices = json.loads(SRC.read_text(encoding="utf-8"))
    latest = sorted((n for n in notices if not n["pinned"]), key=lambda n: n["date"], reverse=True)[:5]
    # utf-8-sig: 엑셀에서 열어도 한글이 깨지지 않게
    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "게시일", "제목", "마감일", "요약", "링크"])
        for n in latest:
            w.writerow([n["id"], n["date"], n["title"], extract_deadline(n["contents"]), summarize(n["contents"]), n["url"]])
    print(f"저장: {OUT}")


if __name__ == "__main__":
    assert summarize("<p>안녕하세요. 토스증권입니다.</p><p>12월 7일부터 거래 시간이 바뀝니다. 아래를 확인하세요.</p>") == "12월 7일부터 거래 시간이 바뀝니다."
    main()
