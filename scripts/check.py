"""변형 문제 정답 검산용 sympy 스크립트.

문제마다 p_<번호>_<변형> 함수를 추가하고 실행한다.
    python scripts/check.py
"""
import sympy as sp

x = sp.symbols("x", real=True)


def shift_area(g, T, root, upto):
    """0<=x<T 에서 f=g, f(x)=f(x-T)+a, f 연속.
    a 결정 후 S1(0~root), S2(root~T), S3(T~upto) 넓이 합을 반환."""
    a = sp.limit(g, x, T, "-") - g.subs(x, 0)
    S1 = sp.integrate(sp.Abs(g), (x, 0, root))
    S2 = sp.integrate(sp.Abs(g), (x, root, T))
    f_next = g.subs(x, x - T) + a
    S3 = sp.integrate(sp.Abs(f_next), (x, T, upto))
    S1, S2, S3 = (sp.nsimplify(sp.N(S, 30)) for S in (S1, S2, S3))
    return dict(a=a, S1=S1, S2=S2, S3=S3, total=S1 + S2 + S3)






def sphere_drop(R, H, r, n):
    """반지름 R, 높이 H 원기둥에 가득 찬 물에서 반지름 r 구 n개를 넣었다 뺀 뒤 물 높이."""
    removed = n * sp.Rational(4, 3) * sp.pi * r**3
    drop = sp.simplify(removed / (sp.pi * R**2))
    assert 2 * r <= H and r <= R, "구가 그릇에 들어가야 함"
    return dict(drop=drop, height=H - drop)




if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith(("example_", "p_")) and callable(fn):
            print(name, "=", fn())
