"""07_no_lineales.py — Lyapunov simbólico mínimo (sympy)."""
import sympy as sp

if __name__ == "__main__":
    x, y = sp.symbols("x y")
    V = x**2 + y**2
    fx = -y - x * (x**2 + y**2)
    gy = x - y * (x**2 + y**2)
    Vdot = sp.simplify(sp.diff(V, x) * fx + sp.diff(V, y) * gy)
    print("V̇ =", Vdot)
