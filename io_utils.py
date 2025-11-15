# io_utils.py
from board import Board


def load_board(path: str) -> Board:
    return Board.from_file(path)


def _idx_to_label(i: int) -> str:
    """Etiquetas tipo Excel: A, B, ..., Z, AA, AB, ..."""
    i += 1
    out = ""
    while i > 0:
        i, r = divmod(i - 1, 26)
        out = chr(ord('A') + r) + out
    return out

def print_board(board: Board, use_unicode: bool = False) -> None:
    """
    Imprime el tablero como tabla con:
      - Letras de fila (A, B, ...) a la izquierda (fuera de la tabla)
      - Números de columna (0,1,2,...) ARRIBA pero también FUERA de la tabla
      - Bordes ASCII o Unicode (opcional)
    """
    # Conjunto de caracteres para bordes
    if use_unicode:
        h, v = "─", "│"
        tl, tj, tr = "┌", "┬", "┐"
        lj, cx, rj = "├", "┼", "┤"
        bl, bj, br = "└", "┴", "┘"
    else:
        h, v = "-", "|"
        tl = tj = tr = lj = cx = rj = bl = bj = br = "+"

    cell_w = 1      # los símbolos (0-9, a-z) son 1 char
    pad = 1         # 1 espacio a cada lado dentro de la celda
    inner = cell_w + 2 * pad          # ancho interior de celda (3)
    left_w = len(_idx_to_label(board.rows - 1))  # ancho de etiqueta de fila

    def border(left_corner: str, mid: str, right_corner: str) -> str:
        seg = h * inner
        body = (seg + mid) * (board.cols - 1) + seg
        return " " * (left_w + 1) + left_corner + body + right_corner

    # ---- Encabezado de columnas (FUERA de la tabla) ----
    # offset = etiqueta de fila + espacio + (posición del borde izquierdo) + 1 hasta centro de la 1a celda
    offset = left_w + 3
    col_labels = []
    for c in range(board.cols):
        col_labels.append(f"{c:^{inner}}")
    # Entre etiquetas dejamos 1 espacio (coincide con el grosor del borde vertical)
    print(" " * offset + (" ".join(col_labels)))

    # ---- Tabla ----
    print(border(tl, tj, tr))
    for r in range(board.rows):
        row_label = _idx_to_label(r).rjust(left_w)
        cells = []
        for c in range(board.cols):
            ch = board.get(r, c)
            cells.append(f"{(ch if ch != ' ' else ' '):^{inner}}")
        print(f"{row_label} " + v + (v).join(cells) + v)
        if r < board.rows - 1:
            print(border(lj, cx, rj))
        else:
            print(border(bl, bj, br))