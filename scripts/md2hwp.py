"""problem.md(마크다운 + LaTeX) → 한글 .hwp 변환.

수식($...$, $$...$$)은 한글 수식 개체로 넣어 한글에서 바로 편집할 수 있다.
    pip install python-hwpx
    python scripts/md2hwp.py problems/0001-연속조건-넓이/problem.md
결과는 같은 폴더의 problem.hwp 로 저장된다. (두 번째 인자로 출력 경로 지정 가능)
"""
import re
import sys
from pathlib import Path

from hwpx import HwpxDocument
from hwpx.equation import latex_to_eqedit

BODY_PT = 11
INLINE = re.compile(r"(\$[^$]+\$|\*\*[^*]+\*\*|`[^`]+`)")


def add_inline(doc, p, text, size=BODY_PT, bold=False):
    """텍스트 한 줄을 일반 글자 / 굵은 글자 / 수식으로 나눠 문단에 붙인다."""
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("$"):
            doc.shapes.add_equation(latex_to_eqedit(part.strip("$")), paragraph=p, font_size=size)
        elif part.startswith("**"):
            add_inline(doc, p, part[2:-2], size, bold=True)
        elif part.startswith("`"):
            p.add_run(part[1:-1], size=size, bold=bold)
        else:
            p.add_run(part, size=size, bold=bold)


def convert(md_path: Path, out_path: Path):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    if lines and lines[0].strip() == "---":  # 앞머리(frontmatter) 건너뛰기
        end = lines.index("---", 1)
        lines = lines[end + 1:]

    doc = HwpxDocument.new()
    first = True
    for raw in lines:
        line = raw.strip()
        if not line or line in ("---", "</details>") or line.startswith("<details"):
            continue
        if line.startswith("검산:"):
            continue

        img = re.fullmatch(r"!\[[^\]]*\]\(([^)]+)\)", line)
        if img:
            src = md_path.parent / img.group(1)
            if src.exists():
                doc.add_picture(src.read_bytes(), src.suffix.lstrip(".").upper(),
                                width_mm=170, alignment="CENTER")
            continue

        heading = re.match(r"(#{1,3})\s+(.*)", line)
        if heading:
            if not first:
                doc.add_paragraph("")
            p = doc.add_paragraph("", include_run=False)
            add_inline(doc, p, heading.group(2), size={1: 16, 2: 13, 3: 12}[len(heading.group(1))], bold=True)
            first = False
            continue
        first = False

        if line.startswith("$$") and line.endswith("$$") and len(line) > 4:
            p = doc.add_paragraph("", include_run=False)
            p.add_run("        ")
            doc.shapes.add_equation(latex_to_eqedit(line[2:-2]), paragraph=p, font_size=BODY_PT)
            continue

        if line.startswith("- "):
            line = "• " + line[2:]
        p = doc.add_paragraph("", include_run=False)
        add_inline(doc, p, line)

    doc.save(out_path)
    return out_path


if __name__ == "__main__":
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix(".hwp")
    print("saved:", convert(src, dst))
