"""05_edo.py — Euler para dy/dt = y + t²."""
import numpy as np

def euler(f, y0, t0, tf, h):
    t, y = t0, y0
    ts, ys = [t], [y]
    while t + h <= tf + 1e-12:
        y = y + h * f(t, y)
        t += h
        ts.append(t); ys.append(y)
    return ts, ys

if __name__ == "__main__":
    f = lambda t, y: y + t * t
    ts, ys = euler(f, 1.0, 0.0, 1.0, 0.1)
    print("t:", np.round(ts, 4))
    print("y:", np.round(ys, 6))
