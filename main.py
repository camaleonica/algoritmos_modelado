"""
Servidor FastAPI — Modelado y Simulación UADE 3.1.025.

Rutas siempre relativas al directorio de este archivo (funciona desde cualquier cwd).
"""

import json
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Modelado y Simulación — UADE 3.1.025")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

from metodos import bifurcaciones, edo, integracion, interpolacion, montecarlo, no_lineales, raices, sistemas_lineales

app.include_router(raices.router, prefix="/api/raices", tags=["Raíces"])
app.include_router(interpolacion.router, prefix="/api/interpolacion", tags=["Interpolación"])
app.include_router(integracion.router, prefix="/api/integracion", tags=["Integración"])
app.include_router(montecarlo.router, prefix="/api/montecarlo", tags=["Monte Carlo"])
app.include_router(edo.router, prefix="/api/edo", tags=["EDO"])
app.include_router(sistemas_lineales.router, prefix="/api/sistemas", tags=["Sistemas Lineales"])
app.include_router(no_lineales.router, prefix="/api/nolineales", tags=["No Lineales"])
app.include_router(bifurcaciones.router, prefix="/api/bifurcaciones", tags=["Bifurcaciones"])

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


@app.get("/")
def root():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/api/ejercicios")
def get_ejercicios():
    path = BASE_DIR / "ejercicios.json"
    with open(path, encoding="utf-8") as f:
        return json.load(f)


@app.get("/api/ejercicios_resueltos")
def get_ejercicios_resueltos():
    path = BASE_DIR / "ejercicios_resueltos.json"
    with open(path, encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    import os

    # Asegura imports y recarga desde la carpeta de la app aunque se lance desde otro cwd.
    os.chdir(BASE_DIR)
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
