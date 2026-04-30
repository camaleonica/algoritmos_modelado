"""
metodos/montecarlo.py — Métodos de Monte Carlo (Módulo 4)
Materia: Modelado y Simulación · UADE 3.1.025 · Ing. Omar J. Cáceres

Endpoints:
  POST /api/montecarlo/integral
  POST /api/montecarlo/rechazo
  POST /api/montecarlo/pi
  POST /api/montecarlo/integral_doble
"""

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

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

def make_func2(expr: str):
    expr = expr.strip().replace("^", "**")
    try:
        def f(x, y):
            return float(eval(expr, {**SAFE_NS, "x": float(x), "y": float(y)}))
        f(1.0, 1.0); return f
    except Exception as ex:
        raise ValueError(f"Función inválida '{expr}': {ex}")

Z_MAP = {0.90: 1.645, 0.95: 1.960, 0.99: 2.576, 0.997: 3.000}


# ── Modelos ───────────────────────────────────────────────────────────────────
class MonteCarloInput(BaseModel):
    funcion: str
    a: float
    b: float
    n: int = 10000
    confianza: float = 0.95
    semilla: Optional[int] = None

class PiInput(BaseModel):
    n: int = 10000
    semilla: Optional[int] = None

class RechazoInput(BaseModel):
    funcion: str
    a: float
    b: float
    y_max: float
    n: int = 10000
    semilla: Optional[int] = None

class IntDobleInput(BaseModel):
    funcion_xy: str
    ax: float; bx: float
    ay: float; by: float
    n: int = 100000
    semilla: Optional[int] = None


# ── Endpoint 1: Integral por muestreo ────────────────────────────────────────
@router.post("/integral")
def mc_integral(data: MonteCarloInput):
    try:
        f = make_func(data.funcion)
        rng = np.random.default_rng(data.semilla)
        x = rng.uniform(data.a, data.b, data.n)
        fx = np.array([f(xi) for xi in x])

        media = np.mean(fx)
        std   = np.std(fx, ddof=1)
        se    = std / np.sqrt(data.n)
        z     = Z_MAP.get(data.confianza, 1.960)
        margen = z * se * (data.b - data.a)
        estimacion = (data.b - data.a) * media
        ic_low  = estimacion - margen
        ic_high = estimacion + margen

        tabla = [
            {"estadístico": "Estimación", "valor": round(estimacion, 8)},
            {"estadístico": "IC inferior", "valor": round(ic_low, 8)},
            {"estadístico": "IC superior", "valor": round(ic_high, 8)},
            {"estadístico": "Std f(x_i)", "valor": round(float(std), 8)},
            {"estadístico": "Error estándar", "valor": round(float(se), 8)},
            {"estadístico": "z (confianza)", "valor": z},
            {"estadístico": "n", "valor": data.n},
        ]

        # Histograma de f(x_i) + líneas IC
        fig = go.Figure()
        fig.add_trace(go.Histogram(
            x=list(fx), nbinsx=50, name="f(x_i)",
            marker=dict(color=COLOR_MAIN, opacity=0.7, line=dict(color="#2B2930", width=0.5))
        ))
        fig.add_vline(x=float(media), line_color=COLOR_ROOT, line_width=2,
                      annotation_text=f"μ={media:.4f}", annotation_font_color=COLOR_ROOT)
        fig.update_layout(
            **PLOTLY_LAYOUT,
            title=plot_title(f"MC Integral: f(x)={data.funcion}  [{data.a},{data.b}]"),
        )

        pasos_mc = pie_teoria("montecarlo") + [
            "━━━ PROCEDIMIENTO (libro · MC en una dimensión) ━━━",
            "Razonamiento: X ~ Uniforme(a,b) ⇒ ∫ₐᵇ f(x)dx = (b−a)·E[f(X)] (ley de grandes números).",
            "IC: estimador de media ± z·SE con SE = s/√n, escalado por (b−a) para la integral.",
            "",
            "━━━ EJEMPLO NUMÉRICO (tu corrida) ━━━",
            f"Promedio muestral μ̂ = {media:.8f}, s = {float(std):.8f}, SE = {float(se):.8f}.",
            f"z({int(data.confianza*100)}%) = {z}  →  margen en la integral ≈ {margen:.8f}.",
            f"Estimación ∫f ≈ {estimacion:.8f}  ∈  [{ic_low:.8f}, {ic_high:.8f}].",
        ]

        return {
            "ok": True,
            "resultado": {
                "estimacion": round(estimacion, 8),
                "ic_low": round(ic_low, 8), "ic_high": round(ic_high, 8),
                "std": round(float(std), 8), "error_estandar": round(float(se), 8),
                "n": data.n, "confianza": data.confianza
            },
            "tabla": tabla, "grafico": fig.to_dict(),
            "info": f"∫f(x)dx ≈ {estimacion:.6f}  IC {int(data.confianza*100)}%: [{ic_low:.6f}, {ic_high:.6f}]",
            "error": None,
            "pasos": pasos_mc,
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "resultado": None,
                "tabla": [], "grafico": None, "info": None, "pasos": []}


