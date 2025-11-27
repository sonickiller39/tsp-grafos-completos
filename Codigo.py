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
rutas = itertools.permutations([i for i in range(n) if i != origen])  # Todas las permutaciones posibles menos el origen

mejor_ruta = None  # Guarda la mejor ruta encontrada
mejor_costo = float('inf')  # Inicializa mejor costo muy alto para comenzar

for ruta in rutas:
    ciclo = (origen,) + ruta + (origen,)  # ciclo: origen -> ... -> origen
    costo = 0
    for k in range(len(ciclo)-1):
        # Suma distancias de cada salto de la ruta
        costo += distancias[ciclo[k]][ciclo[k+1]]
    if costo < mejor_costo:
        mejor_costo = costo
        mejor_ruta = ciclo  # Actualiza si es mejor

# Se muestra la mejor ruta y su costo
print("Ruta óptima (índices):", mejor_ruta)
print("Ruta óptima (nombres):", [ciudades[i][0] for i in mejor_ruta])
print(f"Costo mínimo: {mejor_costo:.2f} km")

# --- Algoritmo heurístico (Vecino más cercano) ---
print("--" * 76)
print("Algoritmo Heurístico (Vecino Más Cercano)")
print("--" * 76)
visitados = [origen]         # Guarda los índices de los visitados
actual = origen              # Ciudad actual (comienza en origen)
ruta_heur = [origen]         # Ruta heurística que se va formando

while len(visitados) < n:
    menor_dist = float('inf')
    siguiente = None
    # Analiza todos los NO visitados y elige el más cercano al actual
    for j in range(n):
        if j not in visitados and distancias[actual][j] < menor_dist:
            menor_dist = distancias[actual][j]
            siguiente = j
    visitados.append(siguiente)
    ruta_heur.append(siguiente)
    actual = siguiente

ruta_heur.append(origen)  # Regresa al punto de origen
costo_heur = 0
for k in range(len(ruta_heur)-1):
    costo_heur += distancias[ruta_heur[k]][ruta_heur[k+1]]

# Se muestra la ruta heurística y su costo
print("Ruta heurística (índices):", ruta_heur)
print("Ruta heurística (nombres):", [ciudades[i][0] for i in ruta_heur])
print(f"Costo heurístico: {costo_heur:.2f} km")

# --- Gap porcentual entre heurístico y óptimo ---
gap = ((costo_heur - mejor_costo) / mejor_costo) * 100
print(f"Diferencia porcentual (gap): {gap:.2f}%")

def animar_ruta(ruta, ciudades, titulo="Animación Ruta", ruta_gif='animacion_ruta.gif'):
    coords = [(ciudades[i][1], ciudades[i][2]) for i in ruta]
    nombres = [ciudades[i][0] for i in ruta]
    lats = [lat for lat, lon in coords]
    lons = [lon for lat, lon in coords]
    fig, ax = plt.subplots(figsize=(8,6))
    def update(frame):
        ax.clear()
        ax.plot(lats[:frame+1], lons[:frame+1], 'b-o', label='Recorrido')
        for k in range(frame+1):
            ax.text(lats[k], lons[k], f"{nombres[k]}", fontsize=10, ha='right')
            ax.plot(lats[k], lons[k], 'ro')
        ax.set_title(titulo)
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
print("Gráficos")
print("--" * 76)
print("Animación principio a fin de la Ruta Óptima")
animar_ruta(mejor_ruta, ciudades, "Animación - Ruta Óptima Fuerza Bruta", "animacion_optima.gif")
print("Animación principio a fin de la Ruta Heurística")
animar_ruta(ruta_heur, ciudades, "Animación - Ruta Heurística Vecino Más Cercano", "animacion_heuristico.gif")
