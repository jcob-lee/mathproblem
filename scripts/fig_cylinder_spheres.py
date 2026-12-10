"""원기둥 그릇 + 구 n개 그림 (0002 유형).

    python scripts/fig_cylinder_spheres.py R H r n out.png
그림 비율은 실제 치수와 비슷하게 하되 보기 좋게 보정한다.
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Circle, Polygon

WATER = "#d6ecf7"
EDGE = "#333333"


def draw(R, H, r, n, out):
    fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=300)
    ax.set_aspect("equal")
    ax.axis("off")

    # 원기둥: 반지름 1.6, 높이는 H/R 비율을 0.6~1.6 사이로 보정
    cw = 1.6
    ch = cw * min(max(H / R, 0.6), 1.6)
    ey = cw * 0.32                       # 타원의 세로 반지름
    cx, by = 0.0, 0.0                    # 아래 타원 중심
    ty = by + ch

    body = Polygon([(cx - cw, by), (cx - cw, ty), (cx + cw, ty), (cx + cw, by)],
                   closed=True, facecolor=WATER, edgecolor="none")
    ax.add_patch(body)
    ax.add_patch(Ellipse((cx, by), 2 * cw, 2 * ey, facecolor=WATER, edgecolor="none"))
    ax.add_patch(Ellipse((cx, ty), 2 * cw, 2 * ey, facecolor="#e9f5fb", edgecolor=EDGE, lw=1.2))
    ax.plot([cx - cw, cx - cw], [by, ty], color=EDGE, lw=1.2)
    ax.plot([cx + cw, cx + cw], [by, ty], color=EDGE, lw=1.2)
    # 아래 타원: 앞쪽 실선, 뒤쪽 점선
    import numpy as np
    t = np.linspace(np.pi, 2 * np.pi, 100)
    ax.plot(cx + cw * np.cos(t), by + ey * np.sin(t), color=EDGE, lw=1.2)
    t = np.linspace(0, np.pi, 100)
    ax.plot(cx + cw * np.cos(t), by + ey * np.sin(t), color=EDGE, lw=0.9, ls=(0, (3, 3)))

    # 밑면 반지름
    ax.plot([cx, cx + cw], [by, by], color=EDGE, lw=0.9, ls=(0, (3, 3)))
    ax.add_patch(Circle((cx, by), 0.04, color=EDGE))
    ax.text(cx + cw / 2, by + 0.08, f"{R} cm", ha="center", va="bottom", fontsize=11)

    # 높이 (오른쪽 점선 호)
    hx = cx + cw + 0.25
    ax.annotate("", xy=(hx, by), xytext=(hx, ty),
                arrowprops=dict(arrowstyle="-", ls=(0, (2, 2)), color=EDGE, lw=0.9,
                                connectionstyle="arc3,rad=-0.25"))
    ax.text(hx + 0.35, (by + ty) / 2, f"{H} cm", ha="left", va="center", fontsize=11)

    # 구 n개: 원기둥 오른쪽에 배치, 반지름은 원기둥과 비례(보정)
    sr = max(min(cw * r / R, 0.75), 0.4)
    gx = cx + cw + 1.9
    spots = [(gx, ty - 0.1), (gx + 2.6 * sr, ty - 1.1 * sr), (gx + 0.9 * sr, ty - 2.6 * sr),
             (gx + 3.1 * sr, ty - 2.7 * sr), (gx - 0.3 * sr, ty - 4.6 * sr)][:n]
    for i, (x, y) in enumerate(spots):
        ax.add_patch(Circle((x, y), sr, facecolor="white", edgecolor=EDGE, lw=1.2))
        tt = np.linspace(np.pi, 2 * np.pi, 60)
        ax.plot(x + sr * np.cos(tt), y + 0.3 * sr * np.sin(tt), color=EDGE, lw=0.8)
        tt = np.linspace(0, np.pi, 60)
        ax.plot(x + sr * np.cos(tt), y + 0.3 * sr * np.sin(tt), color=EDGE, lw=0.6, ls=(0, (2, 2)))
        ax.add_patch(Circle((x, y), 0.035, color=EDGE))
        if i == 0:
            ex, ey2 = x + sr * np.cos(np.radians(35)), y + sr * np.sin(np.radians(35))
            ax.plot([x, ex], [y, ey2], color=EDGE, lw=0.9)
            ax.text(ex + 0.06, ey2 + 0.04, f"{r} cm", ha="left", va="bottom", fontsize=11)

    # 넣는 화살표
    ax.add_patch(FancyArrowPatch((spots[0][0] - sr * 0.9, spots[0][1] + sr * 0.6), (cx + 0.3, ty + ey * 0.6),
                                 connectionstyle="arc3,rad=0.35", arrowstyle="-|>", mutation_scale=14,
                                 color="#d6337a", lw=2))

    xs = [cx - cw - 0.2, max(x for x, _ in spots) + sr + 1.2]
    ys = [by - ey - 0.2, max(ty + ey + 0.9, max(y for _, y in spots) + sr + 0.2)]
    ys[0] = min(ys[0], min(y for _, y in spots) - sr - 0.2)
    ax.set_xlim(*xs)
    ax.set_ylim(*ys)
    fig.savefig(out, bbox_inches="tight", pad_inches=0.05, facecolor="white")


if __name__ == "__main__":
    R, H, r, n = map(int, sys.argv[1:5])
    draw(R, H, r, n, sys.argv[5])
