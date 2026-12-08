'''
    El juego del Sudoku Binario se basa en una cuadrícula de n × n celdas, algunas
    de las cuales contienen un 0 o un 1 (n es un número par). La tarea es llenar 
    la cuadrícula ingresando un 0 o un 1 en cada celda vacía.
    Existen algunas reglas para el juego: Primero, cada fila y cada columna debe 
    contener exactamente el mismo número de 0’s y 1’s. En segundo lugar, no más 
    de dos celdas consecutivas (ya sea horizontal o verticalmente) pueden 
    contener el mismo número. Tercero, dos filas o dos columnas no pueden ser 
    idénticas.
'''
import os
from docplex.mp.model import Model

m = Model("Sudoku binario")

# Conjuntos
N = range(1, 9)    # filas, columnas: 1 al 8
K = [(i, k) for i in range(1,9) for k in range(i + 1, 9)]   # (1,2),(1,3),(1,4),(2,3),(2,4),(3,4)

# Parámetros
# a[i][j]: número ya definidos
a = [[None,0,None,None,None,None,None,1],      
     [0,None,0,None,1,None,None,None],
     [None,None,None,None,None,1,1,None],
     [0,0,None,None,None,None,None,None],      
     [0,None,1,None,None,None,1,0],
     [None,None,None,1,None,None,0,None],
     [None,None,None,None,1,None,0,None],
     [1,None,None,1,None,None,None,0]]

# Definir variables de decisión
x = m.binary_var_dict(((i, j) for i in N for j in N), name="x")
y = m.binary_var_dict(K, name="y")    # filas i y k distintas
z = m.binary_var_dict(K, name="z")    # columnas j y k distintas

# Definir las restricciones
m.add_constraints(x[i, j] == 0 for i in N for j in N if a[i-1][j-1] == 0)  # Asignar 0's de la cuadrícula inicial
m.add_constraints(x[i, j] == 1 for i in N for j in N if a[i-1][j-1] == 1)  # Asignar 1's de la cuadrícula inicial
# Cada fila y columna contiene exactamente el mismo número de 0’s y 1’s
m.add_constraints(m.sum(x[i, j] for i in N) == 4 for j in N)   # cada columna
m.add_constraints(m.sum(x[i, j] for j in N) == 4 for i in N)   # cada fila
# Para cada fila y columna, no más de dos celdas consecutivas iguales
# filas
m.add_constraints(m.sum(x[i, k] for k in range(j, j + 3)) >= 1 for i in N for j in range(1, 7))
m.add_constraints(m.sum(x[i, k] for k in range(j, j + 3)) <= 2 for i in N for j in range(1, 7))
# columnas
m.add_constraints(m.sum(x[k, j] for k in range(i, i + 3)) >= 1 for i in range(1, 7) for j in N)
m.add_constraints(m.sum(x[k, j] for k in range(i, i + 3)) <= 2 for i in range(1, 7) for j in N)
M = 2**9    # M = 2^(n+1) con n = 8
# Todas las filas y columnas deben ser diferentes
# filas
m.add_constraints(m.sum(2**(j-1) * x[i, j] for j in N) - m.sum(2**(j-1) * x[k, j] for j in N)
                  <= M * y[i, k] - 1 for (i, k) in K)
m.add_constraints(m.sum(2**(j-1) * x[i, j] for j in N) - m.sum(2**(j-1) * x[k, j] for j in N)
                  >= 1 - M * (1 - y[i, k]) for (i, k) in K)
# columnas 
m.add_constraints(m.sum(2**(i-1) * x[i, j] for i in N) - m.sum(2**(i-1) * x[i, k] for i in N)
                  <= M * z[j, k] - 1 for (j, k) in K)
m.add_constraints(m.sum(2**(i-1) * x[i, j] for i in N) - m.sum(2**(i-1) * x[i, k] for i in N)
                  >= 1 - M * (1 - z[j, k]) for (j, k) in K)

# Definir la funcion objetivo
m.minimize(0)

sol = m.solve()

base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
carpeta = os.path.join(base, "result")
os.makedirs(carpeta, exist_ok=True)
archivo = os.path.join(carpeta, "solucion_sudoku_binario.txt")

if sol:
    borde = "+" + "---+" * 8
    lineas = ["Solución:", "", borde]
    for i in N:
        fila = [str(int(round(x[i, j].solution_value))) for j in N]
        lineas.append("| " + " | ".join(fila) + " |")
        lineas.append(borde)

    print("\n".join(lineas))

    with open(archivo, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    print(f"\nSolución guardada en {archivo}")
else:
    print("No se encontró solución.")
    with open(archivo, "w", encoding="utf-8") as f:
        f.write("No se encontró solución.\n")