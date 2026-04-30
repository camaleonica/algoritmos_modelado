"""02_interpolacion.py — Ver guía en PROMPT_FINAL_CLAUDE_CODE.md (Lagrange, dif. finitas)."""
import numpy as np
from tabulate import tabulate

def lagrange(xs, ys, xp):
    n = len(xs)
    p = 0.0
    for i in range(n):
        li = 1.0
        for j in range(n):
            if j != i:
                li *= (xp - xs[j]) / (xs[i] - xs[j])
        p += ys[i] * li
    return p

if __name__ == "__main__":
    xs = np.array([0.0, 1.0, 2.0]); ys = np.array([1.0, 2.0, 5.0])
    xp = 1.5
    print(f"P({xp}) ≈ {lagrange(xs, ys, xp):.8f}")
