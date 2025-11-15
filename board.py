# board.py
from dataclasses import dataclass
from typing import List, Tuple, Dict

Coord = Tuple[int, int]

@dataclass(frozen=True)
class Pair:
    """Representa un par de conectores iguales en el tablero."""
    symbol: str
    start: Coord
    end: Coord

class Board:
    """
    Representación del tablero de Numberlink.
    """
    def __init__(self, rows: int, cols: int, grid: List[List[str]]):
        self.rows = rows
        self.cols = cols
        self.grid = grid  # mutable

    @classmethod
    def from_file(cls, path: str) -> "Board":
        """Carga un tablero desde un archivo de texto."""
        with open(path, "r", encoding="utf-8") as f:
            first = f.readline()
            parts = first.split()
            if len(parts) != 2:
                raise ValueError("La primera línea debe ser: filas columnas")
            rows, cols = map(int, parts)

            lines: List[List[str]] = []
            for _ in range(rows):
                line = f.readline()
                if not line:
                    raise ValueError("Faltan filas en el archivo de tablero")
                line = line.rstrip("\n")
                # Ajustar longitud a 'cols'
                if len(line) < cols:
                    line = line + " " * (cols - len(line))
                elif len(line) > cols:
                    line = line[:cols]
                lines.append(list(line))

        return cls(rows, cols, lines)

    def copy(self) -> "Board":
        """Copia profunda del tablero (para guardar la solución)."""
        return Board(self.rows, self.cols, [row[:] for row in self.grid])

    # ---------- Operaciones básicas sobre celdas ----------

    def inside(self, r: int, c: int) -> bool:
        return 0 <= r < self.rows and 0 <= c < self.cols

    def neighbors(self, r: int, c: int):
        """Vecinos tipo grid-4 (arriba, abajo, izquierda, derecha)."""
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if self.inside(nr, nc):
                yield nr, nc

    def get(self, r: int, c: int) -> str:
        return self.grid[r][c]

    def set(self, r: int, c: int, val: str) -> None:
        self.grid[r][c] = val

    def is_empty(self, r: int, c: int) -> bool:
        return self.grid[r][c] == " "

    def full(self) -> bool:
        """True si no hay espacios vacíos (tablero completamente lleno)."""
        return all(ch != " " for row in self.grid for ch in row)

    def __str__(self) -> str:
        return "\n".join("".join(row) for row in self.grid)


def find_pairs(board: Board) -> List[Pair]:
    """
    Busca todas las apariciones de conectores y construye pares (símbolo, start, end).
    Lanza error si algún símbolo aparece != 2 veces.
    """
    positions: Dict[str, List[Coord]] = {}
    for r in range(board.rows):
        for c in range(board.cols):
            ch = board.get(r, c)
            if ch != " ":
                positions.setdefault(ch, []).append((r, c))

    pairs: List[Pair] = []
    for symbol, coords in positions.items():
        if len(coords) != 2:
            raise ValueError(
                f"El conector {symbol!r} aparece {len(coords)} veces (deberían ser 2)."
            )
        pairs.append(Pair(symbol, coords[0], coords[1]))
    # Heurística voraz: resolver primero los pares con menor distancia Manhattan
    pairs.sort(key=lambda p: abs(p.start[0] - p.end[0]) + abs(p.start[1] - p.end[1]))
    return pairs
