"""
01_raices.py — Métodos de búsqueda de raíces (consola).
Modelado y Simulación · UADE 3.1.025 · Ing. Omar J. Cáceres

Ejecutar desde la carpeta modelado_app:
    python scripts/01_raices.py

Requiere: numpy, matplotlib, tabulate
"""

import numpy as np
import matplotlib.pyplot as plt
from tabulate import tabulate

plt.style.use("dark_background")
plt.rcParams.update({
    "figure.facecolor": "#141218",
    "axes.facecolor": "#1C1B1F",
    "axes.edgecolor": "#2B2930",
    "axes.labelcolor": "#E6E0E9",
    "xtick.color": "#6F6B78",
    "ytick.color": "#6F6B78",
    "grid.color": "#2B2930",
    "grid.linewidth": 0.5,
    "text.color": "#E6E0E9",
})

COLORES = {"curva": "#9A82DB", "raiz": "#F2B8B8", "iter": "#D0BCFF", "zero": "#49454F"}


def biseccion(f, a, b, tol=1e-3, max_iter=100):
    """Divide [a,b] donde f cambia de signo; error ≤ (b-a)/2^n."""
    if f(a) * f(b) >= 0:
        raise ValueError("Se requiere f(a)·f(b) < 0.")
    tabla = []
    aa, bb = float(a), float(b)
    for n in range(1, max_iter + 1):
        c = (aa + bb) / 2
        fc = f(c)
        err = abs(bb - aa) / 2
        tabla.append({"n": n, "c": c, "f(c)": fc, "error": err})
        if err < tol or fc == 0:
            break
        if f(aa) * fc < 0:
            bb = c
        else:
            aa = c
    return tabla[-1]["c"], tabla


def punto_fijo(g, x0, tol=1e-6, max_iter=100):
    """Itera x_{n+1} = g(x_n)."""
    x = float(x0)
    tabla = []
    for n in range(1, max_iter + 1):
        gx = g(x)
        err = abs(gx - x)
        tabla.append({"n": n, "x_n": x, "g(x_n)": gx, "error": err})
        if err < tol:
            return gx, tabla
        x = gx
    return tabla[-1]["g(x_n)"], tabla


def newton(f, x0, tol=1e-6, h=1e-5, max_iter=50):
    """Newton-Raphson con derivada numérica central."""
    x = float(x0)
    tabla = []
    for n in range(1, max_iter + 1):
        fx = f(x)
        df = (f(x + h) - f(x - h)) / (2 * h)
        if abs(df) < 1e-14:
            raise ValueError(f"f'(x)≈0 en x={x}")
        xn = x - fx / df
        tabla.append({"n": n, "x": x, "x_nuevo": xn})
        if abs(xn - x) < tol:
            return xn, tabla
        x = xn
    return x, tabla


if __name__ == "__main__":
    print("═" * 60)
    print("  01_raices.py — ejemplo: √x − cos(x) = 0 en [0,1]")
    print("═" * 60)

    f = lambda x: np.sqrt(x) - np.cos(x)
    raiz, tab = biseccion(f, 0, 1, tol=1e-3)
    print(tabulate([list(r.values()) for r in tab], headers=list(tab[0].keys()), tablefmt="grid", floatfmt=".8f"))
    print(f"\nRaíz (bisección) ≈ {raiz:.8f}\n")

    g = lambda x: np.exp(-x)
    r2, tab2 = punto_fijo(g, 1.0)
    print("Punto fijo g(x)=e^(-x), x0=1:")
    print(tabulate([list(r.values()) for r in tab2], headers=list(tab2[0].keys()), tablefmt="grid"))
    print(f"x* ≈ {r2:.10f}\n")

    fn = lambda x: x**3 - 2 * x - 5
    r3, tab3 = newton(fn, 1.5)
    print("Newton x³−2x−5, x0=1.5:")
    print(tabulate([list(r.values()) for r in tab3], headers=list(tab3[0].keys()), tablefmt="grid"))
    print(f"x* ≈ {r3:.8f}")

    xs = np.linspace(0, 2, 300)
    ys = [f(xx) for xx in xs]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(xs, ys, color=COLORES["curva"], lw=2, label="√x−cos x")
    ax.axhline(0, color=COLORES["zero"], ls="--")
    ax.scatter([raiz], [0], color=COLORES["raiz"], s=80, zorder=5)
    ax.set_title("Ejemplo consola — bisección")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()
