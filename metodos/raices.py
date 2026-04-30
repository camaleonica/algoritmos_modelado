"""Métodos de búsqueda de raíces: bisección, punto fijo, Aitken, Newton-Raphson."""
import math

import numpy as np
import plotly.graph_objects as go
from fastapi import APIRouter
from pydantic import BaseModel

from metodos.caceres_libro import pie_teoria
from metodos.util import (
    COLOR_MAIN,
    COLOR_POINTS,
    COLOR_ROOT,
    PLOTLY_LAYOUT,
    deriv,
    error_response,
    make_func,
    plot_title,
)

router = APIRouter()


def _plot_y_safe(f, xs):
    """Evita NaN/inf en JSON: Plotly admite None como hueco en la curva."""
    ys = []
    for xi in xs:
        try:
            y = float(f(xi))
            ys.append(y if math.isfinite(y) else None)
        except (ValueError, TypeError, ArithmeticError):
            ys.append(None)
    return ys


class BiseccionInput(BaseModel):
    funcion: str
    a: float
    b: float
    tolerancia: float = 1e-3
    max_iter: int = 100


class PuntoFijoInput(BaseModel):
    funcion_g: str
    x0: float
    tolerancia: float = 1e-6
    max_iter: int = 100


class AitkenInput(BaseModel):
    funcion_g: str
    x0: float
    tolerancia: float = 1e-6
    max_iter: int = 100


class NewtonRaphsonInput(BaseModel):
    funcion: str
    x0: float
    tolerancia: float = 1e-6
    max_iter: int = 100
    h_deriv: float = 1e-5


@router.post("/biseccion")
def biseccion(data: BiseccionInput):
    try:
        f = make_func(data.funcion)
        a, b = data.a, data.b

        if f(a) * f(b) >= 0:
            return error_response(
                "f(a) y f(b) deben tener signos opuestos (f(a)·f(b) < 0)"
            )

        pasos = pie_teoria("biseccion") + [
            "━━━ FUNDAMENTO TEÓRICO (libro · búsqueda binaria) ━━━",
            "Teorema de Bolzano: si f es continua en [a,b] y f(a)·f(b)<0,",
            "entonces ∃ c∈(a,b) tal que f(c)=0.",
            "Algoritmo: c=(a+b)/2. Si f(a)·f(c)<0 → b←c; si no → a←c.",
            "Error = (b−a)/2  |  Convergencia O(h), lineal.",
            "",
            "━━━ EJEMPLO CANÓNICO ━━━",
            "f(x)=x²−2 en [1,2], tol=0.1",
            "n=1: [1.000, 2.000] → c=1.500, f(c)= 0.250, f(a)·f(c)<0 → b←1.500. err=0.500",
            "n=2: [1.000, 1.500] → c=1.250, f(c)=−0.438, f(a)·f(c)≥0 → a←1.250. err=0.250",
            "n=3: [1.250, 1.500] → c=1.375, f(c)=−0.109, f(a)·f(c)≥0 → a←1.375. err=0.125",
            "n=4: [1.375, 1.500] → c=1.438, f(c)= 0.068, f(a)·f(c)<0 → b←1.438. err=0.063 ✓",
            "Raíz: √2 ≈ 1.4375",
            "",
            "━━━ TU EJERCICIO ━━━",
            f"f(x) = {data.funcion},  [{data.a}, {data.b}],  tol={data.tolerancia}",
        ]

        tabla = []
        for n in range(1, data.max_iter + 1):
            c = (a + b) / 2
            fc = f(c)
            fa = f(a)
            error = abs(b - a) / 2
            if fa * fc < 0:
                dir_str = f"f(a)·f(c)<0 → b←{c:.6f}"
            else:
                dir_str = f"f(a)·f(c)≥0 → a←{c:.6f}"
            pasos.append(
                f"n={n}: [{a:.6f}, {b:.6f}] → c={c:.6f}, f(c)={fc:.6f}, {dir_str}. err={error:.6f}"
            )
            tabla.append(
                {
                    "n": n,
                    "a": round(a, 8),
                    "b": round(b, 8),
                    "c": round(c, 8),
                    "f(c)": round(fc, 8),
                    "error": round(error, 8),
                    "signo_fc": "+" if fc > 0 else "-",
                }
            )
            if error < data.tolerancia or fc == 0:
                break
            if fa * fc < 0:
                b = c
            else:
                a = c

        raiz = tabla[-1]["c"]
        pasos.append(f"✓ Convergencia en {len(tabla)} iteraciones. Raíz ≈ {raiz:.8f}")

        margen = (data.b - data.a) * 0.3
        x_plot = np.linspace(data.a - margen, data.b + margen, 500)
        y_plot = _plot_y_safe(f, x_plot)

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=list(x_plot),
                y=y_plot,
                mode="lines",
                name="f(x)",
                line=dict(color=COLOR_MAIN, width=2),
            )
        )
        fig.add_hline(y=0, line_color="#49454F", line_width=1, line_dash="dash")
        c_vals = [row["c"] for row in tabla]
        fc_vals = [row["f(c)"] for row in tabla]
        fig.add_trace(
            go.Scatter(
                x=c_vals,
                y=fc_vals,
                mode="markers",
                name="iteraciones",
                marker=dict(color=COLOR_POINTS, size=5, opacity=0.7),
            )
        )
        fig.add_trace(
            go.Scatter(
                x=[raiz],
                y=[0],
                mode="markers",
                name=f"x* ≈ {raiz:.6f}",
                marker=dict(color=COLOR_ROOT, size=9, symbol="circle"),
            )
        )
        fig.add_vline(x=raiz, line_color=COLOR_ROOT, line_width=1, line_dash="dot")
        fig.update_layout(**PLOTLY_LAYOUT, title=plot_title(f"f(x) = {data.funcion}"))

        return {
            "ok": True,
            "resultado": raiz,
            "tabla": tabla,
            "grafico": fig.to_dict(),
            "info": f"Converge en {len(tabla)} iteraciones. Error final = {tabla[-1]['error']:.2e}",
            "error": None,
            "pasos": pasos,
        }
    except ValueError as e:
        return error_response(str(e))
    except Exception as e:
        return error_response(str(e))


