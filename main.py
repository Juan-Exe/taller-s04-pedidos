from fastapi import FastAPI
from pathlib import Path
import json
import csv

BASE = Path(__file__).parent
RUTA_RESUMEN = BASE / "resumen.json"
RUTA_PEDIDOS = BASE / "datos" / "pedidos_limpios.csv"

app = FastAPI(
    title="API Taller S04 - Pedidos",
    description="Consulta de métricas y pedidos a partir de datos tratados",
    version="1.0.0"
)


def leer_pedidos():
    with open(RUTA_PEDIDOS, encoding="utf-8") as f:
        return list(csv.DictReader(f))


@app.get("/")
def raiz():
    return {
        "mensaje": "API del Taller S04",
        "rutas": ["/salud", "/resumen", "/pedidos", "/docs"]
    }


@app.get("/salud")
def salud():
    return {
        "estado": "ok",
        "resumen_disponible": RUTA_RESUMEN.exists(),
        "datos_disponibles": RUTA_PEDIDOS.exists()
    }


@app.get("/resumen")
def resumen():
    with open(RUTA_RESUMEN, encoding="utf-8") as f:
        return json.load(f)


@app.get("/pedidos")
def pedidos(estado: str | None = None, categoria: str | None = None, limite: int = 10):
    filas = leer_pedidos()

    if estado:
        filas = [f for f in filas if f["estado"].lower() == estado.lower()]
    if categoria:
        filas = [f for f in filas if f["categoria"].lower() == categoria.lower()]

    return {
        "total_encontrados": len(filas),
        "limite_aplicado": limite,
        "pedidos": filas[:limite]
    }