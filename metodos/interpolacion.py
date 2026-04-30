"""
metodos/interpolacion.py — Interpolación y Diferencias Finitas (Módulo 2)
Materia: Modelado y Simulación · UADE 3.1.025 · Ing. Omar J. Cáceres

Endpoints:
  POST /api/interpolacion/lagrange
  POST /api/interpolacion/diferencias_finitas
  POST /api/interpolacion/derivar_tabla
"""

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional

from metodos.caceres_libro import pie_teoria
from metodos.util import SAFE_NS, plot_title

router = APIRouter()

PLOTLY_LAYOUT = {
    "template": "plotly_dark",
    "paper_bgcolor": "#1C1B1F",
    "plot_bgcolor": "#1C1B1F",
    "font": {"family": "DM Mono, monospace", "size": 11, "color": "#938F99"},
    "xaxis": {"gridcolor": "#2B2930", "zerolinecolor": "#49454F",
               "tickfont": {"color": "#6F6B78", "size": 10}, "linecolor": "#2B2930"},
    "yaxis": {"gridcolor": "#2B2930", "zerolinecolor": "#49454F",
               "tickfont": {"color": "#6F6B78", "size": 10}, "linecolor": "#2B2930"},
    "legend": {"bgcolor": "rgba(0,0,0,0)", "borderwidth": 0,
               "font": {"color": "#CAC4D0", "size": 10}},
    "margin": {"l": 44, "r": 16, "t": 36, "b": 40},
}
COLOR_MAIN = "#9A82DB"
COLOR_ROOT = "#F2B8B8"
COLOR_ALT  = "#A8D5A2"
COLOR_WARN = "#F5C17A"
COLOR_POINTS = "#D0BCFF"


def make_func(expr: str, var: str = "x"):
    expr = expr.strip().replace("^", "**")
    try:
        def f(val):
            local = {**SAFE_NS, var: float(val)}
            return float(eval(expr, local))
        f(1.0)
        return f
    except Exception as ex:
        raise ValueError(f"Función inválida '{expr}': {ex}")


# ── Modelos ───────────────────────────────────────────────────────────────────
class LagrangeInput(BaseModel):
    x_datos: List[float]
    y_datos: List[float]
    x_eval: float

class DiferenciasInput(BaseModel):
    funcion: str
    x: float
    h: float = 0.01

class DerivTablaInput(BaseModel):
    t_datos: List[float]
    x_datos: List[float]


