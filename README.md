# Taller S04 · Del dato crudo a una API consultable

Optativa II · 7792 · Universidad Cooperativa de Colombia

Proyecto que recorre el camino completo de un conjunto de datos: exploración,
detección de anomalías, limpieza reproducible, versionado con Git y publicación
como API consultable.

## El problema

`pedidos_sucio.csv` contiene 145 registros de una plataforma de pedidos de
comida con anomalías intencionales. Un análisis ejecutado sobre esos datos
corre sin errores y devuelve resultados con apariencia confiable, pero las
conclusiones son incorrectas.

Ejemplo concreto: con los datos sin tratar, Efectivo y Tarjeta empatan como
método de pago más usado (51 cada uno). Al unificar las variantes de escritura
(`tarjeta`, `TARJETA`, `" efectivo "`), Tarjeta pasa a 53 y Efectivo a 52. La
conclusión cambia por unas mayúsculas y un espacio invisible.

## Anomalías encontradas

| # | Anomalía | Casos | Efecto |
|---|---|---|---|
| 1 | Filas duplicadas | 5 | $139.000 en ventas inexistentes |
| 2 | Variantes de escritura en `metodo_pago` | 7 → 3 | Fragmenta las frecuencias |
| 3 | Variantes de escritura en `estado` | 6 → 3 | Filtros incompletos |
| 4 | Cantidades negativas | 2 | Ventas negativas |
| 5 | Precios faltantes | 2 | `.sum()` los omite en silencio |
| 6 | Fechas imposibles | 2 | Rompe el análisis temporal |
| 7 | Tiempos fuera de rango | 2 | Desviación inflada al doble |
| 8 | Producto/categoría incoherente | 1 | Ventas asignadas a la categoría errónea |

Los 31 valores vacíos en `tiempo_entrega_min` **no** son un error: corresponden
a pedidos cancelados o en preparación que nunca se entregaron.

## Resultado

| Métrica | Antes | Después |
|---|---|---|
| Filas | 145 | 131 |
| Ventas entregadas | 2.536.000 | 2.307.000 |
| Media tiempo entrega | 31.85 min | 30.21 min |
| Mediana tiempo entrega | 30.0 min | 29.5 min |
| **Desviación estándar** | **22.26** | **9.16** |
| Métodos de pago distintos | 7 | 3 |
| Estados distintos | 6 | 3 |

La desviación estándar cayó un 59%: dos valores extremos (-5 min y 240 min)
entre 131 registros la mantenían al doble de su valor real. La mediana apenas
se movió, lo que confirma que era robusta desde el principio.

## Estructura

```
├── Taller_S04_Colab.ipynb      Análisis, hallazgos y 8 reglas de limpieza
├── main.py                     API FastAPI
├── requirements.txt            Dependencias
├── resumen.json                Métricas de los datos tratados
└── datos/
    ├── pedidos_sucio.csv       Fuente original (no se edita)
    └── pedidos_limpios.csv     Resultado del tratamiento
```

## API

Publicada en: `http://130.94.110.47:8000`

| Ruta | Devuelve |
|---|---|
| `GET /salud` | Estado del servicio y disponibilidad de archivos |
| `GET /resumen` | Métricas calculadas sobre los datos tratados |
| `GET /pedidos?estado=Entregado&limite=3` | Pedidos filtrados |
| `GET /docs` | Documentación interactiva (generada por FastAPI) |

### Ejecutar localmente

```bash
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

## Reproducibilidad

`pedidos_sucio.csv` nunca se modifica. Toda la limpieza se aplica en Python y
puede repetirse ejecutando el notebook de principio a fin. Cada regla imprime
qué filas va a retirar antes de retirarlas, de modo que el proceso es
auditable.

## Historial

El repositorio conserva el análisis realizado con los datos originales y el
posterior a la limpieza. La comparación se verifica con:

```bash
git diff <commit-inicial> HEAD -- resumen.json
```