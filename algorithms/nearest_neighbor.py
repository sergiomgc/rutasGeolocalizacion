"""
Heurística del Vecino Más Cercano (Nearest Neighbor) para el TSP.
Complejidad: O(n²) — rápida y efectiva para instancias medianas.
"""

import numpy as np
from typing import Tuple, List


def nearest_neighbor_tsp(
    cost_matrix: np.ndarray,
    start: int = 0
) -> Tuple[List[int], float]:
    """
    Resuelve el TSP con la heurística del Vecino Más Cercano.

    Estrategia: desde la ciudad actual, ir siempre a la ciudad no visitada
    más barata (menor costo). Repite hasta visitar todas.

    Args:
        cost_matrix: Matriz de costos (n x n). Diagonal = inf.
        start: Índice de la ciudad de inicio (default: 0).

    Returns:
        route: Lista ordenada de índices de ciudades visitadas.
        total_cost: Costo total del recorrido (incluyendo retorno al inicio).
    """
    n = len(cost_matrix)
    visited = [False] * n
    route = [start]
    visited[start] = True
    total_cost = 0.0

    current = start
    for _ in range(n - 1):
        # Obtener costos desde la ciudad actual a no visitadas
        costs = cost_matrix[current].copy()
        costs[visited] = np.inf  # Excluir visitadas

        # Elegir la más cercana
        next_city = int(np.argmin(costs))
        total_cost += cost_matrix[current][next_city]
        visited[next_city] = True
        route.append(next_city)
        current = next_city

    # Retorno al origen
    total_cost += cost_matrix[current][start]

    return route, total_cost


def nearest_neighbor_best_start(
    cost_matrix: np.ndarray
) -> Tuple[List[int], float]:
    """
    Ejecuta el Vecino Más Cercano desde cada ciudad como inicio
    y retorna la mejor solución encontrada.

    Args:
        cost_matrix: Matriz de costos (n x n).

    Returns:
        Mejor ruta y su costo total.
    """
    n = len(cost_matrix)
    best_route, best_cost = None, float('inf')

    for start in range(n):
        route, cost = nearest_neighbor_tsp(cost_matrix, start=start)
        if cost < best_cost:
            best_cost = cost
            best_route = route

    return best_route, best_cost
