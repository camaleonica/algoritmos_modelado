"""Sistemas no lineales 2D: equilibrios, diagrama de fase y Lyapunov."""

import numpy as np
import plotly.graph_objects as go
import sympy as sp
from fastapi import APIRouter
from pydantic import BaseModel
from scipy.integrate import solve_ivp
from scipy.optimize import fsolve, root

from metodos.caceres_libro import pie_teoria
from metodos.util import (
    COLOR_ALT,
    COLOR_MAIN,
    COLOR_POINTS,
    COLOR_ROOT,
    PLOTLY_LAYOUT,
    error_response,
    make_func2,
    plot_title,
)

router = APIRouter()


class NoLinealInput(BaseModel):
    fx: str
    gy: str
    x_min: float = -4.0
    x_max: float = 4.0
    y_min: float = -4.0
    y_max: float = 4.0
    condiciones_iniciales: list[list[float]] = [[0.5, 0.5], [2.0, 1.0], [1.0, 2.0]]


class LyapunovInput(BaseModel):
    V: str
    fx: str
    gy: str


def jacobiana_numerica(f, g, px, py, h=1e-5):
    dfx_dx = (f(px + h, py) - f(px - h, py)) / (2 * h)
    dfx_dy = (f(px, py + h) - f(px, py - h)) / (2 * h)
    dgx_dx = (g(px + h, py) - g(px - h, py)) / (2 * h)
    dgx_dy = (g(px, py + h) - g(px, py - h)) / (2 * h)
    return np.array([[dfx_dx, dfx_dy], [dgx_dx, dgx_dy]])


def hallar_equilibrios_grid(f, g, x_min, x_max, y_min, y_max, grid_n=18):
    """Grilla de semillas + refinamiento con root(hybr)."""
    eqs = []
    xs = np.linspace(x_min, x_max, grid_n)
    ys = np.linspace(y_min, y_max, grid_n)

    def residual(v):
        return np.array([f(v[0], v[1]), g(v[0], v[1])])

    for x0 in xs:
        for y0 in ys:
            sol = root(residual, [float(x0), float(y0)], method="hybr")
            if sol.success and np.linalg.norm(sol.fun) < 1e-8:
                eqs.append((float(sol.x[0]), float(sol.x[1])))

    uniq = []
    for ex, ey in eqs:
        if not any(np.hypot(ex - ux, ey - uy) < 5e-3 for ux, uy in uniq):
            uniq.append((ex, ey))
    return uniq


def clasificar_jac(J):
    ev = np.linalg.eigvals(J)
    if np.all(np.real(ev) < 0):
        return "asintóticamente estable (linealizado)"
    if np.any(np.real(ev) > 0):
        return "inestable (linealizado)"
    return "marginal / caso límite"


@router.post("/equilibrios")
def equilibrios_ep(data: NoLinealInput):
    try:
        f = make_func2(data.fx)
        g = make_func2(data.gy)

        puntos = hallar_equilibrios_grid(f, g, data.x_min, data.x_max, data.y_min, data.y_max)
        tabla = []
        for px, py in puntos:
            J = jacobiana_numerica(f, g, px, py)
            ev = np.linalg.eigvals(J)
            tabla.append(
                {
                    "x*": round(px, 8),
                    "y*": round(py, 8),
                    "lambda1": str(ev[0]),
                    "lambda2": str(ev[1]),
                    "tipo_local": clasificar_jac(J),
                }
            )

        xr = np.linspace(data.x_min, data.x_max, 22)
        yr = np.linspace(data.y_min, data.y_max, 22)
        X, Y = np.meshgrid(xr, yr)
        U = np.vectorize(f)(X, Y)
        V = np.vectorize(g)(X, Y)
        norm = np.sqrt(U ** 2 + V ** 2) + 1e-10
        Un, Vn = U / norm, V / norm
        sx, sy = [], []
        scale = 0.25 * max(data.x_max - data.x_min, data.y_max - data.y_min) / 22
        for i in range(X.shape[0]):
            for j in range(X.shape[1]):
                xi, yi = float(X[i, j]), float(Y[i, j])
                sx.extend([xi, xi + scale * Un[i, j], None])
                sy.extend([yi, yi + scale * Vn[i, j], None])

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=sx,
                y=sy,
                mode="lines",
                line=dict(color="#6F6B78", width=1),
                opacity=0.35,
                showlegend=False,
            )
        )

        nx = np.linspace(data.x_min, data.x_max, 120)
        nul_x = []
        for xi in nx:
            try:

                def r(yv):
                    return f(xi, yv)

                yg = fsolve(r, 0.0)[0]
                if data.y_min <= yg <= data.y_max:
                    nul_x.append((xi, yg))
            except Exception:
                pass
        if nul_x:
            nul_x = sorted(nul_x, key=lambda p: p[0])
            fig.add_trace(
                go.Scatter(
                    x=[p[0] for p in nul_x],
                    y=[p[1] for p in nul_x],
                    mode="lines",
                    name="ẋ=0",
                    line=dict(color=COLOR_MAIN, width=2),
                )
            )

        ny = np.linspace(data.y_min, data.y_max, 120)
        nul_y = []
        for yi in ny:
            try:

                def r2(xv):
                    return g(xv, yi)

                xg = fsolve(r2, 0.0)[0]
                if data.x_min <= xg <= data.x_max:
                    nul_y.append((xg, yi))
            except Exception:
                pass
        if nul_y:
            nul_y.sort(key=lambda p: p[1])
            fig.add_trace(
                go.Scatter(
                    x=[p[0] for p in nul_y],
                    y=[p[1] for p in nul_y],
                    mode="lines",
                    name="ẏ=0",
                    line=dict(color=COLOR_ALT, width=2),
                )
            )

        for px, py in puntos:
            fig.add_trace(
                go.Scatter(
                    x=[px],
                    y=[py],
                    mode="markers",
                    marker=dict(color=COLOR_ROOT, size=10),
                    name=f"eq ({px:.2f},{py:.2f})",
                )
            )

        fig.update_layout(**PLOTLY_LAYOUT, title=plot_title("Nulclinas y equilibrios"))

        pasos_eq = pie_teoria("sist_no_lineales") + [
            "━━━ PROCEDIMIENTO (libro · puntos de equilibrio 2D) ━━━",
            "Resolver f(x,y)=0 y g(x,y)=0 simultáneamente; en la práctica refinamiento numérico desde una grilla.",
            "Jacobiana J en cada equilibrio → autovalores → clasificación local (teorema de Hartman–Grobman, Cap. II).",
            "",
            "━━━ RESULTADOS DE TU CASO ━━━",
        ]
        for row in tabla:
            pasos_eq.append(
                f"Punto ({row['x*']:.6f}, {row['y*']:.6f}) — λ≈{row['lambda1']}, {row['lambda2']} → {row['tipo_local']}"
            )

        return {
            "ok": True,
            "resultado": {"n_equilibrios": len(puntos)},
            "tabla": tabla,
            "grafico": fig.to_dict(),
            "info": f"Se hallaron {len(puntos)} equilibrios en la grilla.",
            "error": None,
            "pasos": pasos_eq,
        }
    except Exception as e:
        return error_response(str(e))


