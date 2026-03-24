"""
Algoritmo de Ruta Más Rápida — modelo de tiempo realista por tramos aéreos.

Modelo de tiempo total por tramo (i → j) en minutos:
─────────────────────────────────────────────────────
  tiempo(i→j) = T_salida(i) + T_vuelo(i,j) + T_llegada(j)

  T_salida(i)   = (checkin_seguridad[i] + embarque[i]) × congestión[i]
  T_vuelo(i,j)  = (distancia_km / VELOCIDAD_CRUCERO) × 60 + OVERHEAD_SUELO
  T_llegada(j)  = (retraso[j] + recogida_equipaje[j]) × congestión[j]

Parámetros de referencia (datos promedio de aeropuertos italianos, 2024):
  - Velocidad crucero: 840 km/h
  - Overhead suelo: 35 min (rodaje + despegue + aterrizaje + rodaje)
  - Check-in + seguridad: 25–80 min según tamaño del hub
  - Embarque: 15–45 min según tamaño del hub
  - Recogida de equipaje: 15–40 min según congestión
  - Factor de congestión: 1.0 (aeropuerto pequeño) hasta 1.45 (FCO)

Algoritmo: Vecino Más Cercano desde todos los inicios + mejora 2-opt local search.
  - NN: O(n² × n_starts) para encontrar buenas soluciones iniciales
  - 2-opt: O(n²) por iteración, converge en pocos pasos para instancias < 20 ciudades
"""

import numpy as np
import pandas as pd
from typing import List, Tuple, Dict

from algorithms.haversine import haversine

# ── Constantes físicas ────────────────────────────────────────────────────────
CRUISE_SPEED_KMH  = 840.0   # velocidad crucero promedio vuelos comerciales (km/h)
GROUND_OVERHEAD   = 35.0    # minutos: taxi salida + despegue + aterrizaje + taxi llegada


# ── Construcción de matriz de tiempos ─────────────────────────────────────────

def build_time_matrix(cities: pd.DataFrame):
    """
    Construye la matriz de tiempos (en minutos) y los vectores de desglose.

    Args:
        cities: DataFrame con columnas:
                city, lat, lon, delay, checkin_security, boarding,
                baggage_claim, congestion

    Returns:
        time_matrix  : ndarray (n×n) — tiempo total por tramo en minutos
        depart_times : ndarray (n,)  — tiempo en aeropuerto ORIGEN (min)
        arrive_times : ndarray (n,)  — tiempo en aeropuerto DESTINO (min)
    """
    n = len(cities)

    lats       = cities['lat'].values.astype(float)
    lons       = cities['lon'].values.astype(float)
    checkin    = cities['checkin_security'].values.astype(float)
    boarding   = cities['boarding'].values.astype(float)
    baggage    = cities['baggage_claim'].values.astype(float)
    delay      = cities['delay'].values.astype(float)
    congestion = cities['congestion'].values.astype(float)

    # Tiempo que el pasajero pasa en el aeropuerto DE SALIDA
    # (check-in + seguridad + embarque, multiplicado por el factor de congestión)
    depart_times = (checkin + boarding) * congestion

    # Tiempo que el pasajero pierde en el aeropuerto DE LLEGADA
    # (retraso operativo + recogida de equipaje, multiplicado por congestión)
    arrive_times = (delay + baggage) * congestion

    time_matrix = np.full((n, n), np.inf)

    for i in range(n):
        for j in range(n):
            if i != j:
                dist_km   = haversine(lats[i], lons[i], lats[j], lons[j])
                flight_min = (dist_km / CRUISE_SPEED_KMH) * 60.0 + GROUND_OVERHEAD
                time_matrix[i][j] = depart_times[i] + flight_min + arrive_times[j]

    return time_matrix, depart_times, arrive_times


# ── Funciones auxiliares del algoritmo ───────────────────────────────────────

def _route_total_time(route: List[int], matrix: np.ndarray) -> float:
    """Calcula el tiempo total de un ciclo completo (incluyendo regreso al inicio)."""
    total = sum(matrix[route[i]][route[i + 1]] for i in range(len(route) - 1))
    total += matrix[route[-1]][route[0]]
    return total


