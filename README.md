# Modelado y Simulación — UADE 3.1.025
**Prof. Ing. Omar J. Cáceres · 2026**

Herramienta de estudio para el parcial. Dos modos de uso: app web interactiva o scripts de consola.

---

## Instalación

```bash
cd modelado_app
python -m pip install -r requirements.txt
```

En Windows podés usar **`run.bat`** (doble clic o consola en `modelado_app`): instala dependencias y levanta el servidor.  
Usá siempre `python -m pip` si el comando `pip` no está en el PATH.

---

## Modo Web (recomendado para el parcial)

```bash
cd modelado_app
python main.py
```

Abrir en `http://localhost:8000`

`main.py` resuelve **rutas con `Path` absoluto** al directorio del proyecto (`static/`, `ejercicios.json`), así que también funciona si ejecutás Python desde otra carpeta siempre que invoques `modelado_app/main.py` correctamente.

### Si no cargan CSS/JS o ves 404 en `/static`

Suele ser por abrir `index.html` como archivo (`file://`). Tenés que usar el servidor (`python main.py`) en `http://localhost:8000`.

### Si `python` no se reconocé

Instalá Python desde [python.org](https://www.python.org/downloads/) y marcá **“Add Python to PATH”**, o usá la tienda de Microsoft solo si instala el runtime real (no el stub que abre la Store).

### Secciones disponibles

| Capítulo | Sección | Métodos |
|---|---|---|
| Cap. I | Raíces | Bisección, Punto Fijo, Aitken, Newton-Raphson |
| Cap. I | Interpolación | Lagrange, Diferencias Finitas, Derivar Tabla |
| Cap. I | Integración | Trapecio, Rectángulo, Simpson 1/3, Simpson 3/8 |
| Cap. I | Monte Carlo | Integral, Rechazo, π, Integral Doble |
| Cap. I | EDO/RK4 | Euler, Heun, Runge-Kutta 4 |
| Cap. II | Sistemas Lineales 2D | Análisis, Diagrama de Fase |
| Cap. II | No Lineales | Equilibrios, Fase, Lyapunov |
| Cap. II | Bifurcaciones | Diagrama 1D, Lorenz, Ciclo Límite |

### Uso de chips de ejercicios

Cada sección tiene los ejercicios del TP precargados como chips.
Hacé clic en el chip → se cargan los parámetros → "Resolver".

---

## Modo Consola (sin servidor)

Cada script es independiente — solo necesita `numpy`, `scipy`, `matplotlib`, `tabulate`, `sympy`.

```bash
python scripts/01_raices.py
python scripts/02_interpolacion.py
python scripts/03_integracion.py
python scripts/04_montecarlo.py
python scripts/05_edo.py
python scripts/06_sistemas_lineales.py
python scripts/07_no_lineales.py
python scripts/08_bifurcaciones.py
```

---

## Estructura

```
modelado_app/
├── main.py                  ← FastAPI + rutas
├── metodos/                 ← Módulos de cálculo (API)
│   ├── raices.py
│   ├── interpolacion.py
│   ├── integracion.py
│   ├── montecarlo.py
│   ├── edo.py
│   ├── sistemas_lineales.py
│   ├── no_lineales.py
│   └── bifurcaciones.py
├── static/                  ← Frontend SPA
│   ├── index.html
│   ├── style.css
│   └── app.js
├── scripts/                 ← Scripts standalone consola
│   ├── 01_raices.py
│   ├── 02_interpolacion.py
│   ├── 03_integracion.py
│   ├── 04_montecarlo.py
│   ├── 05_edo.py
│   ├── 06_sistemas_lineales.py
│   ├── 07_no_lineales.py
│   └── 08_bifurcaciones.py
├── ejercicios.json          ← Ejercicios del TP
├── requirements.txt
└── README.md
```

---

## API REST

La API está disponible en `http://localhost:8000/docs` (Swagger UI automático de FastAPI).

Todos los endpoints usan `POST` y devuelven:
```json
{
  "ok": true,
  "resultado": ...,
  "tabla": [...],
  "grafico": {...},
  "info": "Converge en N iteraciones.",
  "error": null
}
```