@router.post("/fase")
def fase_ep(data: NoLinealInput):
    try:
        f = make_func2(data.fx)
        g = make_func2(data.gy)

        puntos = hallar_equilibrios_grid(f, g, data.x_min, data.x_max, data.y_min, data.y_max)

        fig = go.Figure()
        for k, ci in enumerate(data.condiciones_iniciales or [[0.5, 0.5]]):
            sol = solve_ivp(
                lambda t, v: [f(v[0], v[1]), g(v[0], v[1])],
                [0, 30],
                ci,
                max_step=0.05,
            )
            fig.add_trace(
                go.Scatter(
                    x=sol.y[0].tolist(),
                    y=sol.y[1].tolist(),
                    mode="lines",
                    name=f"CI {k+1}",
                    line=dict(width=2),
                )
            )

        for px, py in puntos:
            fig.add_trace(
                go.Scatter(x=[px], y=[py], mode="markers", marker=dict(color=COLOR_ROOT, size=9))
            )

        fig.update_layout(**PLOTLY_LAYOUT, title=plot_title("Trayectorias"))

        pasos_f = pie_teoria("sist_no_lineales") + [
            "━━━ PROCEDIMIENTO (libro · retrato de fase no lineal) ━━━",
            "Integración numérica de ẋ=f, ẏ=g con solve_ivp; equilibrios como referencia.",
            "",
            f"Equilibrios detectados: {len(puntos)}. Trayectorias desde las CI indicadas en el formulario.",
        ]

        return {
            "ok": True,
            "resultado": {"equilibrios": puntos},
            "tabla": [],
            "grafico": fig.to_dict(),
            "info": "Diagrama de fase con trayectorias numéricas.",
            "error": None,
            "pasos": pasos_f,
        }
    except Exception as e:
        return error_response(str(e))


@router.post("/lyapunov")
def lyapunov_ep(data: LyapunovInput):
    try:
        x, y = sp.symbols("x y")
        V_sym = sp.sympify(data.V.replace("^", "**"))
        fx_sym = sp.sympify(data.fx.replace("^", "**"))
        gy_sym = sp.sympify(data.gy.replace("^", "**"))
        Vdot = sp.diff(V_sym, x) * fx_sym + sp.diff(V_sym, y) * gy_sym
        Vdot_s = sp.simplify(Vdot)

        info = (
            f"V̇ = ∂V/∂x·f + ∂V/∂y·g simplificado: {Vdot_s}. "
            "Interpretación: revisar signo de V y V̇ cerca del origen."
        )

        pasos_l = pie_teoria("lyapunov") + [
            "━━━ PROCEDIMIENTO (libro · método directo de Lyapunov) ━━━",
            "V̇ = ∂V/∂x·f + ∂V/∂y·g. Si V definida positiva y V̇ semidefinida negativa → estabilidad (texto Cap. II).",
            "",
            "━━━ TU CÁLCULO SIMBÓLICO ━━━",
            f"V̇ simplificado = {Vdot_s}",
            "Interpretación: verificar signos en un entorno del equilibrio según las hipótesis del teorema.",
        ]

        return {
            "ok": True,
            "resultado": {"V_dot": str(Vdot_s)},
            "tabla": [{"expresion": "Vdot", "simplificado": str(Vdot_s)}],
            "grafico": None,
            "info": info,
            "error": None,
            "pasos": pasos_l,
        }
    except Exception as e:
        return error_response(str(e))
