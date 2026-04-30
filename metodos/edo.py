"""
metodos/edo.py — EDO: Euler, Heun y Runge-Kutta 4 (Módulo 5)
Materia: Modelado y Simulación · UADE 3.1.025 · Ing. Omar J. Cáceres

Endpoint: POST /api/edo/resolver
"""

import numpy as np
import plotly.graph_objects as go
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional

from metodos.caceres_libro import pie_teoria_edo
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


def make_func2(expr: str):
    """f(t, y) para EDO dy/dt = f(t, y). Acepta variables t e y."""
    expr = expr.strip().replace("^", "**")
    # Permitir x como alias de t
    try:
        def f(t_val, y_val):
            tv, yv = float(t_val), float(y_val)
            local = {**SAFE_NS, "t": tv, "x": tv, "y": yv}
            return float(eval(expr, local))
        f(0.0, 1.0); return f
    except Exception as ex:
        raise ValueError(f"Función inválida '{expr}': {ex}")

def make_func(expr: str, var: str = "x"):
    expr = expr.strip().replace("^", "**")
    try:
        def f(val):
            return float(eval(expr, {**SAFE_NS, var: float(val)}))
        f(1.0); return f
    except Exception as ex:
        raise ValueError(f"Función inválida '{expr}': {ex}")


class EDOInput(BaseModel):
    funcion: str
    y0: float
    x0: float
    xf: float
    h: float
    metodos: List[str] = ["euler", "heun", "rk4"]
    exacta: str = ""
    verbose_rk4: bool = False


# ── Métodos numéricos ─────────────────────────────────────────────────────────
def _euler(f, y0, x0, xf, h):
    """Euler. Error local O(h²), global O(h)."""
    xs, ys = [x0], [y0]
    x, y = x0, y0
    while x + h <= xf + 1e-10:
        y = y + h * f(x, y)
        x = round(x + h, 10)
        xs.append(x); ys.append(y)
    return xs, ys

def _heun(f, y0, x0, xf, h):
    """Heun (Euler mejorado). Predictor-corrector. Error local O(h³), global O(h²)."""
    xs, ys = [x0], [y0]
    x, y = x0, y0
    while x + h <= xf + 1e-10:
        k1 = f(x, y)
        y_pred = y + h * k1
        k2 = f(x + h, y_pred)
        y = y + h * (k1 + k2) / 2
        x = round(x + h, 10)
        xs.append(x); ys.append(y)
    return xs, ys

def _rk4(f, y0, x0, xf, h, verbose=False):
    """RK4. Error local O(h⁵), global O(h⁴).
    k1 = pendiente al inicio; k2,k3 = pendiente al medio; k4 = pendiente al final.
    y_{n+1} = y_n + h/6*(k1 + 2k2 + 2k3 + k4)
    """
    xs, ys, detalles = [x0], [y0], []
    x, y = x0, y0
    while x + h <= xf + 1e-10:
        k1 = f(x,       y)
        k2 = f(x + h/2, y + h*k1/2)
        k3 = f(x + h/2, y + h*k2/2)
        k4 = f(x + h,   y + h*k3)
        y_new = y + h*(k1 + 2*k2 + 2*k3 + k4)/6
        x_new = round(x + h, 10)
        if verbose:
            detalles.append({
                "x": round(x, 6), "y": round(y, 8),
                "k1": round(k1, 8), "k2": round(k2, 8),
                "k3": round(k3, 8), "k4": round(k4, 8),
                "y_nuevo": round(y_new, 8)
            })
        x, y = x_new, y_new
        xs.append(x); ys.append(y)
    return xs, ys, detalles


