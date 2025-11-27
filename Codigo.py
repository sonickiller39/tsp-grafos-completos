import itertools
import matplotlib.pyplot as plt
from math import radians, sin, cos, sqrt, atan2
from matplotlib.animation import FuncAnimation, PillowWriter

# --- Lista de ciudades con latitud y longitud ---
ciudades = [
    ("Temuco", -38.7290823, -72.6439206),
    ("Padre Las Casas", -38.7626665, -72.6092804),
    ("Vilcún", -38.6703082, -72.2422457),
    ("Lautaro", -38.5460902, -72.4851606),
    ("Nueva Imperial", -38.7414984, -72.966276),
    ("Gorbea", -39.1002405, -72.6891687),
    ("Pitrufquén", -38.986674, -72.6668006),
    ("Valdivia", -39.8232637, -73.2676982)
]

n = len(ciudades)

# --- Función para calcular distancia real (Haversine en km) ---
def distancia_haversine(lat1, lon1, lat2, lon2):
    R = 6371.0  # Radio de la Tierra en km
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return R * c  # Devuelve distancia en km

# --- Matriz de distancias entre todas las ciudades (en km) ---
distancias = [[0]*n for _ in range(n)]  # Matriz nxn inicialmente en cero
for i in range(n):
    for j in range(n):
        _, lat1, lon1 = ciudades[i]
        _, lat2, lon2 = ciudades[j]
        dist = distancia_haversine(lat1, lon1, lat2, lon2) if i != j else 0
        distancias[i][j] = dist  # Guarda la distancia en la matriz

# --- Algoritmo exacto Fuerza Bruta (TSP completo) ---
print("--" * 76)
print("Algoritmo Exacto (Fuerza Bruta)")
print("--" * 76)
origen = 0
rutas = itertools.permutations([i for i in range(n) if i != origen])

mejor_ruta = None
mejor_costo = float('inf')

for ruta in rutas:
    ciclo = (origen,) + ruta + (origen,)
    costo = 0
    for k in range(len(ciclo)-1):
        costo += distancias[ciclo[k]][ciclo[k+1]]
    if costo < mejor_costo:
        mejor_costo = costo
        mejor_ruta = ciclo

print("Ruta óptima (índices):", mejor_ruta)
print("Ruta óptima (nombres):", [ciudades[i][0] for i in mejor_ruta])
print(f"Costo mínimo: {mejor_costo:.2f} km")

# --- Algoritmo heurístico (Vecino más cercano) ---
print("--" * 76)
print("Algoritmo Heurístico (Vecino Más Cercano)")
print("--" * 76)
visitados = [origen]
actual = origen
ruta_heur = [origen]

while len(visitados) < n:
    menor_dist = float('inf')
    siguiente = None
    for j in range(n):
        if j not in visitados and distancias[actual][j] < menor_dist:
            menor_dist = distancias[actual][j]
            siguiente = j
    visitados.append(siguiente)
    ruta_heur.append(siguiente)
    actual = siguiente

ruta_heur.append(origen)
costo_heur = 0
for k in range(len(ruta_heur)-1):
    costo_heur += distancias[ruta_heur[k]][ruta_heur[k+1]]

print("Ruta heurística (índices):", ruta_heur)
print("Ruta heurística (nombres):", [ciudades[i][0] for i in ruta_heur])
print(f"Costo heurístico: {costo_heur:.2f} km")

# --- Gap porcentual ---
gap = ((costo_heur - mejor_costo) / mejor_costo) * 100
print(f"Diferencia porcentual (gap): {gap:.2f}%")

# --- Función de ANIMACIÓN ---
def animar_ruta(ruta, ciudades, titulo_base, info_extra, ruta_gif):
    coords = [(ciudades[i][1], ciudades[i][2]) for i in ruta]
    nombres = [ciudades[i][0] for i in ruta]
    lats = [lat for lat, lon in coords]
    lons = [lon for lat, lon in coords]

    fig, ax = plt.subplots(figsize=(8,6))

    def update(frame):
        ax.clear()
        ax.plot(lats[:frame+1], lons[:frame+1], 'b-o', label='Recorrido')

        # Puntos + nombres hasta el frame actual
        for k in range(frame+1):
            ax.text(lats[k], lons[k], f"{nombres[k]}", fontsize=10, ha='right')
            ax.plot(lats[k], lons[k], 'ro')

        # Marcar ciudad de origen (primer punto de la ruta) con estrella
        ax.plot(lats[0], lons[0], marker='*', markersize=15,
                color='gold', markeredgecolor='black', label='Ciudad de origen')

        ax.set_title(f"{titulo_base}\n{info_extra}")
        ax.set_xlabel("Latitud")
        ax.set_ylabel("Longitud")
        ax.grid(True)
        ax.legend()
        ax.set_xlim(min(lats) - 0.1, max(lats) + 0.1)
        ax.set_ylim(min(lons) - 0.1, max(lons) + 0.1)

    anim = FuncAnimation(fig, update, frames=len(ruta), interval=700, repeat=False)
    anim.save(ruta_gif, writer=PillowWriter(fps=2))
    print(f"Animación guardada en {ruta_gif}")
    plt.show()

print("--" * 76)
print("Gráficos (animaciones)")
print("--" * 76)

print("Animación principio a fin de la Ruta Óptima")
info_opt = f"Costo mínimo: {mejor_costo:.2f} km"
animar_ruta(
    mejor_ruta,
    ciudades,
    "Animación - Ruta Óptima Fuerza Bruta",
    info_opt,
    "animacion_optima.gif"
)

print("Animación principio a fin de la Ruta Heurística")
info_heur = f"Costo heurístico: {costo_heur:.2f} km | Gap: {gap:.2f}%"
animar_ruta(
    ruta_heur,
    ciudades,
    "Animación - Ruta Heurística Vecino Más Cercano",
    info_heur,
    "animacion_heuristico.gif"
)
