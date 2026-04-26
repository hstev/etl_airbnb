# ETL Airbnb

## Descripción del proyecto

Este proyecto implementa un proceso ETL (Extract, Transform, Load) para datos de Airbnb.

- Extracción: obtiene información desde MongoDB de las colecciones `listings`, `reviews` y `calendar`.
- Transformación: limpia duplicados, convierte fechas, genera columnas derivadas y unifica datos.
- Carga: guarda el resultado final en SQLite (`data/airbnb.db`) y exporta a Excel (`data/airbnb.xlsx`) o CSV si el volumen supera el límite de Excel.

## Objetivo

Construir un pipeline reproducible de integración y preparación de datos de Airbnb para análisis posterior, asegurando:

- consistencia de datos,
- trazabilidad mediante logs,
- persistencia en formatos aptos para análisis.

## Datasets fuente

Este ETL utiliza los datasets públicos de Inside Airbnb para Buenos Aires (corte 2026-01-25):

- listings: https://data.insideairbnb.com/argentina/ciudad-aut%C3%B3noma-de-buenos-aires/buenos-aires/2026-01-25/data/listings.csv.gz
- calendar: https://data.insideairbnb.com/argentina/ciudad-aut%C3%B3noma-de-buenos-aires/buenos-aires/2026-01-25/data/calendar.csv.gz
- reviews: https://data.insideairbnb.com/argentina/ciudad-aut%C3%B3noma-de-buenos-aires/buenos-aires/2026-01-25/data/reviews.csv.gz

## Estructura general

- `main.py`: orquesta todo el flujo ETL.
- `src/extraccion.py`: extracción desde MongoDB.
- `src/transformacion.py`: limpieza y transformación.
- `src/carga.py`: carga en SQLite y exportación de archivos.
- `data/`: resultados generados del proceso.
- `logs/`: archivos de log por ejecución.

## Instalación

### 1) Crear entorno virtual

En Linux/macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

En Windows (PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2) Instalar dependencias

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Dependencias principales del proyecto:

- pandas
- pymongo

### 3) Ejecutar el proyecto

Antes de ejecutar, asegúrate de tener MongoDB en ejecución y de contar con la base `airbnb_mx` con las colecciones esperadas.

Nota sobre precios: en esta versión, `listings` puede incluir `price` además de `calendar`. El ETL prioriza `calendar.price` (precio por fecha) y usa `listings.price` como respaldo cuando falte valor en `calendar`.

```bash
python main.py
```

## Integrantes del grupo y responsabilidades

Actualiza esta tabla con los nombres reales del equipo.

| Integrante | Responsabilidad principal |
|---|---|
| Harol Stiven Restrepo | Extracción de datos (MongoDB), validación de conexión y estructura de colecciones |
| Juan Jose Alcaraz | Transformación de datos, reglas de limpieza y calidad |
| Cristian Patiño Jaramillo | Carga de datos (SQLite/Excel), pruebas de salida y documentación |

## Ejemplo de ejecución del proceso ETL

1. Activar entorno virtual e instalar dependencias.
2. Ejecutar:

```bash
python main.py
```

3. Verificar archivos de salida en `data/`:

- `airbnb.db` con la tabla `airbnb`
- `airbnb.xlsx` (o `airbnb.csv` si el dataset es muy grande)

4. Verificar log en `logs/`, por ejemplo:

```text
2026-04-06 10:15:03,120 - INFO - Conectado a MongoDB: airbnb_mx
2026-04-06 10:15:03,981 - INFO - Iniciando transformación
2026-04-06 10:15:05,444 - INFO - Dataset final: 82345 filas
2026-04-06 10:15:05,912 - INFO - Datos cargados en SQLite
2026-04-06 10:15:07,101 - INFO - Archivo Excel generado: data/airbnb.xlsx
2026-04-06 10:15:07,102 - INFO - ETL completado correctamente
```