def _nn_from_start(matrix: np.ndarray, start: int) -> List[int]:
    """
    Construye una ruta inicial con la heurística del Vecino Más Cercano
    comenzando desde la ciudad 'start'.
    """
    n = len(matrix)
    visited = [False] * n
    route   = [start]
    visited[start] = True
    current = start

    for _ in range(n - 1):
        costs = matrix[current].copy()
        for k, v in enumerate(visited):
            if v:
                costs[k] = np.inf
        nxt = int(np.argmin(costs))
        route.append(nxt)
        visited[nxt] = True
        current = nxt

    return route


def _two_opt(route: List[int], matrix: np.ndarray) -> Tuple[List[int], float]:
    """
    Mejora 2-opt: prueba invertir cada par de segmentos de la ruta.
    Si la inversión reduce el tiempo total, acepta el cambio.
    Repite hasta que ninguna inversión mejore la solución.

    Ejemplo visual:
        Antes:  A → B → C → D → E → A
        Prueba: A → C → B → D → E → A  (invierte segmento B–C)
        Si es más rápido, lo acepta.
    """
    best      = route[:]
    best_time = _route_total_time(best, matrix)
    improved  = True
    n         = len(best)

    while improved:
        improved = False
        for i in range(1, n - 1):
            for j in range(i + 1, n):
                # Invertir el segmento [i .. j]
                candidate = best[:i] + best[i:j + 1][::-1] + best[j + 1:]
                new_time  = _route_total_time(candidate, matrix)
                if new_time < best_time - 1e-9:
                    best      = candidate
                    best_time = new_time
                    improved  = True

    return best, best_time


# ── Algoritmo principal ───────────────────────────────────────────────────────

def fastest_route_solve(
    cities: pd.DataFrame,
    time_matrix: np.ndarray,
    depart_times: np.ndarray,
    arrive_times: np.ndarray,
) -> Tuple[List[int], float, List[Dict]]:
    """
    Calcula la ruta más rápida usando NN (todos los inicios) + mejora 2-opt.

    Estrategia:
      1. Ejecutar Vecino Más Cercano desde CADA ciudad como punto de inicio.
      2. Aplicar 2-opt a cada solución inicial para mejorarla localmente.
      3. Devolver la ruta de menor tiempo total.

    Args:
        cities       : DataFrame de ciudades seleccionadas
        time_matrix  : Matriz de tiempos (n×n) en minutos
        depart_times : Tiempo en aeropuerto de salida por ciudad (n,)
        arrive_times : Tiempo en aeropuerto de llegada por ciudad (n,)

    Returns:
        route          : Lista de índices en orden de visita
        total_time_min : Tiempo total del ciclo en minutos
        legs           : Lista de dicts con desglose detallado por tramo
    """
    n = len(cities)
    best_route, best_time = None, float('inf')

    for start in range(n):
        initial       = _nn_from_start(time_matrix, start)
        route, t_time = _two_opt(initial, time_matrix)
        if t_time < best_time:
            best_time  = t_time
            best_route = route

    # ── Construir desglose detallado por tramo ────────────────────────────────
    lats = cities['lat'].values.astype(float)
    lons = cities['lon'].values.astype(float)

    legs = []
    full_cycle = best_route + [best_route[0]]

    for k in range(len(full_cycle) - 1):
        i = full_cycle[k]
        j = full_cycle[k + 1]

        dist_km    = haversine(lats[i], lons[i], lats[j], lons[j])
        flight_min = round((dist_km / CRUISE_SPEED_KMH) * 60.0 + GROUND_OVERHEAD, 1)
        dep_min    = round(float(depart_times[i]), 1)
        arr_min    = round(float(arrive_times[j]), 1)

        legs.append({
            'from_city':  str(cities.iloc[i]['city']),
            'to_city':    str(cities.iloc[j]['city']),
            'dist_km':    round(dist_km),
            'depart_min': dep_min,    # tiempo aeropuerto de salida
            'flight_min': flight_min, # tiempo en vuelo
            'arrive_min': arr_min,    # tiempo aeropuerto de llegada
            'leg_total':  round(dep_min + flight_min + arr_min, 1),
        })

    return best_route, round(best_time, 1), legs


# ── Utilidad de formato ───────────────────────────────────────────────────────

def format_minutes(minutes: float) -> str:
    """Convierte minutos a formato legible 'Xh Ym'."""
    h = int(minutes) // 60
    m = int(minutes) % 60
    if h == 0:
        return f"{m} min"
    return f"{h}h {m:02d}min"