def _cobweb_plot(g, x0, tabla, titulo_g):
    """Diagrama cobweb: y=x, y=g(x) y segmentos de iteración."""
    xs_pts = [x0]
    for row in tabla:
        xs_pts.append(row.get("g(x_n)", row.get("x_n", x0)))
    if tabla:
        last_x = tabla[-1].get("g(x_n)", tabla[-1].get("x_n"))
        xs_pts.append(last_x)
    rango = max(abs(max(xs_pts)), abs(min(xs_pts)), 1e-6) * 1.3 + 0.5
    x_plot = np.linspace(-rango, rango, 400)
    y_g = [g(xi) for xi in x_plot]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=list(x_plot),
            y=y_g,
            mode="lines",
            name="g(x)",
            line=dict(color=COLOR_MAIN, width=2),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=list(x_plot),
            y=list(x_plot),
            mode="lines",
            name="y = x",
            line=dict(color="#6F6B78", width=1, dash="dash"),
        )
    )

    x_curr = x0
    for row in tabla:
        gx = row["g(x_n)"]
        fig.add_trace(
            go.Scatter(
                x=[x_curr, x_curr],
                y=[x_curr, gx],
                mode="lines",
                line=dict(color=COLOR_POINTS, width=1),
                showlegend=False,
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=[x_curr, gx],
                y=[gx, gx],
                mode="lines",
                line=dict(color=COLOR_POINTS, width=1),
                showlegend=False,
                hoverinfo="skip",
            )
        )
        x_curr = gx

    raiz = tabla[-1]["g(x_n)"] if tabla else x_curr
    fig.add_trace(
        go.Scatter(
            x=[raiz],
            y=[raiz],
            mode="markers",
            name=f"x* ≈ {raiz:.6f}",
            marker=dict(color=COLOR_ROOT, size=10),
        )
    )
    fig.update_layout(**PLOTLY_LAYOUT, title=plot_title(titulo_g))
    return fig


@router.post("/punto_fijo")
def punto_fijo(data: PuntoFijoInput):
    try:
        g = make_func(data.funcion_g)

        pasos = pie_teoria("punto_fijo") + [
            "━━━ FUNDAMENTO TEÓRICO (libro · punto fijo) ━━━",
            "Punto fijo: si f(x)=0 se reescribe como x=g(x),",
            "la iteración x_{n+1}=g(x_n) converge si |g'(x*)|<1.",
            "El punto de convergencia x* cumple x*=g(x*) (punto fijo).",
            "",
            "━━━ EJEMPLO CANÓNICO ━━━",
            "g(x)=cos(x), x₀=0.5  (converge porque |−sin(x*)|<1)",
            "n=1: x=0.500000, g(x)=0.877583, err=0.377583",
            "n=2: x=0.877583, g(x)=0.639012, err=0.238571",
            "n=3: x=0.639012, g(x)=0.802685, err=0.163673",
            "...converge en ~50 iters a x*≈0.739085",
            "",
            "━━━ TU EJERCICIO ━━━",
            f"g(x) = {data.funcion_g},  x₀ = {data.x0},  tol={data.tolerancia}",
        ]

        tabla = []
        x = data.x0

        for n in range(1, data.max_iter + 1):
            gx = g(x)
            error = abs(gx - x)
            pasos.append(f"n={n}: x={x:.8f}, g(x)={gx:.8f}, err={error:.8f}")
            tabla.append(
                {
                    "n": n,
                    "x_n": round(x, 10),
                    "g(x_n)": round(gx, 10),
                    "error": round(error, 10),
                }
            )
            if error < data.tolerancia:
                x = gx
                break
            x = gx

        raiz = tabla[-1]["g(x_n)"]
        pasos.append(f"✓ Convergencia en {len(tabla)} iteraciones. x* ≈ {raiz:.10f}")
        fig = _cobweb_plot(g, data.x0, tabla, f"x = g(x), g(x) = {data.funcion_g}")

        return {
            "ok": True,
            "resultado": raiz,
            "tabla": tabla,
            "grafico": fig.to_dict(),
            "info": f"Punto fijo ≈ {raiz:.10f} en {len(tabla)} iteraciones.",
            "error": None,
            "pasos": pasos,
        }
    except ValueError as e:
        return error_response(str(e))
    except Exception as e:
        return error_response(str(e))


