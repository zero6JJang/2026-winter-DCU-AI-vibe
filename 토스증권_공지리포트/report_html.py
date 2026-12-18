"""notices.json으로 검색·필터가 되는 weekly_notice.html을 만든다."""
import json
import sys
from datetime import date

from detail import summarize
from report import HERE, SRC, extract_deadline

OUT = HERE / "weekly_notice.html"

PAGE = """<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>토스증권 공지 리포트</title>
<style>
:root{--bg:#f4f6f8;--card:#fff;--text:#191f28;--sub:#6b7684;--line:#e5e8eb;--accent:#3182f6;--accent-soft:#e8f3ff;--warn:#f04452;--warn-soft:#ffeeee;--gray-soft:#f2f4f6}
@media (prefers-color-scheme:dark){:root{--bg:#101215;--card:#1b1e23;--text:#e9ecef;--sub:#9aa4b0;--line:#2c3036;--accent:#4c9aff;--accent-soft:#1a2b45;--warn:#ff6b76;--warn-soft:#3a1d21;--gray-soft:#24282e}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:Pretendard,"Apple SD Gothic Neo","Malgun Gothic",system-ui,sans-serif;line-height:1.5}
.wrap{max-width:1080px;margin:0 auto;padding:40px 20px 64px}
header h1{margin:0 0 6px;font-size:28px;letter-spacing:-.02em}
header p{margin:0;color:var(--sub);font-size:14px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:24px 0}
.stat{background:var(--card);border-radius:16px;padding:18px 20px}
.stat b{display:block;font-size:26px;letter-spacing:-.02em}
.stat span{color:var(--sub);font-size:13px}
.panel{background:var(--card);border-radius:20px;padding:20px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.bar{display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin-bottom:12px}
.bar label{display:flex;flex-direction:column;gap:6px;font-size:13px;color:var(--sub);font-weight:600}
.bar .grow{flex:1;min-width:220px}
input,select{font:inherit;color:var(--text);background:var(--gray-soft);border:1px solid transparent;border-radius:10px;padding:10px 12px;outline:none;transition:border-color .15s,background .15s}
input:focus,select:focus{border-color:var(--accent);background:var(--card)}
#count{margin:4px 2px 12px;color:var(--sub);font-size:13px}
table{width:100%;border-collapse:collapse}
th{font-size:12px;color:var(--sub);font-weight:600;text-align:left;padding:10px 12px;border-bottom:1px solid var(--line)}
td{padding:14px 12px;border-bottom:1px solid var(--line);vertical-align:top;font-size:15px}
tbody tr{transition:background .15s}
tbody tr:hover{background:var(--gray-soft)}
tbody tr:last-child td{border-bottom:0}
td.date{color:var(--sub);white-space:nowrap;font-variant-numeric:tabular-nums}
td a{color:var(--text);text-decoration:none;font-weight:600}
td a:hover{color:var(--accent);text-decoration:underline}
td.sum{color:var(--sub);font-size:14px}
.badge{display:inline-block;white-space:nowrap;border-radius:999px;padding:3px 10px;font-size:12px;font-weight:600}
.badge.soon{background:var(--warn-soft);color:var(--warn)}
.badge.open{background:var(--accent-soft);color:var(--accent)}
.badge.past{background:var(--gray-soft);color:var(--sub);text-decoration:line-through}
.badge.none{color:var(--sub);font-weight:400;padding-left:0}
.badge.seen{background:var(--gray-soft);color:var(--sub);margin-left:6px;vertical-align:1px}
tr.viewed a{color:var(--sub);font-weight:500}
.empty{text-align:center;color:var(--sub);padding:40px 0}
.print-btn{margin-left:auto;font:inherit;font-weight:600;color:#fff;background:var(--accent);border:0;border-radius:10px;padding:10px 16px;cursor:pointer}
.print-only{display:none}
@page{size:A4;margin:14mm 12mm 16mm}
@media print{
  :root{--bg:#fff;--card:#fff;--text:#000;--sub:#444;--line:#bbb}
  body{font-size:10.5pt;-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .wrap{max-width:none;padding:0}
  .bar,#count,.print-btn,.badge.seen{display:none}
  .print-only{display:block}
  header{border-bottom:2px solid #000;padding-bottom:8px;margin-bottom:10px}
  header h1{font-size:18pt}
  .stats{gap:0;margin:0 0 10px;border:1px solid var(--line)}
  .stat{border-radius:0;padding:6px 10px;border-right:1px solid var(--line)}.stat:last-child{border-right:0}
  .stat b{font-size:14pt}
  .panel{padding:0;box-shadow:none;border-radius:0}
  table{font-size:9.5pt}
  thead{display:table-header-group}
  tr{break-inside:avoid}
  th{color:#000;background:#eee;border:1px solid var(--line);padding:5px 6px}
  td,td.sum,tbody tr:last-child td{border:1px solid var(--line);padding:5px 6px;font-size:9.5pt}
  td.date{width:68pt}
  td a{color:#000;font-weight:600}
  tr.viewed a{color:#000;font-weight:600}
  tbody tr:hover{background:none}
  .badge{padding:0;border-radius:0;background:none!important;font-weight:600}
  .badge.soon{color:#c00}.badge.open{color:#000}.badge.past{color:#777}
  .print-note{margin-top:8px;color:var(--sub);font-size:8.5pt}
}
@media screen and (max-width:720px){  /* screen 한정: A4 인쇄 폭(약 700px)에서 모바일 레이아웃이 켜지지 않게 */
  .stats{grid-template-columns:1fr 1fr 1fr}.stat{padding:14px}.stat b{font-size:20px}
  thead{display:none}table,tbody,tr,td{display:block}
  tr{padding:12px 4px;border-bottom:1px solid var(--line)}td{border:0;padding:2px 8px}
}
</style></head><body><div class="wrap">
<header>
  <h1>토스증권 공지 리포트</h1>
  <p>__TODAY__ 기준 · 출처 corp.tossinvest.com/notice (서비스 안내) · 고정 공지 제외</p>
</header>
<section class="stats" aria-label="요약">
  <div class="stat"><b id="s-total"></b><span>전체 공지</span></div>
  <div class="stat"><b id="s-week"></b><span>최근 7일 게시</span></div>
  <div class="stat"><b id="s-open"></b><span>남은 마감</span></div>
</section>
<section class="panel">
  <div class="bar">
    <label class="grow">검색<input id="q" type="search" placeholder="제목이나 요약으로 검색 (예: 해외주식)"></label>
    <label>마감일<select id="dl"><option value="">전체</option><option value="open">남은 마감</option><option value="y">마감 있음</option><option value="n">마감 없음</option></select></label>
    <label>게시 기간<select id="period"><option value="">전체</option><option value="7">최근 7일</option><option value="30">최근 30일</option><option value="90">최근 90일</option></select></label>
    <button class="print-btn" type="button" onclick="print()">인쇄 / PDF</button>
  </div>
  <p id="print-filter" class="print-only print-note"></p>
  <p id="count" aria-live="polite"></p>
  <table><thead><tr><th>게시일</th><th>제목</th><th>마감일</th><th>요약</th></tr></thead><tbody id="rows"></tbody></table>
</section>
</div>
<script>
const DATA = __DATA__;
const TODAY = new Date("__TODAY__");
const DAY = 864e5;
const $ = id => document.getElementById(id);
// 본 공지 기록: 이 브라우저의 localStorage에 {링크: 본 시각} 저장, 30일 지나면 '최근 본' 표시 안 함
const SEEN_KEY = "tossNoticeSeen";
const seen = JSON.parse(localStorage.getItem(SEEN_KEY) || "{}");
const seenAt = n => (Date.now() - (seen[n.url] || 0)) < 30 * DAY ? new Date(seen[n.url]) : null;
function markSeen(n) { seen[n.url] = Date.now(); localStorage.setItem(SEEN_KEY, JSON.stringify(seen)); render(); }
// 마감까지 남은 일수 (마감 없으면 null)
const left = n => n.deadline === "없음" ? null : (new Date(n.deadline.slice(0, 10).replaceAll(".", "-")) - TODAY) / DAY;
function badge(n) {
  const d = left(n), b = document.createElement("span");
  b.className = "badge " + (d === null ? "none" : d < 0 ? "past" : d <= 7 ? "soon" : "open");
  b.textContent = d === null ? "—" : d < 0 ? n.deadline : `${n.deadline} · D-${Math.round(d)}`;
  if (d === null) b.setAttribute("aria-label", "마감 없음");
  return b;
}
function render() {
  const q = $("q").value.trim().toLowerCase(), dl = $("dl").value, days = +$("period").value;
  const rows = DATA.filter(n => {
    const d = left(n);
    return (!q || (n.title + " " + n.summary).toLowerCase().includes(q)) &&
      (!dl || (dl === "open" ? d !== null && d >= 0 : (dl === "y") === (d !== null))) &&
      (!days || (TODAY - new Date(n.date)) / DAY <= days);
  });
  $("rows").replaceChildren(...rows.map(n => {
    const tr = document.createElement("tr");
    const a = Object.assign(document.createElement("a"), {href: n.url, target: "_blank", rel: "noopener", textContent: n.title});
    a.addEventListener("click", () => markSeen(n));
    a.addEventListener("auxclick", e => e.button === 1 && markSeen(n));  // 휠 클릭으로 연 경우
    const title = document.createElement("span"); title.append(a);
    const at = seenAt(n);
    if (at) {
      tr.className = "viewed";
      title.append(Object.assign(document.createElement("span"), {className: "badge seen", textContent: `최근 본 · ${at.getMonth() + 1}/${at.getDate()}`}));
    }
    [["date", n.date.replaceAll("-", ".")], ["", title], ["", badge(n)], ["sum", n.summary]].forEach(([cls, v]) => {
      const td = tr.insertCell(); td.className = cls;
      typeof v === "string" ? td.textContent = v : td.append(v);
    });
    return tr;
  }));
  if (!rows.length) $("rows").innerHTML = '<tr><td class="empty" colspan="4">조건에 맞는 공지가 없어요</td></tr>';
  $("count").textContent = `${rows.length}건 표시 · 전체 ${DATA.length}건`;
  // 인쇄물에 어떤 조건으로 뽑았는지 남김
  const sel = id => $(id).selectedOptions[0].text;
  $("print-filter").textContent = `인쇄 조건: 검색 ${$("q").value ? `"${$("q").value}"` : "없음"} · 마감일 ${sel("dl")} · 게시 기간 ${sel("period")} · ${rows.length}건 / 전체 ${DATA.length}건`;
}
$("s-total").textContent = DATA.length;
$("s-week").textContent = DATA.filter(n => (TODAY - new Date(n.date)) / DAY <= 7).length;
$("s-open").textContent = DATA.filter(n => (left(n) ?? -1) >= 0).length;
["q", "dl", "period"].forEach(id => $(id).addEventListener("input", render));
render();
</script></body></html>
"""


def main():
    if not SRC.exists():
        sys.exit("notices.json이 없습니다. collect.py를 먼저 실행하세요.")
    notices = sorted((n for n in json.loads(SRC.read_text(encoding="utf-8")) if not n["pinned"]),
                     key=lambda n: n["date"], reverse=True)
    data = [{"date": n["date"], "title": n["title"], "url": n["url"],
             "deadline": extract_deadline(n["contents"]), "summary": summarize(n["contents"])} for n in notices]
    # </script> 조기 종료 방지
    js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    OUT.write_text(PAGE.replace("__DATA__", js).replace("__TODAY__", date.today().isoformat()), encoding="utf-8")
    print(f"저장: {OUT}")


if __name__ == "__main__":
    main()
