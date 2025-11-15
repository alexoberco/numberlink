# solver.py
from collections import deque
from typing import Optional, Set, Tuple

from board import Board, Pair, find_pairs

Coord = Tuple[int, int]


def bfs_dp_can_reach(board: Board, symbol: str, start: Coord, end: Coord) -> bool:
    """
    BFS sobre la grilla para verificar si end es alcanzable desde start,
    usando solo celdas vacías o del mismo símbolo.

    Se implementa como un DP iterativo (tabulación):
      dist[r][c] = distancia mínima desde start a (r,c)
    """
    rows, cols = board.rows, board.cols
    INF = rows * cols + 1
    dist = [[INF] * cols for _ in range(rows)]

    sr, sc = start
    dist[sr][sc] = 0
    q = deque([start])

    while q:
        r, c = q.popleft()
        if (r, c) == end:
            return True

        for nr, nc in board.neighbors(r, c):
            ch = board.get(nr, nc)

            # Solo podemos pisar:
            # - celdas vacías
            # - celdas del mismo símbolo
            # - o la celda final 'end'
            if (nr, nc) != end and ch not in (" ", symbol):
                continue

            if dist[nr][nc] == INF:
                dist[nr][nc] = dist[r][c] + 1
                q.append((nr, nc))

    return False


class NumberlinkSolver:

    def __init__(self, board: Board):
        self.board = board
        self.pairs = find_pairs(board)
        self.nodes_explored: int = 0
        self.solution: Optional[Board] = None
        self.memo_fail: Set[Tuple[int, str]] = set()

    # ---------- Utilidades internas ----------

    def _encode_board(self) -> str:
        """Codifica el tablero como string para usarlo en memoización."""
        return "".join("".join(row) for row in self.board.grid)

    # ---------- API pública ----------

    def solve(self) -> Optional[Board]:
        """Intenta resolver el tablero. Devuelve Board solucionado o None."""
        if self._solve_pair(0):
            return self.solution
        return None

    # ---------- Backtracking sobre pares ----------

    def _solve_pair(self, idx: int) -> bool:
        # Caso base: todas las parejas conectadas
        if idx == len(self.pairs):
            if self.board.full():
                self.solution = self.board.copy()
                return True
            return False

        # Estado para memoización: (pareja actual, configuración del tablero)
        state_key = (idx, self._encode_board())
        if state_key in self.memo_fail:
            return False

        pair: Pair = self.pairs[idx]
        sym = pair.symbol
        (r1, c1), (r2, c2) = pair.start, pair.end

        # Heurística: empezar desde el extremo con menos vecinos "libres"
        def free_neighbors(coord: Coord) -> int:
            r, c = coord
            cnt = 0
            for nr, nc in self.board.neighbors(r, c):
                ch = self.board.get(nr, nc)
                if ch == " " or (nr, nc) == (r1, c1) or (nr, nc) == (r2, c2):
                    cnt += 1
            return cnt

        if free_neighbors((r2, c2)) < free_neighbors((r1, c1)):
            start, end = (r2, c2), (r1, c1)
        else:
            start, end = (r1, c1), (r2, c2)

        visited_path = {start}

        # ---------- DFS interno (backtracking) para esta pareja ----------

        def dfs(r: int, c: int) -> bool:
            self.nodes_explored += 1

            # Poda por grafo/DP: si ya no hay camino posible al otro extremo, abortar.
            if not bfs_dp_can_reach(self.board, sym, (r, c), end):
                return False

            # Llegamos al extremo: pasar a la siguiente pareja
            if (r, c) == end:
                return self._solve_pair(idx + 1)

            # Elegir vecinos de forma voraz: más cerca (Manhattan) al extremo
            neighs = []
            for nr, nc in self.board.neighbors(r, c):
                if (nr, nc) in visited_path:
                    continue
                ch = self.board.get(nr, nc)
                if (nr, nc) != end and ch != " ":
                    continue
                dist_est = abs(nr - end[0]) + abs(nc - end[1])
                neighs.append((dist_est, (nr, nc)))

            neighs.sort(key=lambda x: x[0])  # greedy

            for _, (nr, nc) in neighs:
                prev_char = self.board.get(nr, nc)
                if (nr, nc) != end:
                    self.board.set(nr, nc, sym)
                visited_path.add((nr, nc))

                if dfs(nr, nc):
                    return True

                # backtrack
                visited_path.remove((nr, nc))
                if (nr, nc) != end:
                    self.board.set(nr, nc, prev_char)

            return False

        ok = dfs(start[0], start[1])
        if not ok:
            # Guardar que este estado (índice de pareja + tablero) lleva a fallo
            self.memo_fail.add(state_key)
        return ok
