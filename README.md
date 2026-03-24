# TSP Solver — Optimizador de Rutas Aéreas

Aplicación web en **Flask** que resuelve el **Problema del Viajante (TSP)** aplicado a rutas entre ciudades con aeropuertos. Calcula la ruta óptima (o aproximada) considerando distancias geográficas y tiempos de retraso en aeropuertos, y visualiza el resultado en un mapa interactivo.

---

## Tabla de contenidos

1. [Requisitos previos](#1-requisitos-previos)
2. [Instalación paso a paso](#2-instalación-paso-a-paso)
3. [Ejecución de la aplicación](#3-ejecución-de-la-aplicación)
4. [Uso de la interfaz web](#4-uso-de-la-interfaz-web)
5. [Formato del archivo de entrada](#5-formato-del-archivo-de-entrada)
6. [Algoritmos disponibles](#6-algoritmos-disponibles)
7. [Estructura del proyecto](#7-estructura-del-proyecto)
8. [Solución de errores comunes](#8-solución-de-errores-comunes)

---

## 1. Requisitos previos

Antes de comenzar, asegúrate de tener instalado:

- **Python 3.10 o superior**
  Verificar con:
  ```bash
  python --version
  ```
  Si no lo tienes, descárgalo desde [https://www.python.org/downloads/](https://www.python.org/downloads/)
  > Durante la instalación en Windows, marca la casilla **"Add Python to PATH"**.

- **pip** (gestor de paquetes de Python — viene incluido con Python)
  Verificar con:
  ```bash
  pip --version
  ```

---

## 2. Instalación paso a paso

### Paso 1 — Abrir terminal en la carpeta del proyecto

En Windows, abre el **Símbolo del sistema** o **PowerShell** y navega hasta la carpeta:

```bash
cd "c:\Users\Sergio\OneDrive\Escritorio\trabajo geolocalizacion\tsp_project"
```

### Paso 2 — Crear un entorno virtual (recomendado)

Un entorno virtual aísla las dependencias del proyecto para no afectar otras instalaciones de Python en tu sistema.

```bash
python -m venv venv
```

Esto crea una carpeta `venv/` dentro del proyecto.

### Paso 3 — Activar el entorno virtual

**En Windows (CMD):**
```bash
venv\Scripts\activate
```

**En Windows (PowerShell):**
```bash
venv\Scripts\Activate.ps1
```

**En macOS / Linux:**
```bash
source venv/bin/activate
```

Sabrás que está activo porque el prompt cambia a algo como:
```
(venv) C:\Users\Sergio\...>
```

### Paso 4 — Instalar las dependencias

```bash
pip install -r requirements.txt
```

Esto instala automáticamente:

| Librería | Versión mínima | Uso |
|---|---|---|
| `flask` | 3.0.0 | Framework web |
| `pandas` | 2.1.0 | Lectura y validación de archivos |
| `numpy` | 1.26.0 | Operaciones matriciales |
| `folium` | 0.15.0 | Generación del mapa interactivo |
| `werkzeug` | 3.0.0 | Utilidades Flask (subida de archivos) |

La instalación puede tardar 1-2 minutos. Al finalizar verás:
```
Successfully installed flask-x.x werkzeug-x.x ...
```

---

## 3. Ejecución de la aplicación

Con el entorno virtual activo y las dependencias instaladas, ejecuta:

```bash
python app.py
```

Deberías ver en la terminal:

```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

Abre tu navegador y entra a:

```
http://localhost:5000
```

> Para detener el servidor presiona `Ctrl + C` en la terminal.

---

## 4. Uso de la interfaz web

### Página principal (`/`)

1. **Selecciona un archivo** CSV o JSON con los datos de las ciudades (ver formato más abajo).
2. **Elige el algoritmo:**
   - **Vecino Más Cercano** — rápido, buena aproximación. Puedes elegir el índice de la ciudad de inicio.
   - **Algoritmo Genético** — más lento pero mejor calidad. Configura población, generaciones y tasa de mutación.
3. Haz clic en **"Calcular Ruta Óptima"**.

### Página de resultados (`/solve`)

- **Panel izquierdo:** métricas del resultado (ciudades, costo total, tiempo de cálculo) y la lista ordenada de paradas.
- **Panel derecho:** mapa interactivo con la ruta animada.
  - 🟢 Marcador verde = ciudad de inicio
  - 🔵 Marcador azul = escala intermedia
  - 🔴 Marcador rojo = última parada antes del retorno
  - La línea animada muestra el sentido del recorrido.

> También puedes descargar el archivo de ejemplo desde el enlace en la página principal.

---

## 5. Formato del archivo de entrada

El archivo debe ser **CSV** o **JSON** con exactamente estas cuatro columnas:

| Columna | Tipo | Descripción |
|---|---|---|
| `city` | texto | Nombre de la ciudad |
| `lat` | decimal | Latitud en grados decimales (-90 a 90) |
| `lon` | decimal | Longitud en grados decimales (-180 a 180) |
| `delay` | número | Tiempo promedio de retraso en el aeropuerto (minutos, ≥ 0) |

### Ejemplo CSV (`data/example.csv`)

```csv
city,lat,lon,delay
Madrid,40.4168,-3.7038,25
París,48.8566,2.3522,35
Londres,51.5074,-0.1278,45
Berlín,52.5200,13.4050,20
Roma,41.9028,12.4964,30
```

### Ejemplo JSON equivalente

```json
[
  {"city": "Madrid",  "lat": 40.4168, "lon": -3.7038, "delay": 25},
  {"city": "París",   "lat": 48.8566, "lon":  2.3522, "delay": 35},
  {"city": "Londres", "lat": 51.5074, "lon": -0.1278, "delay": 45}
]
```

**Reglas de validación:**
- Se requieren **mínimo 3 ciudades**.
- Tamaño máximo del archivo: **5 MB**.
- Los nombres de columna no distinguen mayúsculas/minúsculas.

---

## 6. Algoritmos disponibles

### Vecino Más Cercano (Nearest Neighbor)

Heurística greedy clásica. Desde la ciudad actual, siempre viaja a la ciudad **no visitada de menor costo**.

- **Complejidad:** O(n²)
- **Ventaja:** muy rápido, incluso con cientos de ciudades
- **Parámetro:** índice de ciudad de inicio (por defecto: 0)

### Algoritmo Genético

Metaheurística evolutiva que itera sobre una población de rutas candidatas.

- **Complejidad:** O(generaciones × población × n)
- **Ventaja:** produce soluciones de mejor calidad en instancias complejas
- **Parámetros configurables:**

| Parámetro | Valor por defecto | Descripción |
|---|---|---|
| Tamaño de población | 80 | Número de rutas candidatas por generación |
| Generaciones | 300 | Número de iteraciones evolutivas |
| Tasa de mutación | 0.02 | Probabilidad de mutar un cromosoma (0.0 – 0.5) |

### Fórmula de costo

```
costo(i → j) = distancia_haversine(i, j) + delay(j) × 14 km/min
```

El retraso aeroportuario del destino se convierte a kilómetros equivalentes asumiendo una velocidad crucero de 840 km/h, unificando ambos factores en la misma unidad.

---

## 7. Estructura del proyecto

```
tsp_project/
│
├── app.py                      # Aplicación Flask: rutas, carga, generación de mapa
│
├── algorithms/
│   ├── __init__.py
│   ├── haversine.py            # Cálculo de distancias y matriz de costos
│   ├── nearest_neighbor.py     # Heurística del vecino más cercano
│   └── genetic.py              # Algoritmo genético (OX + inversión + torneo)
│
├── templates/
│   ├── index.html              # Página principal (formulario)
│   └── results.html            # Página de resultados (tabla + mapa)
│
├── static/
│   └── css/style.css           # Estilos personalizados
│
├── data/
│   └── example.csv             # Archivo de ejemplo con 15 ciudades europeas
│
├── uploads/                    # Archivos subidos (creado automáticamente)
├── requirements.txt            # Dependencias Python
└── README.md                   # Este archivo
```

---

## 8. Solución de errores comunes

### `python` no se reconoce como comando
Asegúrate de que Python está en el PATH del sistema. Reinstala Python marcando **"Add Python to PATH"**, o usa `py` en lugar de `python` en Windows.

### Error al activar el entorno virtual en PowerShell
```
venv\Scripts\Activate.ps1 cannot be loaded because running scripts is disabled
```
Ejecuta primero:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### `ModuleNotFoundError: No module named 'flask'`
El entorno virtual no está activado. Ejecuta el paso de activación nuevamente antes de `python app.py`.

### `Address already in use` (puerto 5000 ocupado)
Cambia el puerto en la última línea de `app.py`:
```python
app.run(debug=True, port=5001)
```
Y accede a `http://localhost:5001`.

### Error al subir archivo: "Columnas faltantes"
Verifica que tu archivo tenga exactamente las columnas `city`, `lat`, `lon`, `delay` (sin espacios extra, cualquier capitalización es válida).

---

## Notas finales

- El modo `debug=True` en `app.py` es para desarrollo. En producción usa un servidor WSGI como **gunicorn**.
- Los archivos subidos se guardan temporalmente en `uploads/`. Puedes vaciar esa carpeta periódicamente.
- El archivo de ejemplo incluido (`data/example.csv`) contiene 15 ciudades europeas listas para probar.