@router.post("/aitken")
def aitken(data: AitkenInput):
    try:
        g = make_func(data.funcion_g)

        pasos = pie_teoria("aitken") + [
            "━━━ FUNDAMENTO TEÓRICO (libro · Aitken) ━━━",
            "Aitken Δ² acelera la convergencia de la iteración de punto fijo.",
            "Fórmula: x_acc = x₀ − (x₁−x₀)² / (x₂−2x₁+x₀)",
            "donde x₁=g(x₀) y x₂=g(x₁).",
            "Convergencia cuadrática (vs lineal de punto fijo directo).",
            "",
            "━━━ EJEMPLO CANÓNICO ━━━",
            "g(x)=cos(x), x₀=0.5",
            "n=1: x₀=0.500000, x₁=g(0.500000)=0.877583, x₂=g(0.877583)=0.639012",
            "     denom=0.639012−2(0.877583)+0.500000=−0.616154",
            "     x_acc=0.500000−(0.877583−0.500000)²/(−0.616154)=0.729727, err=0.229727",
            "n=2: → x_acc≈0.739085 ✓  (vs ~50 iters de punto fijo)",
            "",
            "━━━ TU EJERCICIO ━━━",
            f"g(x) = {data.funcion_g},  x₀ = {data.x0},  tol={data.tolerancia}",
        ]

        tabla = []
        x0 = data.x0

        for n in range(1, data.max_iter + 1):
            x1 = g(x0)
            x2 = g(x1)
            denom = x2 - 2 * x1 + x0
            if abs(denom) < 1e-14:
                break
            x_acc = x0 - (x1 - x0) ** 2 / denom
            error = abs(x_acc - x0)
            pasos.append(
                f"n={n}: x₀={x0:.8f}, x₁={x1:.8f}, x₂={x2:.8f} → x_acc={x_acc:.8f}, err={error:.8f}"
            )
            tabla.append(
                {
                    "n": n,
                    "x0": round(x0, 10),
                    "x1=g(x0)": round(x1, 10),
                    "x2=g(x1)": round(x2, 10),
                    "x_acelerado": round(x_acc, 10),
                    "error": round(error, 10),
                }
            )
            if error < data.tolerancia:
                break
            x0 = x_acc

        if not tabla:
            return error_response("No se pudo aplicar Aitken (denominador ~ 0).")

        raiz = tabla[-1]["x_acelerado"]
        pasos.append(f"✓ Convergencia en {len(tabla)} pasos. x* ≈ {raiz:.10f}")

        margen = max(abs(raiz), 1.0) * 0.5
        xx = np.linspace(raiz - margen, raiz + margen, 300)
        yy = [g(xi) for xi in xx]

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(x=list(xx), y=yy, mode="lines", name="g(x)", line=dict(color=COLOR_MAIN))
        )
        fig.add_trace(
            go.Scatter(
                x=list(xx),
                y=list(xx),
                mode="lines",
                name="y=x",
                line=dict(color="#6F6B78", dash="dash"),
            )
        )
        fig.add_trace(
            go.Scatter(
                x=[raiz],
                y=[raiz],
                mode="markers",
                name=f"x* ≈ {raiz:.6f}",
                marker=dict(color=COLOR_ROOT, size=10),
            )
        )
        fig.update_layout(**PLOTLY_LAYOUT, title=plot_title(f"Aitken Δ² · g(x) = {data.funcion_g}"))

        return {
            "ok": True,
            "resultado": raiz,
            "tabla": tabla,
            "grafico": fig.to_dict(),
            "info": f"Aitken: x* ≈ {raiz:.10f} en {len(tabla)} pasos.",
            "error": None,
            "pasos": pasos,
        }
    except ValueError as e:
        return error_response(str(e))
    except Exception as e:
        return error_response(str(e))