# ── Endpoint 1: Lagrange ──────────────────────────────────────────────────────
@router.post("/lagrange")
def lagrange(data: LagrangeInput):
    try:
        xs = np.array(data.x_datos)
        ys = np.array(data.y_datos)
        n = len(xs)
        if n != len(ys):
            return {"ok": False, "error": "x_datos e y_datos deben tener la misma longitud.",
                    "resultado": None, "tabla": [], "grafico": None, "info": None, "pasos": []}
        xp = data.x_eval

        # Calcular cada L_i(xp) y su contribución
        tabla = []
        P = 0.0
        for i in range(n):
            Li = 1.0
            for j in range(n):
                if j != i:
                    Li *= (xp - xs[j]) / (xs[i] - xs[j])
            contrib = float(ys[i]) * Li
            P += contrib
            tabla.append({
                "i": i,
                "x_i": round(float(xs[i]), 6),
                "y_i": round(float(ys[i]), 6),
                "L_i(x)": round(Li, 8),
                "y_i·L_i": round(contrib, 8)
            })

        # Curva del polinomio
        x_min, x_max = min(xs), max(xs)
        margen = (x_max - x_min) * 0.2
        x_plot = np.linspace(x_min - margen, x_max + margen, 400)

        def P_eval(xv):
            total = 0.0
            for i in range(n):
                Li = 1.0
                for j in range(n):
                    if j != i:
                        Li *= (xv - xs[j]) / (xs[i] - xs[j])
                total += ys[i] * Li
            return total

        y_plot = [P_eval(xv) for xv in x_plot]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=list(x_plot), y=y_plot,
            mode="lines", name="P(x) Lagrange",
            line=dict(color=COLOR_MAIN, width=2)
        ))
        fig.add_trace(go.Scatter(
            x=list(xs), y=list(ys),
            mode="markers", name="puntos datos",
            marker=dict(color=COLOR_POINTS, size=8, symbol="circle")
        ))
        fig.add_trace(go.Scatter(
            x=[xp], y=[P],
            mode="markers", name=f"P({xp:.4f}) = {P:.6f}",
            marker=dict(color=COLOR_ROOT, size=10, symbol="star")
        ))
        fig.add_vline(x=xp, line_color=COLOR_ROOT, line_width=1, line_dash="dot")
        fig.update_layout(**PLOTLY_LAYOUT, title=plot_title(f"Lagrange — P({xp}) = {P:.6f}"))

        pasos = pie_teoria("lagrange") + [
            "━━━ FUNDAMENTO TEÓRICO (libro · Lagrange) ━━━",
            "Polinomio de Lagrange: P(x) = Σᵢ yᵢ·Lᵢ(x)",
            "Lᵢ(x) = ∏_{j≠i} (x−xⱼ)/(xᵢ−xⱼ)  (base de Lagrange)",
            "Pasa exactamente por todos los (xᵢ, yᵢ).",
            "",
            "━━━ EJEMPLO CANÓNICO ━━━",
            "x: [0,1,2], y: [1,2,5], evaluar en x=1.5",
            "L₀(1.5)=(1.5−1)(1.5−2)/((0−1)(0−2))=(0.5)(−0.5)/2=−0.125",
            "L₁(1.5)=(1.5−0)(1.5−2)/((1−0)(1−2))=(1.5)(−0.5)/(−1)= 0.750",
            "L₂(1.5)=(1.5−0)(1.5−1)/((2−0)(2−1))=(1.5)( 0.5)/2  = 0.375",
            "P(1.5) = 1(−0.125)+2(0.750)+5(0.375) = −0.125+1.500+1.875 = 3.250",
            "",
            "━━━ TU EJERCICIO ━━━",
            f"xᵢ = {list(xs)},  yᵢ = {list(ys)},  evaluar en x={xp}",
        ]
        for row in tabla:
            pasos.append(
                f"L_{row['i']}({xp})={row['L_i(x)']:.8f}  →  y_{row['i']}·L_{row['i']}={row['y_i·L_i']:.8f}"
            )
        pasos.append(f"P({xp}) = {P:.8f}")

        return {
            "ok": True,
            "resultado": round(P, 8),
            "tabla": tabla,
            "grafico": fig.to_dict(),
            "info": f"P({xp}) = {P:.8f}  (polinomio de grado {n-1})",
            "error": None,
            "pasos": pasos,
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "resultado": None,
                "tabla": [], "grafico": None, "info": None, "pasos": []}


