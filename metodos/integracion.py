"""
metodos/integracion.py — Integración Numérica Newton-Cotes (Módulo 3)
Materia: Modelado y Simulación · UADE 3.1.025 · Ing. Omar J. Cáceres

Endpoint: POST /api/integracion/calcular
"""

import numpy as np
import plotly.graph_objects as go
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional

from metodos.caceres_libro import pie_teoria
from metodos.util import SAFE_NS, plot_title

router = APIRouter()

PLOTLY_LAYOUT = {
    "template": "plotly_dark", "paper_bgcolor": "#1C1B1F", "plot_bgcolor": "#1C1B1F",
    "font": {"family": "DM Mono, monospace", "size": 11, "color": "#938F99"},
    "xaxis": {"gridcolor": "#2B2930", "zerolinecolor": "#49454F",
               "tickfont": {"color": "#6F6B78", "size": 10}, "linecolor": "#2B2930"},
    "yaxis": {"gridcolor": "#2B2930", "zerolinecolor": "#49454F",
               "tickfont": {"color": "#6F6B78", "size": 10}, "linecolor": "#2B2930"},
    "legend": {"bgcolor": "rgba(0,0,0,0)", "borderwidth": 0,
               "font": {"color": "#CAC4D0", "size": 10}},
    "margin": {"l": 44, "r": 16, "t": 36, "b": 40},
}
COLOR_MAIN = "#9A82DB"; COLOR_ROOT = "#F2B8B8"; COLOR_ALT = "#A8D5A2"
COLOR_WARN = "#F5C17A"; COLOR_POINTS = "#D0BCFF"


def make_func(expr: str, var: str = "x"):
    expr = expr.strip().replace("^", "**")
    try:
        def f(val):
            return float(eval(expr, {**SAFE_NS, var: float(val)}))
        f(1.0); return f
    except Exception as ex:
        raise ValueError(f"Función inválida '{expr}': {ex}")


class IntegracionInput(BaseModel):
    funcion: str
    a: float
    b: float
    n: int
    metodos: List[str] = ["trapecio", "rectangulo", "simpson13", "simpson38"]
    exacta: str = ""


# ── Reglas de integración compuestas ─────────────────────────────────────────
def _trapecio(f, a, b, n):
    """Regla del trapecio compuesta. Error: -(b-a)³/(12n²)·f''(ξ)"""
    h = (b - a) / n
    xs = [a + i*h for i in range(n+1)]
    s = f(xs[0]) + f(xs[-1]) + 2*sum(f(xi) for xi in xs[1:-1])
    return h/2 * s

def _rectangulo(f, a, b, n):
    """Regla del rectángulo punto medio compuesta."""
    h = (b - a) / n
    return h * sum(f(a + (i + 0.5)*h) for i in range(n))

def _simpson13(f, a, b, n):
    """Simpson 1/3 compuesta. n debe ser par. Exacta para polinomios ≤ grado 3."""
    if n % 2 != 0:
        n = n + 1  # ajustar automáticamente
    h = (b - a) / n
    xs = [a + i*h for i in range(n+1)]
    s = f(xs[0]) + f(xs[-1])
    s += 4 * sum(f(xs[i]) for i in range(1, n, 2))
    s += 2 * sum(f(xs[i]) for i in range(2, n-1, 2))
    return h/3 * s

def _simpson38(f, a, b, n):
    """Simpson 3/8 compuesta. n debe ser múltiplo de 3."""
    if n % 3 != 0:
        n = n + (3 - n % 3)  # ajustar automáticamente
    h = (b - a) / n
    xs = [a + i*h for i in range(n+1)]
    s = f(xs[0]) + f(xs[-1])
    for i in range(1, n):
        if i % 3 == 0:
            s += 2 * f(xs[i])
        else:
            s += 3 * f(xs[i])
    return 3*h/8 * s


