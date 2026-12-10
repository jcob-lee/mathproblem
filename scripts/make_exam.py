"""문제 파일들을 모아 한글 시험지(.hwp)를 만든다.

앞쪽: 학생용 시험지 (문제와 선택지만, 풀이 공간 포함)
뒤쪽: 교사용 (새 페이지에서 시작) 빠른 정답표 → 문항별 출처·변형 내용·정답·풀이
용지: A4, 2단(가운데 구분선), 여백 모두 5mm

인쇄할 때 페이지 범위를 골라 학생용만, 또는 교사용만 뽑을 수 있다.

사용 예:
    python scripts/make_exam.py problems/0001-*/problem.md -o exams/시험지.hwp --title "정적분의 활용 평가"
    python scripts/make_exam.py problems/0001-*/problem.md --only 변형      # 변형 문항만
    python scripts/make_exam.py ... --per-column 2                         # 한 단에 두 문항
    python scripts/make_exam.py ... --hwpx                                 # .hwpx 파일로 저장
    python scripts/make_exam.py ... --part student                         # 학생용만 담은 파일
"""
import argparse
import re
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from md2hwp import add_inline  # noqa: E402

from hwpx import HwpxDocument  # noqa: E402

warnings.filterwarnings("ignore", message="Saving as .hwp")

TEACHER_ONLY = ("**바뀐 점:**", "**출처:**")
MM = 7200 / 25.4          # HWPUNIT per mm
PIC_MM = 90               # 2단 기준 그림 너비


def parse(md_path: Path):
    """problem.md → [{id, label, meta, problem, solution, answer, base}]"""
    text = md_path.read_text(encoding="utf-8")
    pid = (re.search(r'^id:\s*"?(\w+)"?', text, re.M) or [None, md_path.parent.name])[1]
    if text.startswith("---"):
        text = text.split("---", 2)[2]
    items = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        label, body = block.split("\n", 1)
        body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
        head, _, tail = body.partition("<details>")
        sol = tail.split("</details>", 1)[0]
        sol = re.sub(r"<summary>.*?</summary>", "", sol)
        problem, meta = [], []
        for line in head.splitlines():
            line = line.strip()
            if not line or line == "---" or line.startswith("# "):
                continue
            (meta if line.startswith(TEACHER_ONLY) else problem).append(line)
        solution = [l.strip() for l in sol.splitlines() if l.strip()]
        answer = next((l.replace("**정답:**", "").strip() for l in solution if l.startswith("**정답:**")), "")
        items.append(dict(id=pid, label=label.strip(), meta=meta, problem=problem,
                          solution=[l for l in solution if not l.startswith("**정답:**")],
                          answer=answer, base=md_path.parent))
    return items


def para(doc, text="", size=11, bold=False, page_break=False, column_break=False):
    p = doc.add_paragraph("", include_run=False, para_pr_id_ref=0)  # 양쪽 정렬 고정
    if page_break:
        p.page_break = True
    elif column_break:
        p.column_break = True
    if text:
        add_inline(doc, p, text, size=size, bold=bold)
    else:
        p.add_run("")
    return p


def write_lines(doc, lines, base):
    for line in lines:
        img = re.fullmatch(r"!\[[^\]]*\]\(([^)]+)\)", line)
        if img:
            src = base / img.group(1)
            if src.exists():
                doc.add_picture(src.read_bytes(), src.suffix.lstrip(".").upper(), width_mm=PIC_MM, para_pr_id_ref=0)
            continue
        if line.startswith("$$") and line.endswith("$$"):
            line = "        $" + line[2:-2] + "$"
        elif line.startswith("- "):
            line = "• " + line[2:]
        elif line.startswith("①") and "④" in line:
            # 선택지: 문제와 한 줄 띄우고 ①②③ / ④⑤ 두 줄로
            first, second = line.split("④", 1)
            para(doc)
            para(doc, first.rstrip())
            para(doc, "④" + second)
            continue
        para(doc, line)


def setup_page(doc, margin_mm, gap_mm):
    m = round(margin_mm * MM)
    doc.page.set_margins(left=m, right=m, top=m, bottom=m, header=m, footer=m, gutter=0)
    doc.page.set_columns(2, same_gap=round(gap_mm * MM), separator_type="SOLID", separator_width_mm=0.12)


def build(items, out, title, per_column, part, work_lines, margin_mm=5, gap_mm=8):
    doc = HwpxDocument.new()
    setup_page(doc, margin_mm, gap_mm)
    first_page = True

    if part in ("all", "student"):
        para(doc, title, size=16, bold=True)
        para(doc, "이름 ______________")
        para(doc)
        for n, it in enumerate(items, 1):
            new_col = per_column and n > 1 and (n - 1) % per_column == 0
            p = para(doc, column_break=new_col)
            p.add_run(f"{n}. ", bold=True)
            if it["problem"]:
                add_inline(doc, p, it["problem"][0])
            write_lines(doc, it["problem"][1:], it["base"])
            for _ in range(work_lines):
                para(doc)
        first_page = False

    if part in ("all", "teacher"):
        para(doc, f"[교사용] {title} 정답 및 해설", size=16, bold=True, page_break=not first_page)
        para(doc)
        para(doc, "빠른 정답", size=12, bold=True)
        para(doc, "    ".join(f"{n}. {it['answer'] or '-'}" for n, it in enumerate(items, 1)))
        for n, it in enumerate(items, 1):
            para(doc)
            para(doc, f"{n}번  ({it['id']} {it['label']})", size=12, bold=True)
            write_lines(doc, it["meta"], it["base"])
            para(doc, f"**정답:** {it['answer']}")
            write_lines(doc, it["solution"], it["base"])

    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)  # 다시 만들 때 이전 시험지를 교체
    doc.save(out)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=Path, help="problem.md 파일들 (순서대로 번호가 매겨짐)")
    ap.add_argument("-o", "--out", type=Path, default=Path("exams/시험지.hwp"))
    ap.add_argument("--title", default="수학 평가")
    ap.add_argument("--only", help="라벨에 이 글자가 들어간 문항만 (예: 변형, 원본, 숫자)")
    ap.add_argument("--per-column", type=int, default=1, help="한 단당 문항 수 (0이면 이어서 배치)")
    ap.add_argument("--work-lines", type=int, default=0, help="문항 아래 추가 빈 줄 수")
    ap.add_argument("--margin", type=float, default=5, help="용지 여백 mm (위·아래·왼·오른·머리말·꼬리말)")
    ap.add_argument("--gap", type=float, default=8, help="단 사이 간격 mm")
    ap.add_argument("--hwpx", action="store_true", help=".hwp 대신 .hwpx로 저장")
    ap.add_argument("--part", choices=["all", "student", "teacher"], default="all")
    a = ap.parse_args()

    items = [it for f in a.files for it in parse(f)]
    if a.only:
        items = [it for it in items if a.only in it["label"]]
    if not items:
        sys.exit("선택된 문항이 없습니다.")
    out = a.out.with_suffix(".hwpx") if a.hwpx else a.out
    out = build(items, out, a.title, a.per_column, a.part, a.work_lines, a.margin, a.gap)
    print(f"saved: {out}, {len(items)}문항")


if __name__ == "__main__":
    main()