# ── Endpoint 2: Estimación de π ──────────────────────────────────────────────
@router.post("/pi")
def mc_pi(data: PiInput):
    try:
        rng = np.random.default_rng(data.semilla)
        pts = rng.uniform(-1, 1, (data.n, 2))
        dentro = (pts[:, 0]**2 + pts[:, 1]**2) <= 1
        pi_est = 4 * np.sum(dentro) / data.n
        error_rel = abs(pi_est - np.pi) / np.pi * 100

        tabla = [
            {"estadístico": "π estimado", "valor": round(pi_est, 8)},
            {"estadístico": "π real", "valor": round(np.pi, 8)},
            {"estadístico": "Error relativo %", "valor": round(error_rel, 4)},
            {"estadístico": "Puntos dentro", "valor": int(np.sum(dentro))},
            {"estadístico": "Puntos fuera", "valor": int(data.n - np.sum(dentro))},
            {"estadístico": "n total", "valor": data.n},
        ]

        # Mostrar muestra representativa (máx 2000 puntos para rendimiento)
        sample = min(data.n, 2000)
        idx = rng.choice(data.n, sample, replace=False)
        pts_s = pts[idx]; den_s = dentro[idx]

        # Círculo
        theta = np.linspace(0, 2*np.pi, 200)
        cx, cy = np.cos(theta), np.sin(theta)

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=list(pts_s[den_s, 0]), y=list(pts_s[den_s, 1]),
            mode="markers", name="dentro",
            marker=dict(color=COLOR_ALT, size=2, opacity=0.5)
        ))
        fig.add_trace(go.Scatter(
            x=list(pts_s[~den_s, 0]), y=list(pts_s[~den_s, 1]),
            mode="markers", name="fuera",
            marker=dict(color=COLOR_ROOT, size=2, opacity=0.5)
        ))
        fig.add_trace(go.Scatter(
            x=list(cx), y=list(cy), mode="lines", name="círculo",
            line=dict(color=COLOR_POINTS, width=2)
        ))
        layout = {**PLOTLY_LAYOUT, "xaxis": {**PLOTLY_LAYOUT["xaxis"], "scaleanchor": "y"},
                  "title": plot_title(f"Monte Carlo π ≈ {pi_est:.6f}  (n={data.n})")}
        fig.update_layout(**layout)

        pasos_pi = pie_teoria("montecarlo") + [
            "━━━ PROCEDIMIENTO (libro · π por geometría aleatoria) ━━━",
            "Área círculo unidad / área cuadrado [−1,1]² = π/4  →  π ≈ 4·(puntos dentro / n).",
            "",
            "━━━ TU SIMULACIÓN ━━━",
            f"Dentro del disco: {int(np.sum(dentro))} / {data.n}  →  π ≈ {pi_est:.8f}.",
            f"Error relativo respecto de π: {error_rel:.4f}%.",
        ]

        return {
            "ok": True,
            "resultado": {"pi_estimado": round(pi_est, 8), "error_pct": round(error_rel, 4)},
            "tabla": tabla, "grafico": fig.to_dict(),
            "info": f"π ≈ {pi_est:.6f}  (error relativo = {error_rel:.4f}%)  n={data.n}",
            "error": None,
            "pasos": pasos_pi,
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "resultado": None,
                "tabla": [], "grafico": None, "info": None, "pasos": []}


