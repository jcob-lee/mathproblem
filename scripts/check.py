"""변형 문제 정답 검산용 sympy 예시.

사용법: 문제마다 아래 형식으로 함수를 추가해 실행한다.
    python scripts/check.py
"""
import sympy as sp

x = sp.symbols("x")


def example_0000():
    # 예: f(x) = x^2 - 6x + 8 의 최솟값
    f = x**2 - 6*x + 8
    crit = sp.solve(sp.diff(f, x), x)
    return min(f.subs(x, c) for c in crit)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith(("example_", "p_")):
            if callable(fn):
                print(name, "=", fn())
