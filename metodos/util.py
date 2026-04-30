"""
Utilidades compartidas: evaluación segura de expresiones, layout Plotly, colores.
"""
import math

import numpy as np


def safe_sqrt(z):
    """
    Raíz cuadrada para eval(): en Python 3.14, np.sqrt(x) con x<0 dentro de eval()
    puede terminar en KeyError '__import__'; devolvemos nan como en NumPy (dominio real).
    """
    z = float(z)
    if z < 0:
        return float("nan")
    return math.sqrt(z)


SAFE_NS = {
    "sin": np.sin,
    "cos": np.cos,
    "tan": np.tan,
    "exp": np.exp,
    "log": np.log,
    "log10": np.log10,
    "sqrt": safe_sqrt,
    "abs": np.abs,
    "pi": np.pi,
    "e": np.e,
    "ln": np.log,
    "arcsin": np.arcsin,
    "arccos": np.arccos,
    "arctan": np.arctan,
    "sinh": np.sinh,
    "cosh": np.cosh,
    "tanh": np.tanh,
    "__builtins__": {},
}

PLOTLY_LAYOUT = {
    "template": "plotly_dark",
    "paper_bgcolor": "#1C1B1F",
    "plot_bgcolor": "#1C1B1F",
    "autosize": True,
    "font": {"family": "DM Mono, monospace", "size": 11, "color": "#938F99"},
    "xaxis": {
        "gridcolor": "#2B2930",
        "zerolinecolor": "#49454F",
        "tickfont": {"color": "#6F6B78", "size": 10},
        "linecolor": "#2B2930",
    },
    "yaxis": {
        "gridcolor": "#2B2930",
        "zerolinecolor": "#49454F",
        "tickfont": {"color": "#6F6B78", "size": 10},
        "linecolor": "#2B2930",
    },
    "legend": {
        "bgcolor": "rgba(0,0,0,0)",
        "borderwidth": 0,
        "font": {"color": "#CAC4D0", "size": 10},
    },
    "margin": {"l": 44, "r": 16, "t": 36, "b": 40},
}


def plot_title(text: str) -> dict:
    """Título de figura Plotly (no usar clave title dentro de PLOTLY_LAYOUT: evita kwargs duplicados)."""
    return {"text": text, "font": {"color": "#938F99", "size": 11}, "x": 0.02}


COLOR_MAIN = "#9A82DB"
COLOR_ROOT = "#F2B8B8"
COLOR_ALT = "#A8D5A2"
COLOR_WARN = "#F5C17A"
COLOR_POINTS = "#D0BCFF"


def make_func(expr: str, var: str = "x"):
    """
    Convierte un string a función numérica de una variable.
    Soporta ^ como alternativa a **.
    """
    expr = expr.strip().replace("^", "**")
    try:

        def f(val):
            xv = float(val)
            local = {**SAFE_NS, var: xv}
            return float(eval(expr, local))

        f(1.0)
        return f
    except Exception as ex:
        raise ValueError(f"Función inválida '{expr}': {ex}") from ex


def make_func2(expr: str):
    """Función de dos variables f(x, y) para sistemas no lineales."""

    expr = expr.strip().replace("^", "**")
    try:

        def f(x, y):
            local = {**SAFE_NS, "x": float(x), "y": float(y)}
            return float(eval(expr, local))

        f(1.0, 1.0)
        return f
    except Exception as ex:
        raise ValueError(f"Función inválida '{expr}': {ex}") from ex


def make_func_edo(expr: str):
    """f(t, y) para dy/dt = f(t, y). Variables permitidas: t, y."""

    expr = expr.strip().replace("^", "**")
    try:

        def f(t, y):
            local = {**SAFE_NS, "t": float(t), "y": float(y)}
            return float(eval(expr, local))

        f(0.0, 1.0)
        return f
    except Exception as ex:
        raise ValueError(f"Función inválida '{expr}': {ex}") from ex


def make_func_exacta(expr: str):
    """Solución exacta y(t) como función de t."""

    expr = expr.strip().replace("^", "**")
    try:

        def y_exact(t):
            local = {**SAFE_NS, "t": float(t)}
            return float(eval(expr, local))

        y_exact(0.0)
        return y_exact
    except Exception as ex:
        raise ValueError(f"Expresión inválida '{expr}': {ex}") from ex


def deriv(f, x, h=1e-5):
    """Derivada numérica por diferencias centrales."""
    return (f(x + h) - f(x - h)) / (2 * h)


def error_response(msg: str):
    return {
        "ok": False,
        "resultado": None,
        "tabla": [],
        "grafico": None,
        "info": None,
        "error": msg,
        "pasos": [],
    }
