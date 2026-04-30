"""Bifurcaciones 1D, atractor de Lorenz y ciclos límite."""

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from fastapi import APIRouter
from pydantic import BaseModel
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from metodos.caceres_libro import pie_teoria
from metodos.util import COLOR_MAIN, PLOTLY_LAYOUT, error_response, make_func2, plot_title, safe_sqrt

router = APIRouter()


class Bifurcacion1DInput(BaseModel):
    funcion: str
    r_min: float = -3.0
    r_max: float = 3.0
    n_r: int = 500
    x_rango: list[float] = [-3.0, 3.0]


class LorenzInput(BaseModel):
    sigma: float = 10.0
    rho: float = 28.0
    beta: float = 2.6667
    x0: float = 1.0
    y0: float = 1.0
    z0: float = 1.0
    t_max: float = 50.0
    n_puntos: int = 5000


class CicloLimiteInput(BaseModel):
    fx: str
    gy: str
    r_interno: float = 0.5
    r_externo: float = 2.0
    condiciones_iniciales: list[list[float]] | None = None


def f_bif(expr_base: str):
    """f(x; r) con variables x y r en la expresión."""
    import numpy as np

    expr = expr_base.strip().replace("^", "**")
    ns_base = {
        "sin": np.sin,
        "cos": np.cos,
        "tan": np.tan,
        "exp": np.exp,
        "log": np.log,
        "sqrt": safe_sqrt,
        "abs": np.abs,
        "pi": np.pi,
        "e": np.e,
        "__builtins__": {},
    }

    def F(x_val, r_val):
        local = {**ns_base, "x": float(x_val), "r": float(r_val)}
        return float(eval(expr, local))

    return F


@router.post("/diagrama1d")
def diagrama1d_ep(data: Bifurcacion1DInput):
    try:
        F = f_bif(data.funcion)
        xs_lo, xs_hi = data.x_rango[0], data.x_rango[1]
        rs = np.linspace(data.r_min, data.r_max, data.n_r)

        estable_x, estable_r = [], []
        inestable_x, inestable_r = [], []

        for r in rs:
            xs = np.linspace(xs_lo, xs_hi, 400)
            vals = np.array([F(x, r) for x in xs])
            roots = []
            for i in range(len(xs) - 1):
                if vals[i] == 0:
                    roots.append(xs[i])
                elif vals[i] * vals[i + 1] < 0:

                    def g(xx):
                        return F(xx, r)

                    rt = brentq(g, xs[i], xs[i + 1])
                    roots.append(rt)

            seen = []

            for rt in roots:
                if any(abs(rt - s) < 1e-3 for s in seen):
                    continue
                seen.append(rt)
                h = 1e-5
                df = (F(rt + h, r) - F(rt - h, r)) / (2 * h)
                if df < 0:
                    estable_x.append(rt)
                    estable_r.append(r)
                else:
                    inestable_x.append(rt)
                    inestable_r.append(r)

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=estable_r,
                y=estable_x,
                mode="markers",
                name="estable",
                marker=dict(color=COLOR_MAIN, size=4),
            )
        )
        fig.add_trace(
            go.Scatter(
                x=inestable_r,
                y=inestable_x,
                mode="markers",
                name="inestable",
                marker=dict(color="#938F99", size=3, symbol="x"),
            )
        )
        fig.update_layout(**PLOTLY_LAYOUT, title=plot_title("Diagrama de bifurcación 1D"))

        pasos_b = pie_teoria("bifurcaciones") + [
            "━━━ PROCEDIMIENTO (libro · continuación de equilibrios 1D) ━━━",
            "Para cada r se buscan ceros x* de f(x,r)=0; estabilidad lineal: ∂f/∂x(x*,r)<0 estable, >0 inestable.",
            "",
            "━━━ TU DIAGRAMA ━━━",
            f"Para ẋ = {data.funcion}, r ∈ [{data.r_min}, {data.r_max}], puntos estables graficados en violeta.",
        ]

        return {
            "ok": True,
            "resultado": {"puntos_estables": len(estable_x)},
            "tabla": [],
            "grafico": fig.to_dict(),
            "info": "Ramas según signo de ∂f/∂x en cada raíz de f(x,r)=0.",
            "error": None,
            "pasos": pasos_b,
        }
    except Exception as e:
        return error_response(str(e))


