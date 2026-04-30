"""06_sistemas_lineales.py — Autovalores de A (2×2)."""
import numpy as np

if __name__ == "__main__":
    A = np.array([[-1.0, -1.0], [1.0, -1.0]])
    w, v = np.linalg.eig(A)
    print("λ =", w)
    print("τ =", np.trace(A), "Δ =", np.linalg.det(A))
