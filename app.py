"""
TSP Solver — Aplicación Flask
Mapa interactivo de Italia: el usuario selecciona ciudades con clic
y el sistema calcula la ruta óptima o más rápida con TSP.
"""

import os
import json
import time
import pandas as pd
import folium
from folium.plugins import AntPath
from flask import Flask, render_template, request, jsonify

from algorithms.haversine import build_cost_matrix
from algorithms.nearest_neighbor import nearest_neighbor_best_start
from algorithms.genetic import genetic_algorithm_tsp
from algorithms.fastest_route import (
    build_time_matrix, fastest_route_solve, format_minutes
)

# ── Configuración ─────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = 'tsp_italy_2024'

DATA_PATH = os.path.join(os.path.dirname(__file__), 'data', 'italy_airports.json')
with open(DATA_PATH, encoding='utf-8') as f:
    ITALY_CITIES = json.load(f)


# ── Rutas Flask ───────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html', cities=ITALY_CITIES)


@app.route('/api/cities')
def api_cities():
    return jsonify(ITALY_CITIES)


@app.route('/solve', methods=['POST'])
def solve():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No se recibieron datos.'}), 400

    selected_indices = data.get('selected', [])
    algorithm        = data.get('algorithm', 'nearest_neighbor')
    params           = data.get('params', {})

    if len(selected_indices) < 3:
        return jsonify({'error': 'Selecciona al menos 3 ciudades.'}), 400

    cities_list = [ITALY_CITIES[i] for i in selected_indices]
    df = pd.DataFrame(cities_list)

    start_time = time.perf_counter()

    # ── Ruta más rápida (tiempo real) ─────────────────────────────────────────
    if algorithm == 'fastest':
        time_matrix, depart_times, arrive_times = build_time_matrix(df)
        route, total_time_min, legs = fastest_route_solve(
            df, time_matrix, depart_times, arrive_times
        )
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        algo_name  = 'Menor Tiempo de Viaje'

        stops = _build_stops(df, route)
        map_html = generate_result_map(df, route, mode='fastest')

        return jsonify({
            'mode':           'fastest',
            'stops':          stops,
            'total_time_min': total_time_min,
            'total_time_fmt': format_minutes(total_time_min),
            'legs':           legs,
            'algo_name':      algo_name,
            'elapsed_ms':     elapsed_ms,
            'n_cities':       len(df),
            'map_html':       map_html,
        })

    # ── Ruta más corta (km equivalentes) ──────────────────────────────────────
    cost_matrix = build_cost_matrix(df)

    if algorithm == 'genetic':
        route, total_cost = genetic_algorithm_tsp(
            cost_matrix,
            population_size=int(params.get('pop_size', 80)),
            generations=int(params.get('generations', 300)),
            mutation_rate=float(params.get('mutation_rate', 0.02))
        )
        algo_name = 'Algoritmo Genético'
    else:
        route, total_cost = nearest_neighbor_best_start(cost_matrix)
        algo_name = 'Vecino Más Cercano'

    elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
    stops      = _build_stops(df, route)
    map_html   = generate_result_map(df, route, mode='cost')

    return jsonify({
        'mode':       'cost',
        'stops':      stops,
        'total_cost': round(float(total_cost), 2),
        'algo_name':  algo_name,
        'elapsed_ms': elapsed_ms,
        'n_cities':   len(df),
        'map_html':   map_html,
    })


def _build_stops(df: pd.DataFrame, route: list) -> list:
    """Construye la lista de paradas serializables a JSON."""
    stops = []
    for order, idx in enumerate(route):
        row = df.iloc[idx]
        stops.append({
            'order':      int(order + 1),
            'city':       str(row['city']),
            'airport':    str(row.get('airport', '')),
            'lat':        round(float(row['lat']), 4),
            'lon':        round(float(row['lon']), 4),
            'delay':      int(row['delay']),
            'hub_size':   str(row.get('hub_size', 'S')),
            'congestion': float(row.get('congestion', 1.0)),
        })
    return stops


def generate_result_map(cities: pd.DataFrame, route: list, mode: str = 'cost') -> str:
    """Genera el mapa Folium con la ruta calculada."""
    center_lat = float(cities['lat'].mean())
    center_lon = float(cities['lon'].mean())

    m = folium.Map(location=[center_lat, center_lon], zoom_start=6,
                   tiles='CartoDB positron')

    line_color = '#16a085' if mode == 'fastest' else '#e74c3c'

    for order, idx in enumerate(route):
        row = cities.iloc[idx]
        if order == 0:
            icon_color, icon_icon = 'green', 'plane'
            badge = '🟢 INICIO'
        elif order == len(route) - 1:
            icon_color, icon_icon = 'red', 'flag'
            badge = '🔴 FIN'
        else:
            icon_color = 'cadetblue' if mode == 'fastest' else 'blue'
            icon_icon  = 'time' if mode == 'fastest' else 'info-sign'
            badge = f'#{order + 1}'

        extra = ''
        if mode == 'fastest':
            extra = (f"<br>🚶 Check-in+seg: <b>{row.get('checkin_security', '?')} min</b>"
                     f"<br>🎒 Equipaje: <b>{row.get('baggage_claim', '?')} min</b>"
                     f"<br>📊 Congestión: <b>×{row.get('congestion', 1.0)}</b>")

        popup_html = f"""
        <div style="font-family:Arial;min-width:190px">
            <b>{row['city']}</b><br>
            <span style="color:#666;font-size:12px">✈️ {row.get('airport','')}</span>
            <hr style="margin:4px 0">
            📍 Parada #{order + 1}<br>
            ⏱️ Retraso op.: <b>{row['delay']} min</b>
            {extra}
        </div>"""

        folium.Marker(
            location=[float(row['lat']), float(row['lon'])],
            popup=folium.Popup(popup_html, max_width=220),
            tooltip=f"{badge}: {row['city']}",
            icon=folium.Icon(color=icon_color, icon=icon_icon, prefix='glyphicon')
        ).add_to(m)

    route_coords = [[float(cities.iloc[i]['lat']), float(cities.iloc[i]['lon'])]
                    for i in route]
    route_coords.append(route_coords[0])

    AntPath(locations=route_coords, color=line_color, weight=3,
            opacity=0.85, delay=700, dash_array=[20, 30],
            pulse_color='#ffffff').add_to(m)

    folium.PolyLine(locations=route_coords, color='#2c3e50',
                    weight=1.5, opacity=0.35, dash_array='5 5').add_to(m)

    return m._repr_html_()


if __name__ == '__main__':
    app.run(debug=True, port=5000)
