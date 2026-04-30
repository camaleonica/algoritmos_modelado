"""
Referencias explícitas al texto base del curso:

    Omar J. Cáceres — «Fundamentos de Modelado y Simulación»
    Segunda edición 2026 · UADE · asignatura 3.1.025

Las páginas citadas corresponden al **índice** del PDF de la obra (numeración interna
del documento). Sirven para enlazar cada módulo de la app con el capítulo y sección
donde se desarrolla el razonamiento teórico (Bolzano, cotas de error, orden de
convergencia, etc.).
"""

from __future__ import annotations

LIBRO_TITULO = "Fundamentos de Modelado y Simulación"
LIBRO_AUTOR = "Ing. Omar J. Cáceres"
LIBRO_EDICION = "2ª edición"
LIBRO_ANIO = "2026"
MATERIA = "Modelado y Simulación — UADE 3.1.025"

# (pág. inicio, pág. fin aprox., descripción como en el índice del PDF)
_REF: dict[str, tuple[int, int, str, str]] = {
    # Capítulo I — métodos numéricos
    "intro_num": (5, 7, "Cap. I", "Introducción a métodos numéricos, error absoluto/relativo, criterios de parada (Tabla 1 métodos)"),
    "biseccion": (8, 10, "Cap. I", "Búsqueda binaria de raíces"),
    "punto_fijo": (11, 12, "Cap. I", "Método del punto fijo"),
    "aitken": (13, 14, "Cap. I", "Método de aceleración Aitken"),
    "newton": (15, 19, "Cap. I", "Método de Newton–Raphson"),
    "lagrange": (20, 23, "Cap. I", "Polinomio interpolante de Lagrange"),
    "dif_finitas": (24, 26, "Cap. I", "Diferencias finitas"),
    "newton_cotes": (27, 35, "Cap. I", "Reglas de Newton–Cotes (rectángulo, trapecio, Simpson)"),
    "montecarlo": (36, 43, "Cap. I", "Método de Monte Carlo"),
    "edo": (44, 50, "Cap. I", "Ecuaciones diferenciales: Euler, Heun, Runge–Kutta 4"),
    # Capítulo II — sistemas dinámicos
    "sistemas_intro": (58, 60, "Cap. II", "Sistemas dinámicos — conceptos básicos"),
    "bifurcaciones": (71, 74, "Cap. II", "Bifurcaciones"),
    "hopf": (75, 77, "Cap. II", "Bifurcación tipo Hopf"),
    "lorenz": (78, 78, "Cap. II", "Sistema de Lorenz"),
    "sist_lineales_2d": (79, 90, "Cap. II", "Sistemas dinámicos lineales 2D"),
    "sist_no_lineales": (95, 97, "Cap. II", "Sistemas dinámicos no lineales"),
    "lyapunov": (99, 103, "Cap. II", "Estabilidad de Lyapunov (directa)"),
    "poincare_bendixson": (104, 106, "Cap. II", "Teorema de Poincaré–Bendixson y ciclos límite"),
}


def cita_bibliografica_corta() -> str:
    """Una línea para footers o ayudas."""
    return (
        f"{LIBRO_AUTOR}, «{LIBRO_TITULO}», {LIBRO_EDICION} ({LIBRO_ANIO}), {MATERIA}."
    )


def pie_teoria(clave: str) -> list[str]:
    """
    Bloque para **anteponer** a la lista `pasos` de cada endpoint.
    Conecta el procedimiento numérico con la sección del libro donde está el marco teórico.
    """
    if clave not in _REF:
        return []
    p0, p1, cap, tema = _REF[clave]
    rango = f"pp. {p0}" if p0 == p1 else f"pp. {p0}–{p1}"
    return [
        "━━━ BASE TEÓRICA · texto del curso (Cáceres, 2ª ed. 2026) ━━━",
        f"«{LIBRO_TITULO}» — {LIBRO_AUTOR}, {LIBRO_EDICION} ({LIBRO_ANIO}), {MATERIA}.",
        f"{cap}: {tema} — en el PDF del libro, {rango} (según índice).",
        "Razonamiento: seguí el mismo hilo que en esas páginas (hipótesis → algoritmo → cota o criterio de parada).",
        "Abajo: ejemplo/resumen ya incluido en la app + desarrollo completo de tu caso (no solo el número final).",
        "",
    ]


def pie_teoria_edo() -> list[str]:
    """EDO combina varias subsecciones consecutivas en Cap. I."""
    return [
        "━━━ BASE TEÓRICA · texto del curso (Cáceres, 2ª ed. 2026) ━━━",
        f"«{LIBRO_TITULO}» — {LIBRO_AUTOR}, {LIBRO_EDICION} ({LIBRO_ANIO}), {MATERIA}.",
        "Cap. I: Ecuaciones diferenciales (intro ~44–45); Euler (46–47); Heun / Euler mejorado (48–49); Runge–Kutta 4 (50+).",
        "En el libro: construcción de las fórmulas por desarrollo de Taylor / pendientes auxiliares k₁…k₄.",
        "Abajo: procedimiento comparativo paso a paso para tus datos.",
        "",
    ]