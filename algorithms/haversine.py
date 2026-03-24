"""
Módulo de cálculo de distancias geográficas usando la fórmula de Haversine
y construcción de la matriz de costos.
"""

import math
import numpy as np
import pandas as pd


EARTH_RADIUS_KM = 6371.0


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calcula la distancia en kilómetros entre dos puntos geográficos
    usando la fórmula de Haversine.

    Args:
        lat1, lon1: Coordenadas del punto origen (grados decimales).
        lat2, lon2: Coordenadas del punto destino (grados decimales).

    Returns:
        Distancia en kilómetros (float).
    """
    # Convertir grados a radianes
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))

    return EARTH_RADIUS_KM * c


def build_cost_matrix(cities: pd.DataFrame) -> np.ndarray:
    """
    Construye la matriz de costos asimétrica donde:
        costo(i → j) = haversine(i, j) + delay(j)

    El retraso del aeropuerto destino se suma en km equivalentes
    (1 minuto ≈ 14 km a velocidad crucero ~840 km/h).

    Args:
        cities: DataFrame con columnas [city, lat, lon, delay].

    Returns:
        Matriz NumPy de forma (n, n) con los costos entre pares de ciudades.
        La diagonal principal es infinita (no viaje a sí mismo).
    """
    DELAY_TO_KM = 840 / 60  # km por minuto a velocidad crucero

    n = len(cities)
    matrix = np.full((n, n), np.inf)

    lats = cities['lat'].values
    lons = cities['lon'].values
    delays = cities['delay'].values

    for i in range(n):
        for j in range(n):
            if i != j:
                dist = haversine(lats[i], lons[i], lats[j], lons[j])
                # El retraso en destino se convierte a km equivalentes
                matrix[i][j] = dist + delays[j] * DELAY_TO_KM

    return matrix