# ── Endpoint 3: Rechazo (área bajo curva) ────────────────────────────────────
@router.post("/rechazo")
def mc_rechazo(data: RechazoInput):
    try:
        f = make_func(data.funcion)
        rng = np.random.default_rng(data.semilla)
        px = rng.uniform(data.a, data.b, data.n)
        py = rng.uniform(0, data.y_max, data.n)
        fx_vals = np.array([f(xi) for xi in px])
        exitos = py <= fx_vals
        area_est = (data.b - data.a) * data.y_max * np.sum(exitos) / data.n

        tabla = [
            {"estadístico": "Área estimada", "valor": round(area_est, 8)},
            {"estadístico": "Éxitos", "valor": int(np.sum(exitos))},
            {"estadístico": "Rechazos", "valor": int(data.n - np.sum(exitos))},
            {"estadístico": "Tasa éxito %", "valor": round(np.sum(exitos)/data.n*100, 2)},
            {"estadístico": "n", "valor": data.n},
        ]

        sample = min(data.n, 2000)
        idx = rng.choice(data.n, sample, replace=False)
        px_s = px[idx]; py_s = py[idx]; ex_s = exitos[idx]

        x_plot = np.linspace(data.a, data.b, 300)
        y_plot = [f(xi) for xi in x_plot]

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=list(px_s[ex_s]), y=list(py_s[ex_s]),
                                 mode="markers", name="éxito",
                                 marker=dict(color=COLOR_ALT, size=2.5, opacity=0.5)))
        fig.add_trace(go.Scatter(x=list(px_s[~ex_s]), y=list(py_s[~ex_s]),
                                 mode="markers", name="rechazo",
                                 marker=dict(color=COLOR_ROOT, size=2.5, opacity=0.3)))
        fig.add_trace(go.Scatter(x=list(x_plot), y=y_plot, mode="lines",
                                 name="f(x)", line=dict(color=COLOR_POINTS, width=2.5)))
        fig.update_layout(**PLOTLY_LAYOUT, title=plot_title(f"Rechazo: f(x)={data.funcion}"))

        pasos_r = pie_teoria("montecarlo") + [
            "━━━ PROCEDIMIENTO (libro · rechazo / buffon tipo) ━━━",
            "Rectángulo [a,b]×[0,y_max]; el área bajo f es la fracción de puntos bajo la curva × área del rectángulo.",
            "",
            "━━━ TU SIMULACIÓN ━━━",
            f"Éxitos: {int(np.sum(exitos))}, rechazos: {int(data.n - np.sum(exitos))}.",
            f"Área estimada ≈ {area_est:.8f} = (b−a)·y_max·(éxitos/n).",
        ]

        return {
            "ok": True,
            "resultado": {"area": round(area_est, 8)},
            "tabla": tabla, "grafico": fig.to_dict(),
            "info": f"Área ≈ {area_est:.6f}  ({int(np.sum(exitos))} éxitos de {data.n})",
            "error": None,
            "pasos": pasos_r,
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "resultado": None,
                "tabla": [], "grafico": None, "info": None, "pasos": []}


# ── Endpoint 4: Integral doble ────────────────────────────────────────────────
@router.post("/integral_doble")
def mc_integral_doble(data: IntDobleInput):
    try:
        f = make_func2(data.funcion_xy)
        rng = np.random.default_rng(data.semilla)
        px = rng.uniform(data.ax, data.bx, data.n)
        py = rng.uniform(data.ay, data.by, data.n)
        fvals = np.array([f(xi, yi) for xi, yi in zip(px, py)])
        area = (data.bx - data.ax) * (data.by - data.ay) * np.mean(fvals)
        std = np.std(fvals, ddof=1)
        se = std / np.sqrt(data.n)
        ic = 1.96 * se * (data.bx - data.ax) * (data.by - data.ay)

        tabla = [
            {"estadístico": "Estimación", "valor": round(area, 8)},
            {"estadístico": "IC 95% inf", "valor": round(area - ic, 8)},
            {"estadístico": "IC 95% sup", "valor": round(area + ic, 8)},
            {"estadístico": "Error estándar", "valor": round(float(se), 8)},
            {"estadístico": "n", "valor": data.n},
        ]

        # Superficie 3D
        nx, ny = 40, 40
        xg = np.linspace(data.ax, data.bx, nx)
        yg = np.linspace(data.ay, data.by, ny)
        XG, YG = np.meshgrid(xg, yg)
        ZG = np.array([[f(xg[j], yg[i]) for j in range(nx)] for i in range(ny)])

        fig = go.Figure(data=[go.Surface(
            x=list(xg), y=list(yg), z=ZG.tolist(),
            colorscale=[[0, "#1C1B1F"], [0.5, COLOR_MAIN], [1, COLOR_POINTS]],
            opacity=0.85, name="f(x,y)"
        )])
        fig.update_layout(
            **PLOTLY_LAYOUT,
            title=plot_title(f"∫∫f(x,y)dydx ≈ {area:.6f}"),
            scene=dict(
                xaxis=dict(backgroundcolor="#1C1B1F", gridcolor="#2B2930"),
                yaxis=dict(backgroundcolor="#1C1B1F", gridcolor="#2B2930"),
                zaxis=dict(backgroundcolor="#1C1B1F", gridcolor="#2B2930"),
            )
        )

        pasos_d = pie_teoria("montecarlo") + [
            "━━━ PROCEDIMIENTO (libro · MC en varias dimensiones) ━━━",
            "Volumen del dominio × promedio de f sobre muestras uniformes (X,Y) aproxima ∫∫ f dA.",
            "",
            "━━━ TU SIMULACIÓN ━━━",
            f"Promedio f = {np.mean(fvals):.8f}, SE ≈ {float(se):.8f}, IC 95% armado como en el libro (normalidad asintótica).",
            f"Estimación ∫∫f ≈ {area:.8f}.",
        ]

        return {
            "ok": True,
            "resultado": {"estimacion": round(area, 8), "ic_low": round(area-ic, 8), "ic_high": round(area+ic, 8)},
            "tabla": tabla, "grafico": fig.to_dict(),
            "info": f"∫∫f(x,y)dydx ≈ {area:.6f}  IC 95%: [{area-ic:.6f}, {area+ic:.6f}]",
            "error": None,
            "pasos": pasos_d,
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "resultado": None,
                "tabla": [], "grafico": None, "info": None, "pasos": []}
