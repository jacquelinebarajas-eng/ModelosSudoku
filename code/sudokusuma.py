'''
    El juego del Sudoku con grupos de sumas consiste en rellenar la cuadrícula de 
    modo que cada fila, cada columna, cada caja de 3 × 3 contenga los dígitos del 1 
    al 9 exactamente una vez. Los números en los círculos pequeños indican las sumas 
    de las cuatro celdas vecinas.    
'''
import os
from docplex.mp.model import Model

m = Model("Sudoku con desigualdades")

# Conjuntos
N = range(1, 10)    # filas, columnas: 1 al 9
K = range(1, 10)    # números: 1 al 9

# Parámetros
# a[i][j]: número ya definidos
a = [[8,0,0, 2,0,6, 0,0,4],
     [0,3,0, 0,0,0, 0,2,0],
     [0,0,0, 0,8,0, 0,0,0],
     [2,0,0, 0,0,0, 0,0,6],
     [0,0,5, 0,0,0, 2,0,0],
     [4,0,0, 0,0,0, 0,0,9],
     [0,0,0, 0,2,0, 0,0,0],
     [0,2,0, 0,0,0, 0,5,0],
     [5,0,0, 8,0,1, 0,0,2]]

# D_menor: celdas (i,j) menores que la de su derecha (i, j+1)
D_menor = [(1,2),(1,4),(1,5),(1,8),(2,2),(2,5),(2,8),(3,2),(3,8),
           (4,1),(4,4),(4,5),(4,7),(4,8),(5,1),(5,4),(5,5),(5,7),
           (6,1),(6,4),(6,7),(6,8),(7,5),(7,8),(8,2),(8,4),(8,7),
           (9,1),(9,7)]

# D_mayor: celdas (i,j) mayores que la de su derecha (i, j+1)
D_mayor = [(1,1),(1,7),(2,1),(2,4),(2,7),(3,1),(3,4),(3,5),(3,7),
           (4,2),(5,2),(5,8),(6,2),(6,5),(7,1),(7,2),(7,4),(7,7),
           (8,1),(8,5),(8,8),(9,2),(9,4),(9,5),(9,8)]

# B_menor: celdas (i,j) menores que la de abajo (i+1, j)
B_menor = [(1,4),(1,7),(1,8),(1,9),(2,1),(2,4),(2,5),(2,8),(4,4),
           (4,5),(4,6),(4,7),(4,8),(5,1),(5,2),(5,7),(5,9),(7,3),
           (7,4),(7,5),(7,6),(8,1),(8,2),(8,4),(8,8),(8,9)]

# B_mayor: celdas (i,j) mayores que la de abajo (i+1, j)
B_mayor = [(1,1),(1,2),(1,3),(1,5),(1,6),(2,2),(2,3),(2,6),(2,7),
           (2,9),(4,1),(4,2),(4,3),(4,9),(5,3),(5,4),(5,5),(5,6),
           (5,8),(7,1),(7,2),(7,7),(7,8),(7,9),(8,3),(8,5),(8,6),
           (8,7)]

# Definir variables de decision
x = m.binary_var_dict(((i, j, k) for i in N for j in N for k in K), name="x")

# Definir las restricciones
m.add_constraints(m.sum(x[i, j, k] for k in K) == 1 for i in N for j in N) #Cada número aparece exactamente una vez
m.add_constraints(m.sum(x[i, j, k] for j in N) == 1 for i in N for k in K) #Cada columna aparece exactamente una vez
m.add_constraints(m.sum(x[i, j, k] for i in N) == 1 for j in N for k in K) #Cada fila aparece exactamente una vez
m.add_constraints(m.sum(x[i, j, k] for i in range(3*p + 1, 3*p + 4)
                                   for j in range(3*q + 1, 3*q + 4)) == 1
                  for p in range(3) for q in range(3) for k in K)          #Cada número una vez por caja 3x3

m.add_constraints(m.sum(k * x[i, j, k] for k in K) == a[i-1][j-1]
                  for i in N for j in N if a[i-1][j-1] != 0)                 # Números ya definidos

m.add_constraints(m.sum(k * x[i, j, k] for k in K) + 1
                  <= m.sum(k * x[i, j + 1, k] for k in K) for (i, j) in D_menor)  # Menor que la de su derecha
m.add_constraints(m.sum(k * x[i, j + 1, k] for k in K) + 1
                  <= m.sum(k * x[i, j, k] for k in K) for (i, j) in D_mayor)      # Mayor que la de su derecha
m.add_constraints(m.sum(k * x[i, j, k] for k in K) + 1
                  <= m.sum(k * x[i + 1, j, k] for k in K) for (i, j) in B_menor)  # Menor que la de abajo
m.add_constraints(m.sum(k * x[i + 1, j, k] for k in K) + 1
                  <= m.sum(k * x[i, j, k] for k in K) for (i, j) in B_mayor)      # Mayor que la de abajo

# Definir la funcion objetivo
m.minimize(0)

sol = m.solve()

base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
carpeta = os.path.join(base, "result")
os.makedirs(carpeta, exist_ok=True)
archivo = os.path.join(carpeta, "solucion_sudoku_suma.txt")

if sol:
    lineas = ["Solución:", ""]
    for i in N:
        fila = [str(int(round(m.sum(k * x[i, j, k] for k in K).solution_value))) for j in N]
        lineas.append(" ".join(fila[0:3]) + " | " + " ".join(fila[3:6]) + " | " + " ".join(fila[6:9]))
        if i in (3, 6):
            lineas.append("------+-------+------")

    print("\n".join(lineas))

    with open(archivo, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    print(f"\nSolución guardada en {archivo}")
else:
    print("No se encontró solución.")
    with open(archivo, "w", encoding="utf-8") as f:
        f.write("No se encontró solución.\n")