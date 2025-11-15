# main.py
import sys
from io_utils import load_board, print_board
from solver import NumberlinkSolver


def main():
    if len(sys.argv) < 2:
        print("Uso: python main.py ruta/al/archivo.txt")
        print("Ejemplo: python main.py data/numberlink_00.txt")
        sys.exit(1)

    path = sys.argv[1]
    board = load_board(path)

    print("Tablero inicial:")
    print_board(board)
    print()

    solver = NumberlinkSolver(board)
    solution = solver.solve()

    if solution is None:
        print("No se encontró solución.")
    else:
        print("Solución encontrada:")
        print_board(solution)
        print()
        print(f"Nodos explorados (backtracking): {solver.nodes_explored}")
        print(f"Estados memorizados (DP memoización): {len(solver.memo_fail)}")


if __name__ == "__main__":
    main()
