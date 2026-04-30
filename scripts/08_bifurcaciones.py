"""08_bifurcaciones.py — Raíz x* de r·x − x² = 0 para r dado."""
import numpy as np

if __name__ == "__main__":
    r = 0.5
    roots = [0.0, r]
    print(f"Para ẋ = r x − x² con r={r}, equilibrios x* ∈ {{0, {r}}}")
