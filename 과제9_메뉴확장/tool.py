"""업무 자동화 도구 — 번호를 골라 기능을 실행하는 메뉴

실행:  py tool.py

모든 기능은 같은 순서로 움직입니다.
  ① 무엇을 읽고 어디에 저장할지 '미리보기'를 보여준다
  ② y 를 입력해야 실제로 실행한다 (그 밖의 입력은 취소)

1, 2번은 기존 스크립트(연습2 merge.py, 연습3 make_docs.py)를 그대로 실행합니다.
3, 4번은 결과 파일 이름이 이미 있으면 덮어쓰지 않고 '이름 (1).확장자'로 저장합니다.
"""
import logging
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MERGE_PY = ROOT / "연습2_신청서취합" / "merge.py"
MAKE_DOCS_PY = ROOT / "연습3_문서생성" / "make_docs.py"
PDF_DEFAULT = ROOT / "연습3_문서생성" / "output" / "수료증_PDF"
SUMMARY_DEFAULT = ROOT / "연습4_PDF처리" / "보고서"

LINE = "-" * 50


# ---------- 공통 도우미 ----------

def ask(msg):
    """입력 받기. Ctrl+C / Ctrl+Z 로 끝내도 오류 없이 종료."""
    try:
        return input(msg).strip()
    except (EOFError, KeyboardInterrupt):
        print("\n종료합니다.")
        sys.exit(0)


def confirm():
    ans = ask("\n위 내용대로 실행할까요? (y = 실행 / 그 외 = 취소) > ").lower()
    if ans in ("y", "yes", "ㅛ"):  # 한글 자판 상태에서 y 를 누르면 'ㅛ'
        return True
    print("취소했습니다. 아무것도 바뀌지 않았습니다.")
    return False


def ask_folder(what, default):
    print(f"{what} 폴더를 입력하세요.")
    print("  · 그냥 Enter 를 누르면 기본 폴더를 씁니다:")
    print(f"    {default}")
    print("  · 탐색기에서 폴더를 이 창으로 끌어다 놓아도 됩니다.")
    raw = ask("폴더 > ").strip('"').strip("'")
    folder = Path(raw) if raw else default
    if not folder.is_dir():
        print(f"폴더를 찾을 수 없습니다: {folder}")
        return None
    return folder


def unique(path):
    """같은 이름이 있으면 '이름 (1).확장자', '이름 (2).확장자' …"""
    n = 1
    new = path
    while new.exists():
        new = path.with_name(f"{path.stem} ({n}){path.suffix}")
        n += 1
    return new


def need(module, pip_name):
    try:
        __import__(module)
        return True
    except ImportError:
        print(f"이 기능에는 '{pip_name}' 이 필요합니다. 아래 명령으로 설치한 뒤 다시 실행하세요.")
        print(f"  py -m pip install {pip_name}")
        return False


