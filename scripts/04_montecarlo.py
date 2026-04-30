"""04_montecarlo.py — π por Monte Carlo."""
import numpy as np

if __name__ == "__main__":
    n = 10000
    rng = np.random.default_rng(42)
    x = rng.uniform(-1, 1, n)
    y = rng.uniform(-1, 1, n)
    dentro = np.sum(x * x + y * y <= 1)
    print(f"π ≈ {4 * dentro / n:.6f} (n={n})")