# ── Endpoint 2: Diferencias finitas sobre función ─────────────────────────────
@router.post("/diferencias_finitas")
def diferencias_finitas(data: DiferenciasInput):
    try:
        f = make_func(data.funcion)
        x, h = data.x, data.h
        fx = f(x)
        fxph = f(x + h)
        fxmh = f(x - h)
        fxp2h = f(x + 2*h)

        # Fórmulas de diferencias
        d_adelante  = (fxph - fx) / h
        d_atras     = (fx - fxmh) / h
        d_central   = (fxph - fxmh) / (2 * h)
        d2_central  = (fxph - 2*fx + fxmh) / h**2

        tabla = [
            {"fórmula": "f'_adelante",  "valor": round(d_adelante, 8),
             "expresión": "[ f(x+h) - f(x) ] / h",       "orden": "O(h)"},
            {"fórmula": "f'_atrás",     "valor": round(d_atras, 8),
             "expresión": "[ f(x) - f(x-h) ] / h",        "orden": "O(h)"},
            {"fórmula": "f'_central",   "valor": round(d_central, 8),
             "expresión": "[ f(x+h) - f(x-h) ] / (2h)",  "orden": "O(h²)"},
            {"fórmula": "f''_central",  "valor": round(d2_central, 8),
             "expresión": "[ f(x+h) - 2f(x) + f(x-h) ] / h²", "orden": "O(h²)"},
        ]

        # Gráfico: función + punto + tangente estimada
        margen = max(abs(x) * 0.5, 2.0)
        x_plot = np.linspace(x - margen, x + margen, 400)
        try:
            y_plot = [f(xi) for xi in x_plot]
        except Exception:
            y_plot = [0] * len(x_plot)

        tang_x = [x - margen*0.3, x + margen*0.3]
        tang_y = [fx + d_central * (xi - x) for xi in tang_x]

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=list(x_plot), y=y_plot, mode="lines",
                                 name="f(x)", line=dict(color=COLOR_MAIN, width=2)))
        fig.add_trace(go.Scatter(x=tang_x, y=tang_y, mode="lines",
                                 name=f"tangente x={x}",
                                 line=dict(color=COLOR_ALT, width=1.5, dash="dash")))
        fig.add_trace(go.Scatter(x=[x], y=[fx], mode="markers",
                                 name=f"f({x})={fx:.4f}",
                                 marker=dict(color=COLOR_ROOT, size=9)))
        fig.update_layout(
            **PLOTLY_LAYOUT,
            title=plot_title(f"Diferencias finitas: f(x)={data.funcion}, x={x}, h={h}"),
        )

        pasos = pie_teoria("dif_finitas") + [
            "━━━ FUNDAMENTO TEÓRICO (libro · diferencias finitas) ━━━",
            "Diferencias finitas (expansión de Taylor):",
            "f'_adelante  = [f(x+h)−f(x)]/h                      O(h)",
            "f'_atrás     = [f(x)−f(x−h)]/h                      O(h)",
            "f'_central   = [f(x+h)−f(x−h)]/(2h)                 O(h²)",
            "f''_central  = [f(x+h)−2f(x)+f(x−h)]/h²             O(h²)",
            "",
            "━━━ EJEMPLO CANÓNICO ━━━",
            "f(x)=sin(x), x=π/4≈0.7854, h=0.1",
            "f(x)   = sin(0.7854) = 0.70711",
            "f(x+h) = sin(0.8854) = 0.77451",
            "f(x−h) = sin(0.6854) = 0.63439",
            "f'_central = (0.77451−0.63439)/(0.2) = 0.70060  (exacta cos(π/4)=0.70711)",
            "",
            "━━━ TU EJERCICIO ━━━",
            f"f(x) = {data.funcion},  x = {x},  h = {h}",
            f"f(x)   = {fx:.8f}",
            f"f(x+h) = {fxph:.8f}",
            f"f(x−h) = {fxmh:.8f}",
            f"f'_adelante  = {d_adelante:.8f}",
            f"f'_atrás     = {d_atras:.8f}",
            f"f'_central   = {d_central:.8f}",
            f"f''_central  = {d2_central:.8f}",
        ]

        return {
            "ok": True,
            "resultado": {"f'_central": round(d_central, 8), "f''_central": round(d2_central, 8)},
            "tabla": tabla,
            "grafico": fig.to_dict(),
            "info": f"f'(x) ≈ {d_central:.6f}  f''(x) ≈ {d2_central:.6f}  [h={h}]",
            "error": None,
            "pasos": pasos,
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "resultado": None,
                "tabla": [], "grafico": None, "info": None, "pasos": []}