@router.post("/newton_raphson")
def newton_raphson(data: NewtonRaphsonInput):
    try:
        f = make_func(data.funcion)
        h = data.h_deriv

        pasos = pie_teoria("newton") + [
            "━━━ FUNDAMENTO TEÓRICO (libro · Newton–Raphson) ━━━",
            "Newton-Raphson: x_{n+1} = x_n − f(x_n)/f'(x_n)",
            "Derivada numérica: f'(x) ≈ [f(x+h)−f(x−h)]/(2h)  O(h²)",
            "Convergencia cuadrática: si x₀ cerca de raíz, error se eleva al cuadrado.",
            "",
            "━━━ EJEMPLO CANÓNICO ━━━",
            "f(x)=x²−2, x₀=2.0",
            "n=1: x=2.000000, f(x)=2.000000, f'(x)≈4.000000 → x_new=1.500000, err=0.500000",
            "n=2: x=1.500000, f(x)=0.250000, f'(x)≈3.000000 → x_new=1.416667, err=0.083333",
            "n=3: x=1.416667, f(x)=0.006944, f'(x)≈2.833334 → x_new=1.414216, err=0.002451",
            "n=4: x=1.414216, f(x)=0.000005, f'(x)≈2.828427 → x_new=1.414214, err=0.000002 ✓",
            "",
            "━━━ TU EJERCICIO ━━━",
            f"f(x) = {data.funcion},  x₀ = {data.x0},  tol={data.tolerancia}",
        ]

        tabla = []
        x = data.x0

        for n in range(1, data.max_iter + 1):
            fx = f(x)
            dfx = deriv(f, x, h)
            if abs(dfx) < 1e-14:
                return error_response(f"f'(x) ≈ 0 en x = {x:.6f}; no se puede continuar.")

            x_nuevo = x - fx / dfx
            error = abs(x_nuevo - x)
            pasos.append(
                f"n={n}: x={x:.8f}, f(x)={fx:.8f}, f'(x)≈{dfx:.8f} → x_new={x_nuevo:.8f}, err={error:.8f}"
            )
            tabla.append(
                {
                    "n": n,
                    "x_n": round(x, 8),
                    "f(x_n)": round(fx, 8),
                    "f'(x_n)": round(dfx, 8),
                    "x_{n+1}": round(x_nuevo, 8),
                    "error": round(error, 8),
                }
            )
            if error < data.tolerancia:
                x = x_nuevo
                break
            x = x_nuevo

        raiz = tabla[-1]["x_{n+1}"]
        pasos.append(f"✓ Convergencia en {len(tabla)} iteraciones. Raíz ≈ {raiz:.8f}")

        xs_iter = [r["x_n"] for r in tabla]
        span = max(xs_iter) - min(xs_iter) if len(xs_iter) > 1 else 2.0
        margen = max(span * 0.5, 1.0)
        x_plot = np.linspace(raiz - margen, raiz + margen, 500)
        y_plot = _plot_y_safe(f, x_plot)

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=list(x_plot),
                y=y_plot,
                mode="lines",
                name="f(x)",
                line=dict(color=COLOR_MAIN, width=2),
            )
        )
        fig.add_hline(y=0, line_color="#49454F", line_dash="dash")

        for r in tabla:
            xn = r["x_n"]
            fxn = r["f(x_n)"]
            dfn = r["f'(x_n)"]
            xt = np.linspace(xn - 0.4 * margen, xn + 0.4 * margen, 50)
            yt = fxn + dfn * (xt - xn)
            fig.add_trace(
                go.Scatter(
                    x=list(xt),
                    y=list(yt),
                    mode="lines",
                    line=dict(color=COLOR_POINTS, width=1),
                    showlegend=False,
                    opacity=0.5,
                )
            )

        fig.add_trace(
            go.Scatter(
                x=[raiz],
                y=[0],
                mode="markers",
                name=f"x* ≈ {raiz:.6f}",
                marker=dict(color=COLOR_ROOT, size=10),
            )
        )
        fig.update_layout(**PLOTLY_LAYOUT, title=plot_title(f"Newton-Raphson · f(x) = {data.funcion}"))

        return {
            "ok": True,
            "resultado": raiz,
            "tabla": tabla,
            "grafico": fig.to_dict(),
            "info": f"Newton-Raphson: raíz ≈ {raiz:.8f} en {len(tabla)} iteraciones.",
            "error": None,
            "pasos": pasos,
        }
    except ValueError as e:
        return error_response(str(e))
    except Exception as e:
        return error_response(str(e))
