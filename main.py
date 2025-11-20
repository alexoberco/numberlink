# main.py
import sys
import time
import threading
from io_utils import load_board, print_board
from solver import NumberlinkSolver

def _start_ticker() -> tuple:
    """
    Lanza un hilo que actualiza (en la misma línea) el tiempo transcurrido en segundos.
    Devuelve (t0, stop_event, thread) para poder detenerlo y medir el total.
    """
    t0 = time.time()
    stop_evt = threading.Event()

    def _run():

        while not stop_evt.is_set():
            elapsed = time.time() - t0
            sys.stdout.write(f"\rTiempo transcurrido: {elapsed:6.2f} s")
            sys.stdout.flush()
            # dormir poco para refrescar suave sin spamear la consola
            stop_evt.wait(0.2)

    th = threading.Thread(target=_run, daemon=True)
    th.start()
    return t0, stop_evt, th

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

    # Iniciar contador en vivo
    t0, stop_evt, th = _start_ticker()

    solver = NumberlinkSolver(board)
    solution = solver.solve()

    # Detener contador y bajar línea
    stop_evt.set()
    th.join(timeout=1.0)
    sys.stdout.write("\n")  # asegura salto de línea tras el ticker

    total = time.time() - t0

    if solution is None:
        print("No se encontró solución.")
        print(f"Tiempo total: {total:.2f} s")
    else:
        print("Solución encontrada:")
        print_board(solution)
        print()
        print(f"Nodos explorados (backtracking): {solver.nodes_explored}")
        print(f"Estados memorizados (DP memoización): {len(solver.memo_fail)}")
        print(f"Tiempo total: {total:.2f} s")

if __name__ == "__main__":
    main()