def run_script(script, *args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    print(LINE, flush=True)
    result = subprocess.run([sys.executable, str(script), *args], cwd=script.parent, env=env)
    print(LINE)
    print("완료했습니다." if result.returncode == 0 else f"오류로 멈췄습니다 (종료 코드 {result.returncode}).")


def pdf_files(folder):
    return sorted(folder.glob("*.pdf"), key=lambda p: p.stem)


# ---------- 1. 신청서 취합 ----------

def merge():
    src = MERGE_PY.parent / "신청서"
    out = MERGE_PY.parent / "신청서_취합.xlsx"
    files = sorted(src.glob("*.xlsx"))

    print("여러 개의 신청서 엑셀 파일을 하나로 합칩니다.")
    print("빈 행과 중복 신청(이름+연락처 같음)은 빼고, 뺀 행은 '삭제된행' 시트에 남깁니다.\n")
    print("[미리보기]")
    print(f"  읽을 폴더 : {src}")
    print(f"  신청서    : {len(files)}개 ({files[0].name} ~ {files[-1].name})" if files else "  신청서    : 0개")
    print(f"  저장 파일 : {out}")
    if out.exists():
        print("  ※ 저장 파일이 이미 있습니다. 실행하면 새 결과로 바뀝니다.")
    print("  원본 신청서는 바뀌지 않습니다.")

    if not files:
        print("\n합칠 신청서가 없어 멈춥니다.")
        return
    if confirm():
        run_script(MERGE_PY)


# ---------- 2. 수료증 일괄 생성 ----------

def make_docs():
    from openpyxl import load_workbook

    base = MAKE_DOCS_PY.parent
    src = base / "참가자명단.xlsx"
    out_dir = base / "output" / "수료증"
    rows = list(load_workbook(src, read_only=True)["명단"].iter_rows(values_only=True))
    i = rows[0].index("이름")
    names = [str(r[i]).strip() for r in rows[1:] if r[i]]

    print("참가자 명단의 한 사람마다 수료증 워드 파일(.docx)을 만듭니다.\n")
    print("[미리보기]")
    print(f"  명단      : {src.name} → {len(names)}명")
    print(f"  앞의 5명  : {', '.join(names[:5])} …")
    print(f"  템플릿    : templates/수료증_템플릿.docx")
    print(f"  저장 폴더 : {out_dir}")
    existing = len(list(out_dir.glob("*.docx"))) if out_dir.exists() else 0
    if existing:
        print(f"  ※ 이미 수료증 {existing}개가 있습니다. 같은 이름의 파일은 새로 만든 것으로 바뀝니다.")

    print("\n처음이라면 몇 명만 먼저 만들어 결과를 확인해 보세요.")
    n = ask(f"몇 명을 만들까요? (숫자 입력 / 그냥 Enter = 전체 {len(names)}명) > ")
    if n and not (n.isdigit() and int(n) > 0):
        print("숫자를 입력해야 합니다. 처음부터 다시 골라 주세요.")
        return
    print(f"→ {n + '명' if n else f'전체 {len(names)}명'}의 수료증을 만듭니다.")
    if confirm():
        run_script(MAKE_DOCS_PY, *([n] if n else []))


# ---------- 3. PDF 합치기 ----------

def merge_pdfs():
    if not need("pypdf", "pypdf"):
        return
    from pypdf import PdfWriter

    print("한 폴더 안의 PDF 들을 이름순(가나다순)으로 이어 붙여 PDF 하나로 만듭니다.")
    print("파일마다 책갈피가 생겨 원하는 문서로 바로 넘어갈 수 있습니다.\n")
    folder = ask_folder("합칠 PDF 가 있는", PDF_DEFAULT)
    if not folder:
        return
    files = pdf_files(folder)
    if not files:
        print("이 폴더에는 PDF 가 없습니다.")
        return
    out = unique(folder.parent / f"{folder.name}_전체.pdf")

    print("\n[미리보기] 이 순서대로 합칩니다.")
    for k, f in enumerate(files, 1):
        if k <= 5 or k > len(files) - 2:
            print(f"  {k:>3}. {f.name}")
        elif k == 6:
            print("       …")
    print(f"  총 {len(files)}개 → 저장 파일: {out}")

    if not confirm():
        return
    w = PdfWriter()
    for f in files:
        start = len(w.pages)
        w.append(str(f))
        w.add_outline_item(title=f.stem, page_number=start)
    w.write(out)
    print(f"완료했습니다. {len(files)}개 파일, {len(w.pages)}쪽 → {out}")


# ---------- 4. 문서 요약 ----------

HEADING = re.compile(r"^\d+\.\s+[^.]{1,15}$")  # '1. 개요' 같은 짧은 소제목


def summarize_pdf(path):
    from pypdf import PdfReader

    pages = [(p.extract_text() or "").splitlines() for p in PdfReader(str(path)).pages]
    title = pages[0][0].strip() if pages and pages[0] else path.stem
    body = []  # (쪽, 문장)
    for no, lines in enumerate(pages, 1):
        for k, line in enumerate(lines):
            line = line.strip()
            if not line or (no == 1 and k == 0) or line.startswith("※") or HEADING.match(line):
                continue
            body.append((no, line))
    numbers = [(no, s) for no, s in body if re.search(r"\d", s)]
    return title, len(pages), body[:3], numbers


def summarize():
    if not need("pypdf", "pypdf"):
        return

    print("한 폴더 안의 PDF 마다 '3줄 요약'과 '숫자가 나온 문장(쪽 번호 포함)'을 뽑아")
    print("마크다운 파일(.md) 하나로 저장합니다.")
    print("※ 규칙으로 뽑는 간이 요약입니다: 제목·안내문(※)·소제목을 뺀 첫 3문장을 씁니다.\n")
    folder = ask_folder("요약할 PDF 가 있는", SUMMARY_DEFAULT)
    if not folder:
        return
    files = pdf_files(folder)
    if not files:
        print("이 폴더에는 PDF 가 없습니다.")
        return
    out = unique(folder.parent / f"{folder.name}_요약.md")

    print("\n[미리보기]")
    for f in files:
        print(f"  · {f.name}")
    print(f"  총 {len(files)}개 → 저장 파일: {out}")

    if not confirm():
        return
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    md = [f"# {folder.name} 요약 (자동 생성)\n", f"대상: `{folder}` 의 PDF {len(files)}개\n"]
    for f in files:
        title, n_pages, top3, numbers = summarize_pdf(f)
        md.append(f"\n## {title}\n\n파일: `{f.name}` ({n_pages}쪽)\n\n**3줄 요약**\n")
        md += [f"{k}. {s}" for k, (_, s) in enumerate(top3, 1)]
        md.append("\n**숫자가 나온 문장**\n\n| 쪽 | 문장 |\n|---|---|")
        md += [f"| {no} | {s.replace('|', '/')} |" for no, s in numbers]
        print(f"  요약함: {f.name}")
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"완료했습니다. → {out}")


# ---------- 메뉴 ----------

MENU = {
    "1": ("신청서 취합 (merge)", merge),
    "2": ("수료증 일괄 생성 (make_docs)", make_docs),
    "3": ("PDF 합치기", merge_pdfs),
    "4": ("문서 요약", summarize),
}


def main():
    print("=" * 50)
    print(" 업무 자동화 도구")
    print(" 원하는 작업의 번호를 입력하고 Enter 를 누르세요.")
    print(" 실행 전에 항상 미리보기를 보여 주고, y 를 눌러야만 실행됩니다.")
    print("=" * 50)
    while True:
        print("\n업무 자동화 도구")
        for key, (name, _) in MENU.items():
            print(f"{key}. {name}")
        print("0. 종료")
        choice = ask("번호를 고르세요 > ")
        if not choice:
            continue
        if choice == "0":
            print("종료합니다.")
            break
        if choice not in MENU:
            print(f"'{choice}' 는 없는 번호입니다. 0~{len(MENU)} 중에서 골라 주세요.")
            continue
        name, func = MENU[choice]
        print(f"\n[{choice}. {name}]")
        try:
            func()
        except Exception as e:  # 한 기능이 실패해도 메뉴는 계속
            print(f"오류가 났습니다: {e}")
        ask("\nEnter 를 누르면 메뉴로 돌아갑니다...")


if __name__ == "__main__":
    main()