@router.post("/resolver")
def resolver_edo(data: EDOInput):
    try:
        f = make_func2(data.funcion)
        metodos = [str(m).lower().strip() for m in (data.metodos or []) if str(m).strip()]
        if not metodos:
            return {
                "ok": False,
                "error": "Seleccioná al menos un método: euler, heun o rk4.",
                "resultado": None,
                "tabla": [],
                "grafico": None,
                "info": None,
            }

        resultados = {}
        detalles_rk4 = []

        if "euler" in metodos:
            xs_e, ys_e = _euler(f, data.y0, data.x0, data.xf, data.h)
            resultados["euler"] = (xs_e, ys_e)
        if "heun" in metodos:
            xs_h, ys_h = _heun(f, data.y0, data.x0, data.xf, data.h)
            resultados["heun"] = (xs_h, ys_h)
        if "rk4" in metodos:
            xs_r, ys_r, detalles_rk4 = _rk4(f, data.y0, data.x0, data.xf, data.h, verbose=data.verbose_rk4)
            resultados["rk4"] = (xs_r, ys_r)

        # Referencia de xs (usamos la más larga disponible)
        ref_key = next(iter(resultados))
        xs_ref = resultados[ref_key][0]

        # Solución exacta si se dio
        exacta_vals = None
        if data.exacta.strip():
            try:
                F_exacta = make_func(data.exacta, var="t")
                exacta_vals = [F_exacta(xi) for xi in xs_ref]
            except Exception:
                exacta_vals = None

        # Tabla comparativa
        tabla = []
        for i, xi in enumerate(xs_ref):
            fila = {"x": round(xi, 6)}
            if exacta_vals:
                fila["y_exacta"] = round(exacta_vals[i], 8)
            for nombre, (xs_m, ys_m) in resultados.items():
                if i < len(ys_m):
                    fila[f"y_{nombre}"] = round(ys_m[i], 8)
                    if exacta_vals and exacta_vals[i] != 0:
                        fila[f"err_{nombre}%"] = round(
                            abs(ys_m[i] - exacta_vals[i]) / abs(exacta_vals[i]) * 100, 4)
            tabla.append(fila)

        # Gráfico: campo de direcciones + curvas
        fig = go.Figure()

        # Campo de direcciones (meshgrid)
        all_ys = [y for (_, ys_m) in resultados.values() for y in ys_m]
        y_rng_min = min(all_ys) - abs(min(all_ys))*0.3 - 0.5
        y_rng_max = max(all_ys) + abs(max(all_ys))*0.3 + 0.5
        nx_dir, ny_dir = 14, 12
        x_dir = np.linspace(data.x0, data.xf, nx_dir)
        y_dir = np.linspace(y_rng_min, y_rng_max, ny_dir)
        scale = (data.xf - data.x0) / nx_dir * 0.4

        arrow_x, arrow_y = [], []
        for xi in x_dir:
            for yi in y_dir:
                dy = f(xi, yi)
                norm = np.sqrt(1 + dy**2) + 1e-10
                dx_n = scale / norm
                dy_n = dy * scale / norm
                arrow_x += [xi, xi + dx_n, None]
                arrow_y += [yi, yi + dy_n, None]

        fig.add_trace(go.Scatter(x=arrow_x, y=arrow_y, mode="lines",
                                 line=dict(color="#49454F", width=0.8),
                                 name="campo", opacity=0.6))

        # Curvas de cada método
        colors_map = {"euler": COLOR_WARN, "heun": COLOR_ROOT, "rk4": COLOR_MAIN}
        names_map  = {"euler": "Euler O(h)", "heun": "Heun O(h²)", "rk4": "RK4 O(h⁴)"}
        widths_map = {"euler": 1.5, "heun": 1.5, "rk4": 2.5}

        for nombre, (xs_m, ys_m) in resultados.items():
            fig.add_trace(go.Scatter(
                x=xs_m, y=ys_m, mode="lines+markers",
                name=names_map.get(nombre, nombre),
                line=dict(color=colors_map.get(nombre, COLOR_POINTS),
                          width=widths_map.get(nombre, 1.5)),
                marker=dict(size=4)
            ))

        if exacta_vals:
            fig.add_trace(go.Scatter(
                x=xs_ref, y=exacta_vals, mode="lines",
                name="Exacta", line=dict(color=COLOR_ALT, width=2, dash="dot")
            ))

        fig.update_layout(
            **PLOTLY_LAYOUT,
            title=plot_title(f"EDO: dy/dt = {data.funcion},  y({data.x0})={data.y0},  h={data.h}"),
        )

        resultado_final = {
            "y_final_rk4": round(resultados["rk4"][1][-1], 8) if "rk4" in resultados else None,
            "n_pasos": len(xs_ref) - 1
        }

        info_str = f"Resuelto en {len(xs_ref)-1} pasos (h={data.h}). "
        if "rk4" in resultados:
            info_str += f"RK4: y({data.xf}) ≈ {resultados['rk4'][1][-1]:.6f}"

        extra = {"detalles_rk4": detalles_rk4} if data.verbose_rk4 and detalles_rk4 else {}

        # Pasos paso a paso
        pasos = pie_teoria_edo() + [
            "━━━ FUNDAMENTO TEÓRICO (libro · EDO numéricas) ━━━",
            f"dy/dt = f(t,y),  y(t₀) = y₀",
            "",
            "Euler:  y_{n+1} = y_n + h·f(tₙ,yₙ)                       O(h²) local, O(h) global",
            "Heun:   k₁=f(tₙ,yₙ)  ŷ=yₙ+h·k₁  k₂=f(tₙ+h,ŷ)",
            "        y_{n+1} = yₙ + h·(k₁+k₂)/2                        O(h³) local, O(h²) global",
            "RK4:    k₁=f(t,y)  k₂=f(t+h/2, y+h·k₁/2)",
            "        k₃=f(t+h/2, y+h·k₂/2)  k₄=f(t+h, y+h·k₃)",
            "        y_{n+1} = yₙ + h/6·(k₁+2k₂+2k₃+k₄)               O(h⁵) local, O(h⁴) global",
            "",
            "━━━ EJEMPLO CANÓNICO ━━━",
            "dy/dt=y, y(0)=1, h=0.5  (exacta: eᵗ)",
            "RK4 paso 1 (t=0→0.5):",
            "  k₁=f(0.000, 1.000000)=1.000000",
            "  k₂=f(0.250, 1.250000)=1.250000",
            "  k₃=f(0.250, 1.312500)=1.312500",
            "  k₄=f(0.500, 1.656250)=1.656250",
            "  y_new=1+0.5/6·(1+2.5+2.625+1.656250)=1.648698  (exacta e⁰·⁵=1.648721)",
            "",
            "━━━ TU EJERCICIO ━━━",
            f"dy/dt = {data.funcion},  y({data.x0}) = {data.y0},  h = {data.h}",
        ]
        if "rk4" in resultados and detalles_rk4:
            pasos.append("--- RK4 detalle ---")
            for d in detalles_rk4[:8]:  # primeras 8 filas para no saturar
                pasos.append(
                    f"t={d['x']:.4f}: k₁={d['k1']:.6f} k₂={d['k2']:.6f} k₃={d['k3']:.6f} k₄={d['k4']:.6f} → y={d['y_nuevo']:.8f}"
                )
        elif "rk4" in resultados:
            xs_r, ys_r = resultados["rk4"]
            for i in range(min(len(xs_r) - 1, 8)):
                pasos.append(f"t={xs_r[i]:.4f} → t={xs_r[i+1]:.4f}:  y={ys_r[i+1]:.8f}")
        if "rk4" in resultados:
            pasos.append(f"✓ RK4: y({data.xf}) ≈ {resultados['rk4'][1][-1]:.8f}")

        return {
            "ok": True,
            "resultado": {**resultado_final, **extra},
            "tabla": tabla,
            "grafico": fig.to_dict(),
            "info": info_str,
            "error": None,
            "pasos": pasos,
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "resultado": None,
                "tabla": [], "grafico": None, "info": None, "pasos": []}
