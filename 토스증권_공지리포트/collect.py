"""토스증권 공지사항(서비스 안내)을 가져와 notices.json으로 저장한다."""
import json
import sys
import urllib.request
from pathlib import Path

# corp.tossinvest.com/notice 페이지가 내부적으로 부르는 API (categoryId 52 = 서비스 안내)
URL = "https://docs-api.tossinvest.com/api/v1/post/search?categoryId=52&searchTitleKeyword=&page=0&size=20&type=NOTICE"
OUT = Path(__file__).with_name("notices.json")


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.load(r)
        posts = data["result"]["list"]
    except Exception as e:  # 실패 시 기존 notices.json을 덮어쓰지 않고 종료코드 1로 끝내 report.py가 돌지 않게 함
        sys.exit(f"수집 실패: {e}")

    notices = [
        {
            "id": p["id"],
            "title": p["title"].strip(),
            "date": p["displayDt"][:10],
            "pinned": p.get("pinned", False),
            "contents": p["contents"],
            "url": f"https://corp.tossinvest.com/ko/post?type=notice&id={p['id']}&category=52",
        }
        for p in posts
    ]
    OUT.write_text(json.dumps(notices, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(notices)}개 공지 저장: {OUT}")


if __name__ == "__main__":
    main()