@router.post("/lorenz")
def lorenz_ep(data: LorenzInput):
    try:

        def lorenz_vec(t, s):
            x_, y_, z_ = s
            return [
                data.sigma * (y_ - x_),
                x_ * (data.rho - z_) - y_,
                x_ * y_ - data.beta * z_,
            ]

        n = data.n_puntos
        sol = solve_ivp(
            lorenz_vec,
            [0, data.t_max],
            [data.x0, data.y0, data.z0],
            t_eval=np.linspace(0, data.t_max, n),
            rtol=1e-9,
            atol=1e-9,
        )

        xs, ys, zs = sol.y
        tt = sol.t

        fig3 = go.Figure(
            data=[
                go.Scatter3d(
                    x=xs,
                    y=ys,
                    z=zs,
                    mode="lines",
                    line=dict(color=tt, colorscale="Viridis", width=3),
                )
            ]
        )
        fig3.update_layout(**PLOTLY_LAYOUT, scene=dict(xaxis_title="x", yaxis_title="y", zaxis_title="z"))

        fig2 = make_subplots(rows=3, cols=1, shared_xaxes=True)
        fig2.add_trace(go.Scatter(x=tt, y=xs, name="x(t)", line=dict(color="#9A82DB")), row=1, col=1)
        fig2.add_trace(go.Scatter(x=tt, y=ys, name="y(t)", line=dict(color="#A8D5A2")), row=2, col=1)
        fig2.add_trace(go.Scatter(x=tt, y=zs, name="z(t)", line=dict(color="#F5C17A")), row=3, col=1)
        fig2.update_layout(**PLOTLY_LAYOUT, height=520, title=plot_title("Lorenz — temporal"))

        pasos_lz = pie_teoria("lorenz") + [
            "━━━ PROCEDIMIENTO (libro · sistema de Lorenz, Cap. II) ━━━",
            "ẋ=σ(y−x), ẏ=x(ρ−z)−y, ż=xy−βz. Cambios cualitativos en ρ (regímenes estables vs caóticos según texto).",
            "",
            "━━━ PARÁMETROS ACTUALES ━━━",
            f"σ={data.sigma}, ρ={data.rho}, β={data.beta}; integración hasta t_max={data.t_max}.",
        ]

        # Devolvemos figura 3D principal; temporal como segundo dict en resultado para el front (opcional)
        return {
            "ok": True,
            "resultado": {
                "rho": data.rho,
                "sigma": data.sigma,
                "beta": data.beta,
                "grafico_temporal": fig2.to_dict(),
            },
            "tabla": [],
            "grafico": fig3.to_dict(),
            "info": "Atractor 3D Lorenz; resultado.grafico_temporal tiene x(t),y(t),z(t).",
            "error": None,
            "pasos": pasos_lz,
        }
    except Exception as e:
        return error_response(str(e))


@router.post("/ciclo_limite")
def ciclo_limite_ep(data: CicloLimiteInput):
    try:
        f = make_func2(data.fx)
        g = make_func2(data.gy)
        cis = data.condiciones_iniciales or [[1.5, 0.0], [0.5, 0.5]]

        fig = go.Figure()
        for k, ci in enumerate(cis):
            sol = solve_ivp(
                lambda t, v: [f(v[0], v[1]), g(v[0], v[1])],
                [0, 40],
                ci,
                max_step=0.05,
            )
            fig.add_trace(
                go.Scatter(
                    x=sol.y[0].tolist(),
                    y=sol.y[1].tolist(),
                    mode="lines",
                    name=f"CI{k+1}",
                )
            )

        theta = np.linspace(0, 2 * np.pi, 100)
        fig.add_trace(
            go.Scatter(
                x=data.r_interno * np.cos(theta),
                y=data.r_interno * np.sin(theta),
                mode="lines",
                line=dict(color="#6F6B78", dash="dash"),
                name="r_int",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=data.r_externo * np.cos(theta),
                y=data.r_externo * np.sin(theta),
                mode="lines",
                line=dict(color="#6F6B78", dash="dash"),
                name="r_ext",
            )
        )
        fig.update_layout(**PLOTLY_LAYOUT, title=plot_title("Trayectorias y corona"))

        pasos_c = pie_teoria("poincare_bendixson") + [
            "━━━ CONTEXTUAL (Cap. II · conjunto límite / ciclos) ━━━",
            "En dominios donde se cumplen hipótesis tipo Poincaré–Bendixson–Dulac, órbitas pueden tender a ciclo en corona.",
            "",
            "━━━ SIMULACIÓN NUMÉRICA ━━━",
            f"Corona interna r={data.r_interno}, externa r={data.r_externo}; trayectorias desde las CI cargadas.",
        ]

        return {
            "ok": True,
            "resultado": {"observacion": "Analizar atracción hacia ciclo entre coronas según campo."},
            "tabla": [],
            "grafico": fig.to_dict(),
            "info": "Trayectorias en plano de fase con corona de referencia.",
            "error": None,
            "pasos": pasos_c,
        }
    except Exception as e:
        return error_response(str(e))
