'''
    El juego del Sudoku con comparaciones consiste en rellenar la cuadrícula de 
    modo que cada fila, cada columna, cada caja de 3 × 3 contenga los dígitos del
    1 al 9 exactamente una vez. Los símbolos menor que (<) y mayor que (>) entre 
    celdas indican qué dígito en las celdas vecinas es menor o mayor, 
    respectivamente.
'''
import os
from docplex.mp.model import Model

m = Model("Sudoku con desigualdades")

# Conjuntos
N = range(1, 10)    # filas, columnas: 1 al 9
K = range(1, 10)    # números: 1 al 9

# Parámetros
# a[i][j]: número ya definidos
a = [[0,0,0, 0,0,0, 5,0,0],
     [0,0,0, 0,3,0, 0,9,0],
     [0,0,0, 0,0,0, 0,0,8],
     [0,0,0, 0,0,0, 0,0,0],
     [0,8,0, 0,0,0, 0,3,0],
     [0,0,0, 0,0,0, 0,0,0],
     [7,0,0, 0,0,0, 0,0,0],
     [0,2,0, 0,8,0, 0,0,0],
     [0,0,4, 0,0,0, 0,0,0]]

# S[(i,j)]: número del círculo que toca las celdas
S = {(1,1):15, (1,2):13, (1,4):18, (1,5):20, (1,7):25, (1,8):24,
     (2,1):24, (2,2):22, (2,4):18, (2,5):17, (2,7):17, (2,8):20,
     (4,1):22, (4,2):23, (4,4):23, (4,5):28, (4,7):10, (4,8):21,
     (5,1):18, (5,2):24, (5,4):19, (5,5):18, (5,7):18, (5,8):27,
     (7,1):21, (7,2):14, (7,4):18, (7,5):20, (7,7):27, (7,8):16,
     (8,1):22, (8,2):13, (8,4):27, (8,5):22, (8,7):22, (8,8):14}

# C: posiciones (i,j) de los círculos (las llaves de S)
C = S.keys()

# Definir variables de decisión
x = m.binary_var_dict(((i, j, k) for i in N for j in N for k in K), name="x")

# Definir las restricciones
m.add_constraints(m.sum(x[i, j, k] for k in K) == 1 for i in N for j in N) #Cada número aparece exactamente una vez
m.add_constraints(m.sum(x[i, j, k] for j in N) == 1 for i in N for k in K) #Cada columna aparece exactamente una vez
m.add_constraints(m.sum(x[i, j, k] for i in N) == 1 for j in N for k in K) #Cada fila aparece exactamente una vez
m.add_constraints(m.sum(x[i, j, k] for i in range(3*p + 1, 3*p + 4)
                                   for j in range(3*q + 1, 3*q + 4)) == 1
                  for p in range(3) for q in range(3) for k in K)          #Cada número una vez por caja 3x3

# Cada número una vez por caja 3x3
m.add_constraints(m.sum(k * x[i, j, k] for k in K) == a[i-1][j-1]
                  for i in N for j in N if a[i-1][j-1] != 0)                 # Números ya definidos

m.add_constraints(m.sum(k * (x[i, j, k] + x[i, j + 1, k]
                             + x[i + 1, j, k] + x[i + 1, j + 1, k]) for k in K) == S[i, j]
                  for (i, j) in C)

# Definir la funcion objetivo
m.minimize(0)

sol = m.solve()

# Carpeta "result" al mismo nivel que "code"
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
carpeta = os.path.join(base, "result")
os.makedirs(carpeta, exist_ok=True)
archivo = os.path.join(carpeta, "solucion_sudoku_desigualdad.txt")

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