@router.post("/calcular")
def calcular(data: IntegracionInput):
    try:
        f = make_func(data.funcion)
        a, b, n = data.a, data.b, data.n

        # Valor exacto si se proporcionó antiderivada
        exacto = None
        if data.exacta.strip():
            try:
                F = make_func(data.exacta)
                exacto = F(b) - F(a)
            except Exception:
                exacto = None

        metodos_map = {
            "trapecio": ("Trapecio", _trapecio),
            "rectangulo": ("Rectángulo medio", _rectangulo),
            "simpson13": ("Simpson 1/3", _simpson13),
            "simpson38": ("Simpson 3/8", _simpson38),
        }

        tabla = []
        resultados = {}
        for key in data.metodos:
            if key not in metodos_map:
                continue
            nombre, fn = metodos_map[key]
            try:
                valor = fn(f, a, b, n)
            except Exception as ex:
                valor = None
            if valor is not None:
                err_abs = abs(valor - exacto) if exacto is not None else None
                err_rel = (err_abs / abs(exacto) * 100) if exacto else None
                tabla.append({
                    "método": nombre,
                    "resultado": round(valor, 8),
                    "error_abs": round(err_abs, 8) if err_abs is not None else "—",
                    "error_%": round(err_rel, 4) if err_rel is not None else "—"
                })
                resultados[key] = valor

        # Gráfico: f(x) + áreas sombreadas
        x_plot = np.linspace(a, b, 500)
        y_plot = [f(xi) for xi in x_plot]

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=list(x_plot), y=y_plot, mode="lines",
                                 name="f(x)", line=dict(color=COLOR_MAIN, width=2.5), zorder=5))

        colors_area = [COLOR_MAIN, COLOR_ALT, COLOR_WARN, COLOR_ROOT]
        for idx, key in enumerate(data.metodos[:4]):
            if key not in resultados:
                continue
            col = colors_area[idx % len(colors_area)]
            xs_fill = list(np.linspace(a, b, 200))
            ys_fill = [f(xi) for xi in xs_fill]
            fig.add_trace(go.Scatter(
                x=[a] + xs_fill + [b, a],
                y=[0] + ys_fill + [0, 0],
                fill="toself", fillcolor=col,
                opacity=0.12, line=dict(color=col, width=0.5),
                name=f"área {metodos_map.get(key, (key,))[0]}"
            ))

        fig.add_hline(y=0, line_color="#49454F", line_width=1)
        fig.update_layout(**PLOTLY_LAYOUT, title=plot_title(f"∫f(x)dx = {data.funcion}  [{a}, {b}]"))

        info = f"Métodos calculados con n={n}."
        if exacto is not None:
            info += f" Valor exacto = {exacto:.6f}."

        # Pasos paso a paso
        h_trap = (b - a) / n
        pasos = pie_teoria("newton_cotes") + [
            "━━━ FUNDAMENTO TEÓRICO (libro · Newton–Cotes) ━━━",
            "Newton-Cotes: integración numérica por interpolación polinomial en subintervalos.",
            f"h = (b−a)/n = ({b}−{a})/{n} = {h_trap:.6f}",
            "",
            "Trapecio compuesto:  h/2·[f(x₀)+2f(x₁)+...+2f(x_{n-1})+f(xₙ)]  O(h²)",
            "Simpson 1/3 compuesto: h/3·[f(x₀)+4f(x₁)+2f(x₂)+...+f(xₙ)]   O(h⁴)  (n par)",
            "Simpson 3/8 compuesto: 3h/8·[f(x₀)+3f(x₁)+3f(x₂)+2f(x₃)+...]  O(h⁴)  (n=3k)",
            "Rectángulo medio:  h·[f(x₀+h/2)+f(x₁+h/2)+...]              O(h²)",
            "",
            "━━━ EJEMPLO CANÓNICO ━━━",
            "∫sin(x)dx de 0 a π, n=4, h=π/4≈0.7854",
            "Trapecio: h/2·[f(0)+2f(π/4)+2f(π/2)+2f(3π/4)+f(π)]",
            "        = 0.3927·[0+1.4142+2+1.4142+0] = 0.3927·4.8284 ≈ 1.8961",
            "Simpson 1/3: h/3·[0+4(0.7071)+2(1)+4(0.7071)+0] = 0.2618·7.6568 ≈ 2.0000 ✓",
            "Valor exacto: −cos(π)−(−cos(0)) = 1+1 = 2",
            "",
            "━━━ TU EJERCICIO ━━━",
            f"∫ {data.funcion} dx  de {a} a {b},  n={n}",
        ]
        for row in tabla:
            err_str = f"  err_abs={row['error_abs']}" if row.get("error_abs") != "—" else ""
            pasos.append(f"  {row['método']}: {row['resultado']:.8f}{err_str}")

        return {
            "ok": True,
            "resultado": {"resultados": resultados, "exacto": exacto},
            "tabla": tabla,
            "grafico": fig.to_dict(),
            "info": info,
            "error": None,
            "pasos": pasos,
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "resultado": None,
                "tabla": [], "grafico": None, "info": None, "pasos": []}
