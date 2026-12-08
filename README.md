# Modelos de Sudoku con Programación Entera

Formulación y solución de tres variantes de Sudoku como problemas de **programación lineal entera (binaria)**, modelados en Python con y resueltos con CPLEX.

---

## Contenido

| Archivo | Descripción |
|---|---|
| `sudokudesigualdad.py` | Sudoku 9×9 con comparaciones (`<`, `>`) entre celdas vecinas |
| `sudokusuma.py` | Sudoku 9×9 con círculos que indican la suma de cuatro celdas vecinas |
| `sudoku_binario.py` | Sudoku binario (Takuzu) de 8×8 |
| `solucion_sudoku_desigualdad.txt` | Solución del Sudoku con desigualdades |
| `solucion_sudoku_suma.txt` | Solución del Sudoku con sumas |
| `solucion_sudoku_binario.txt` | Solución del Sudoku binario |

---

## Requisitos

- Python 3.10 o superior (probado con Python 3.12)
- `docplex`
- `cplex` (motor de solución)

```bash
pip install docplex cplex
```

> La versión gratuita de `cplex` (Community Edition) admite hasta 1000 variables y 1000 restricciones, suficiente para estos tres modelos.

---

## Ejecución

Desde la carpeta del proyecto:

```bash
python sudokudesigualdad.py
python sudokusuma.py
python sudoku_binario.py
```

Cada script imprime la solución en la consola y la guarda en su archivo `.txt` correspondiente. Si el modelo no tiene solución, el archivo contiene el mensaje `No se encontró solución.`

---

## Modelos

### 1. Sudoku clásico (base de los modelos 9×9)

**Conjuntos:** N = {1, …, 9} (filas y columnas), K = {1, …, 9} (dígitos).

**Variables de decisión:**

$$x_{ijk} = \begin{cases} 1, & \text{si la celda } (i,j) \text{ contiene el dígito } k \\ 0, & \text{si no} \end{cases}$$

**Restricciones:**

- Cada celda contiene exactamente un dígito: $\sum_{k} x_{ijk} = 1$
- Cada dígito aparece una vez por fila: $\sum_{j} x_{ijk} = 1$
- Cada dígito aparece una vez por columna: $\sum_{i} x_{ijk} = 1$
- Cada dígito aparece una vez por caja 3×3:
  $\sum_{i=3p+1}^{3p+3} \sum_{j=3q+1}^{3q+3} x_{ijk} = 1, \quad p, q \in \{0,1,2\}$
- Números ya definidos: $\sum_{k} k\, x_{ijk} = a_{ij}$ si $a_{ij} \neq 0$

El valor de la celda $(i,j)$ se recupera como $\sum_k k\, x_{ijk}$.

**Función objetivo:** `minimize(0)` (solo se busca una solución factible).

---

### 2. Sudoku con desigualdades (`sudokudesigualdad.py`)

Además de las reglas clásicas, los símbolos `<` y `>` entre celdas vecinas indican cuál es menor o mayor.

**Parámetros:**

- `D_menor`: celdas $(i,j)$ menores que la de su derecha $(i, j+1)$
- `D_mayor`: celdas $(i,j)$ mayores que la de su derecha $(i, j+1)$
- `B_menor`: celdas $(i,j)$ menores que la de abajo $(i+1, j)$
- `B_mayor`: celdas $(i,j)$ mayores que la de abajo $(i+1, j)$

**Restricciones adicionales** (ejemplo para `D_menor`):

$$\sum_{k} k\, x_{ijk} + 1 \le \sum_{k} k\, x_{i,j+1,k}$$

El `+1` convierte la desigualdad estricta en una no estricta, ya que los valores son enteros. Las otras tres listas se modelan de forma análoga.

---

### 3. Sudoku con sumas (`sudokusuma.py`)

Además de las reglas clásicas, cada círculo pequeño indica la suma de las cuatro celdas que toca.

**Parámetros:**

- `S[(i,j)]`: número del círculo ubicado en la esquina que comparten las celdas $(i,j)$, $(i,j+1)$, $(i+1,j)$ y $(i+1,j+1)$
- `C`: posiciones de los círculos (las llaves de `S`)

**Restricción adicional:**

$$\sum_{k} k \left( x_{ijk} + x_{i,j+1,k} + x_{i+1,j,k} + x_{i+1,j+1,k} \right) = S_{ij}, \quad (i,j) \in C$$

---

