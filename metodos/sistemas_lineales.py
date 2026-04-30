"""Sistemas lineales 2D Ẋ = AX — análisis y diagrama de fase."""

import numpy as np
import plotly.graph_objects as go
from fastapi import APIRouter
from pydantic import BaseModel
from scipy.integrate import solve_ivp

from metodos.caceres_libro import pie_teoria
from metodos.util import COLOR_ALT, COLOR_MAIN, COLOR_POINTS, PLOTLY_LAYOUT, error_response, plot_title

router = APIRouter()


class SistemaLinealInput(BaseModel):
    a11: float
    a12: float
    a21: float
    a22: float
    condiciones_iniciales: list[list[float]] = [[1, 0], [-1, 0], [0, 1], [0, -1]]
    t_max: float = 10.0


def clasificar(tau, delta, disc):
    eps = 1e-9
    if delta < -eps:
        return "Punto silla", "Inestable"
    if abs(delta) < eps:
        return "Degenerado", "Indeterminado"
    if tau < -eps and disc < -eps:
        return "Espiral estable", "Asintóticamente estable"
    if tau > eps and disc < -eps:
        return "Espiral inestable", "Inestable"
    if abs(tau) < eps and disc < -eps:
        return "Centro", "Estable (no asintótico)"
    if tau < -eps and disc > eps:
        return "Nodo estable", "Asintóticamente estable"
    if tau > eps and disc > eps:
        return "Nodo inestable", "Inestable"
    if abs(disc) < eps and tau < -eps:
        return "Nodo estelar estable", "Asintóticamente estable"
    if abs(disc) < eps and tau > eps:
        return "Nodo estelar inestable", "Inestable"
    return "Indeterminado", "Indeterminado"


def diagrama_fase_fig(A, trayectorias, tipo):
    xr = np.linspace(-3, 3, 18)
    yr = np.linspace(-3, 3, 18)
    X, Y = np.meshgrid(xr, yr)
    U = A[0, 0] * X + A[0, 1] * Y
    V = A[1, 0] * X + A[1, 1] * Y
    norm = np.sqrt(U ** 2 + V ** 2) + 1e-10
    Un, Vn = U / norm, V / norm

    sx, sy = [], []
    scale = 0.22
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
            hoverinfo="skip",
        )
    )

    for k, tr in enumerate(trayectorias):
        fig.add_trace(
            go.Scatter(
                x=tr["x"],
                y=tr["y"],
                mode="lines",
                name=f"tray {k+1}",
                line=dict(color=COLOR_MAIN if k % 2 == 0 else COLOR_ALT, width=2),
            )
        )

    fig.add_trace(
        go.Scatter(
            x=[0],
            y=[0],
            mode="markers",
            name="origen",
            marker=dict(color=COLOR_POINTS, size=10),
        )
    )
    fig.update_layout(**PLOTLY_LAYOUT, title=plot_title(f"Diagrama de fase · {tipo}"))
    return fig


@router.post("/analizar")
def analizar(data: SistemaLinealInput):
    try:
        A = np.array([[data.a11, data.a12], [data.a21, data.a22]])
        tau = np.trace(A)
        delta = np.linalg.det(A)
        disc = tau ** 2 - 4 * delta
        eigenvalues, _ = np.linalg.eig(A)

        tipo, estabilidad = clasificar(float(tau), float(delta), float(disc))

        trayectorias = []
        for ci in data.condiciones_iniciales:
            sol = solve_ivp(
                lambda t, y: A @ y,
                [0, data.t_max],
                ci,
                dense_output=True,
                max_step=0.05,
            )
            trayectorias.append({"x": sol.y[0].tolist(), "y": sol.y[1].tolist()})

        fig = diagrama_fase_fig(A, trayectorias, tipo)

        pasos = pie_teoria("sist_lineales_2d") + [
            "━━━ CRITERIOS DEL LIBRO (plano τ–Δ) ━━━",
            "τ = tr(A), Δ = det(A), discriminante τ²−4Δ fija el tipo de punto en el origen.",
            "Autovalores λ: analizar parte real (estabilidad) e imaginaria (oscilación).",
            "",
            "━━━ TU MATRIZ A ━━━",
            f"A = [[{data.a11}, {data.a12}], [{data.a21}, {data.a22}]]",
            f"τ = {tau:.6f},  Δ = {delta:.6f},  τ²−4Δ = {disc:.6f}",
            f"λ₁ ≈ {eigenvalues[0]},  λ₂ ≈ {eigenvalues[1]}",
            f"⇒ Clasificación: {tipo}. Estabilidad cualitativa: {estabilidad}.",
            "Las trayectorias del gráfico se obtienen integrando Ẋ=AX (mismo formalismo que en el texto).",
        ]

        return {
            "ok": True,
            "resultado": {
                "tau": float(tau),
                "delta": float(delta),
                "disc": float(disc),
                "lambda1": str(eigenvalues[0]),
                "lambda2": str(eigenvalues[1]),
                "tipo": tipo,
                "estabilidad": estabilidad,
                "re_lambda": float(np.real(eigenvalues[0])),
                "im_lambda": float(np.imag(eigenvalues[0])),
            },
            "tabla": [],
            "grafico": fig.to_dict(),
            "info": f"Tipo: {tipo}. Estabilidad: {estabilidad}.",
            "error": None,
            "pasos": pasos,
        }
    except Exception as e:
        return error_response(str(e))


@router.post("/fase")
def solo_fase(data: SistemaLinealInput):
    """Mismo análisis graficando solo trayectorias y campo (endpoint dedicado)."""
    return analizar(data)
