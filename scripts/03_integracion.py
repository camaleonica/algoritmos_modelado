"""03_integracion.py — Newton-Cotes compuestas (ejemplo trapecio)."""
import numpy as np

def trapecio(f, a, b, n):
    h = (b - a) / n
    xs = [a + i * h for i in range(n + 1)]
    return h / 2 * (f(xs[0]) + f(xs[-1]) + 2 * sum(f(x) for x in xs[1:-1]))

if __name__ == "__main__":
    f = lambda x: np.sin(x)
    print("∫₀^π sin(x) dx (trapecio n=100) ≈", trapecio(f, 0, np.pi, 100))