# ── Endpoint 3: Derivar tabla discreta ───────────────────────────────────────
@router.post("/derivar_tabla")
def derivar_tabla(data: DerivTablaInput):
    try:
        t = np.array(data.t_datos, dtype=float)
        x = np.array(data.x_datos, dtype=float)
        n = len(t)
        if n != len(x) or n < 3:
            return {"ok": False,
                    "error": "Se necesitan al menos 3 puntos y ambas listas del mismo tamaño.",
                    "resultado": None, "tabla": [], "grafico": None, "info": None, "pasos": []}

        # Velocidad dx/dt
        v = np.zeros(n)
        for i in range(n):
            if i == 0:
                h = t[1] - t[0]
                v[i] = (x[1] - x[0]) / h   # diferencia progresiva
            elif i == n - 1:
                h = t[-1] - t[-2]
                v[i] = (x[-1] - x[-2]) / h  # diferencia regresiva
            else:
                h = (t[i+1] - t[i-1]) / 2
                v[i] = (x[i+1] - x[i-1]) / (t[i+1] - t[i-1])  # central

        # Aceleración d²x/dt²
        a = np.zeros(n)
        for i in range(n):
            if i == 0:
                h = t[1] - t[0]
                a[i] = (x[2] - 2*x[1] + x[0]) / h**2
            elif i == n - 1:
                h = t[-1] - t[-2]
                a[i] = (x[-1] - 2*x[-2] + x[-3]) / h**2
            else:
                h1 = t[i] - t[i-1]
                h2 = t[i+1] - t[i]
                a[i] = 2*(x[i+1]/h2 - x[i]*(1/h1+1/h2) + x[i-1]/h1) / (h1+h2)

        tabla = [
            {"t": round(float(t[i]), 6), "x": round(float(x[i]), 6),
             "v=dx/dt": round(float(v[i]), 6), "a=d²x/dt²": round(float(a[i]), 6)}
            for i in range(n)
        ]

        # Gráfico triple: x(t), v(t), a(t)
        fig = make_subplots(rows=3, cols=1, shared_xaxes=True,
                            subplot_titles=["x(t)", "v(t) = dx/dt", "a(t) = d²x/dt²"],
                            vertical_spacing=0.08)
        fig.add_trace(go.Scatter(x=list(t), y=list(x), mode="lines+markers",
                                 line=dict(color=COLOR_MAIN, width=2), name="x(t)"), row=1, col=1)
        fig.add_trace(go.Scatter(x=list(t), y=list(v), mode="lines+markers",
                                 line=dict(color=COLOR_ALT, width=2), name="v(t)"), row=2, col=1)
        fig.add_trace(go.Scatter(x=list(t), y=list(a), mode="lines+markers",
                                 line=dict(color=COLOR_WARN, width=2), name="a(t)"), row=3, col=1)

        layout = {**PLOTLY_LAYOUT, "height": 480,
                  "title": plot_title("Derivación numérica de tabla discreta")}
        fig.update_layout(**layout)
        for row in [1, 2, 3]:
            fig.update_xaxes(gridcolor="#2B2930", linecolor="#2B2930", row=row, col=1)
            fig.update_yaxes(gridcolor="#2B2930", linecolor="#2B2930", row=row, col=1)

        pasos = pie_teoria("dif_finitas") + [
            "━━━ FUNDAMENTO (libro · tabla discreta) ━━━",
            "Sobre datos (tᵢ, xᵢ): en nodos interiores se usa diferencia central para v=dx/dt;",
            "en extremos, progresiva o regresiva (como en Cáceres, dif. finitas sobre datos tabulados).",
            "Aceleración a partir de los mismos puntos con plantillas de segundo orden en los bordes.",
            "",
            "━━━ EJEMPLO MINI (3 puntos) ━━━",
            "t=[0,1,2], x=[0,1,4]: en t=1 (interior) v≈(4−0)/(2−0)=2; en t=0 progresiva v=(1−0)/1=1.",
            "",
            "━━━ TU TABLA — DESARROLLO ━━━",
        ]
        for i in range(n):
            pasos.append(
                f"t={t[i]:.6f}: x={x[i]:.6f}  →  v={v[i]:.6f}  a={a[i]:.6f}"
            )

        return {
            "ok": True,
            "resultado": {"n_puntos": n},
            "tabla": tabla,
            "grafico": fig.to_dict(),
            "info": f"Derivadas numéricas calculadas para {n} puntos (central en interiores, progresiva/regresiva en extremos).",
            "error": None,
            "pasos": pasos,
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "resultado": None,
                "tabla": [], "grafico": None, "info": None, "pasos": []}
