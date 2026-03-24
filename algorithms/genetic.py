"""
Algoritmo Genético para el TSP.

Operadores:
  - Selección: Torneo binario
  - Cruce: Order Crossover (OX)
  - Mutación: Inversión de subsegmento (inversion mutation)
  - Élitismo: los K mejores individuos pasan directamente
"""

import random
import numpy as np
from typing import List, Tuple


# ── Tipos auxiliares ──────────────────────────────────────────────────────────
Chromosome = List[int]   # permutación de índices [0..n-1]
Population = List[Chromosome]


def _route_cost(chromosome: Chromosome, matrix: np.ndarray) -> float:
    """Calcula el costo total de una ruta (ciclo completo)."""
    cost = sum(matrix[chromosome[i]][chromosome[i + 1]] for i in range(len(chromosome) - 1))
    cost += matrix[chromosome[-1]][chromosome[0]]  # regreso al inicio
    return cost


def _order_crossover(parent1: Chromosome, parent2: Chromosome) -> Chromosome:
    """
    Cruce OX (Order Crossover):
    Copia un segmento de parent1 y rellena el resto con el orden de parent2.
    Garantiza que el hijo sea una permutación válida.
    """
    n = len(parent1)
    a, b = sorted(random.sample(range(n), 2))
    child = [None] * n
    child[a:b + 1] = parent1[a:b + 1]

    segment = set(child[a:b + 1])
    fill = [gene for gene in parent2 if gene not in segment]
    j = 0
    for i in range(n):
        if child[i] is None:
            child[i] = fill[j]
            j += 1
    return child


def _inversion_mutation(chromosome: Chromosome, rate: float) -> Chromosome:
    """
    Mutación por inversión: invierte un subsegmento aleatorio del cromosoma.
    Siempre produce una permutación válida.
    """
    if random.random() < rate:
        a, b = sorted(random.sample(range(len(chromosome)), 2))
        chromosome[a:b + 1] = chromosome[a:b + 1][::-1]
    return chromosome


def _tournament_selection(population: Population, fitnesses: List[float], k: int = 3) -> Chromosome:
    """Selección por torneo: elige k individuos al azar y devuelve el mejor."""
    contenders = random.sample(range(len(population)), k)
    winner = min(contenders, key=lambda idx: fitnesses[idx])
    return population[winner][:]


def genetic_algorithm_tsp(
    cost_matrix: np.ndarray,
    population_size: int = 80,
    generations: int = 300,
    mutation_rate: float = 0.02,
    elitism_count: int = 4,
    seed: int = 42,
) -> Tuple[List[int], float]:
    """
    Resuelve el TSP con un Algoritmo Genético.

    Args:
        cost_matrix:     Matriz de costos (n x n).
        population_size: Tamaño de la población.
        generations:     Número de generaciones.
        mutation_rate:   Probabilidad de mutación por cromosoma.
        elitism_count:   Número de élite que pasan sin cambios.
        seed:            Semilla para reproducibilidad.

    Returns:
        Mejor ruta encontrada (lista de índices) y su costo total.
    """
    random.seed(seed)
    np.random.seed(seed)

    n = len(cost_matrix)
    cities = list(range(n))

    # ── Población inicial (permutaciones aleatorias) ──────────────────────────
    population: Population = [random.sample(cities, n) for _ in range(population_size)]

    best_route = None
    best_cost = float('inf')

    for gen in range(generations):
        # Evaluar fitness
        fitnesses = [_route_cost(ch, cost_matrix) for ch in population]

        # Actualizar mejor global
        gen_best_idx = int(np.argmin(fitnesses))
        if fitnesses[gen_best_idx] < best_cost:
            best_cost = fitnesses[gen_best_idx]
            best_route = population[gen_best_idx][:]

        # ── Élitismo ──────────────────────────────────────────────────────────
        sorted_indices = sorted(range(len(population)), key=lambda i: fitnesses[i])
        elite = [population[i][:] for i in sorted_indices[:elitism_count]]

        # ── Nueva generación ──────────────────────────────────────────────────
        new_population = elite[:]
        while len(new_population) < population_size:
            p1 = _tournament_selection(population, fitnesses)
            p2 = _tournament_selection(population, fitnesses)
            child = _order_crossover(p1, p2)
            child = _inversion_mutation(child, mutation_rate)
            new_population.append(child)

        population = new_population

    return best_route, best_cost