### 4. Sudoku binario (`sudoku_binario.py`)

Cuadrícula de n × n (n par, aquí n = 8) donde cada celda vale 0 o 1. Reglas:

1. Cada fila y cada columna contiene la misma cantidad de 0s y 1s.
2. No puede haber más de dos celdas consecutivas iguales (horizontal o verticalmente).
3. No puede haber dos filas ni dos columnas idénticas.

**Parámetros:**

- `a[i][j]`: valor inicial (0 o 1); `None` indica celda vacía, ya que el 0 es un valor válido.

**Variables de decisión:**

$$x_{ij} \in \{0,1\}: \text{ valor de la celda } (i,j)$$

$$y_{ik} \in \{0,1\}, \quad z_{jk} \in \{0,1\}: \text{ variables auxiliares para comparar filas } i<k \text{ y columnas } j<k$$

**Restricciones:**

- Celdas fijas: $x_{ij} = a_{ij}$ si $a_{ij}$ está definido
- Mitad de unos por fila y columna: $\sum_j x_{ij} = n/2$, $\quad \sum_i x_{ij} = n/2$
- No más de dos consecutivas iguales:

$$1 \le \sum_{k=j}^{j+2} x_{ik} \le 2, \qquad 1 \le \sum_{k=i}^{i+2} x_{kj} \le 2$$

  La cota superior evita tres 1s seguidos y la inferior evita tres 0s seguidos.

- Filas distintas: cada fila se interpreta como un número binario $\sum_j 2^{j-1} x_{ij}$ y se obliga a que los números de dos filas difieran en al menos 1:

$$\sum_{j} 2^{j-1} x_{ij} - \sum_{j} 2^{j-1} x_{kj} \le M y_{ik} - 1$$

$$\sum_{j} 2^{j-1} x_{ij} - \sum_{j} 2^{j-1} x_{kj} \ge 1 - M(1 - y_{ik})$$

  con $M = 2^{n+1}$. Si $y_{ik} = 1$, la fila $i$ es mayor que la fila $k$; si $y_{ik} = 0$, es menor. En ambos casos son distintas.

- Columnas distintas: análogo, con $\sum_i 2^{i-1} x_{ij}$ y las variables $z_{jk}$.

---

## Soluciones obtenidas

### Sudoku con desigualdades

```
2 4 3 | 8 1 9 | 5 7 6
8 1 5 | 6 3 7 | 4 9 2
6 9 7 | 4 5 2 | 3 1 8
------+-------+------
3 7 6 | 1 9 8 | 2 4 5
4 8 2 | 7 6 5 | 1 3 9
1 5 9 | 2 4 3 | 6 8 7
------+-------+------
7 3 8 | 5 2 4 | 9 6 1
9 2 1 | 3 8 6 | 7 5 4
5 6 4 | 9 7 1 | 8 2 3
```

### Sudoku con sumas

```
8 5 9 | 2 3 6 | 7 1 4
6 3 4 | 7 1 5 | 9 2 8
7 1 2 | 9 8 4 | 6 3 5
------+-------+------
2 9 7 | 3 5 8 | 1 4 6
1 6 5 | 4 7 9 | 2 8 3
4 8 3 | 1 6 2 | 5 7 9
------+-------+------
9 4 1 | 5 2 3 | 8 6 7
3 2 8 | 6 9 7 | 4 5 1
5 7 6 | 8 4 1 | 3 9 2
```

### Sudoku binario

```
+---+---+---+---+---+---+---+---+
| 1 | 0 | 1 | 0 | 0 | 1 | 0 | 1 |
+---+---+---+---+---+---+---+---+
| 0 | 1 | 0 | 1 | 1 | 0 | 1 | 0 |
+---+---+---+---+---+---+---+---+
| 1 | 0 | 0 | 1 | 0 | 1 | 1 | 0 |
+---+---+---+---+---+---+---+---+
| 0 | 0 | 1 | 0 | 1 | 1 | 0 | 1 |
+---+---+---+---+---+---+---+---+
| 0 | 1 | 1 | 0 | 1 | 0 | 1 | 0 |
+---+---+---+---+---+---+---+---+
| 1 | 0 | 0 | 1 | 0 | 1 | 0 | 1 |
+---+---+---+---+---+---+---+---+
| 0 | 1 | 1 | 0 | 1 | 0 | 0 | 1 |
+---+---+---+---+---+---+---+---+
| 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
+---+---+---+---+---+---+---+---+
```
