#!/usr/bin/env python3
import argparse, random, heapq, time
from collections import deque

# ------------------------------------------------------------Utilitaires de plateau                                                    
def flatten(board):
    """[[1,2],[3,0]] -> [1,2,3,0]"""
    return [t for row in board for t in row]

def inversions(tile_list):
    """Nombre d'inversions (0 exclu)."""
    tiles = [t for t in tile_list if t]
    return sum(
        1
        for i in range(len(tiles))
        for j in range(i + 1, len(tiles))
        if tiles[i] > tiles[j]
    )

def is_solvable(tile_list, size):
    """Test classique de résolubilité (3×3 et 4×4 compris)."""
    inv = inversions(tile_list)
    if size % 2:                       
        return inv % 2 == 0
    row_blank = tile_list.index(0) // size          # 0 indexé depuis le haut
    row_from_bottom = size - row_blank              # 1 indexé depuis le bas
    return (inv + row_from_bottom) % 2 == 0

def random_solvable_board(size):
    tiles = list(range(size * size))
    while True:
        random.shuffle(tiles)
        if is_solvable(tiles, size):
            return [tiles[i * size:(i + 1) * size] for i in range(size)]

# -----------------------------------------------------------------------un état 
class State:
    moves = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}

    def __init__(self, board, parent=None, move=None, g=0):
        self.board, self.parent, self.move, self.g = board, parent, move, g
        self.size = len(board)
        self.key = tuple(flatten(board))            # cle pour set/dict

    # --------------------------------------------------------- heuristiques 
    def h(self, kind: str) -> int:
        if kind == "misplaced":
            return sum(t and t != i + 1 for i, t in enumerate(self.key))
        if kind == "manhattan":
            d, n = 0, self.size
            for idx, t in enumerate(self.key):
                if t:
                    x, y = divmod(idx, n)
                    gx, gy = divmod(t - 1, n)
                    d += abs(x - gx) + abs(y - gy)
            return d
        return 0

    # ------------------------------------------------------- generation successeur
    def successors(self):
        n = self.size
        zi, zj = next(
            (i, j) for i in range(n) for j in range(n) if self.board[i][j] == 0
        )
        for m, (di, dj) in self.moves.items():
            ni, nj = zi + di, zj + dj
            if 0 <= ni < n and 0 <= nj < n:
                nb = [row[:] for row in self.board]
                nb[zi][zj], nb[ni][nj] = nb[ni][nj], nb[zi][zj]
                yield m, State(nb, self, m, self.g + 1)

#---------------------------------------- ---------- Algos de recherche

def bfs(start, goal_key):
    queue, visited, expanded = deque([start]), {start.key}, 0
    while queue:
        s = queue.popleft(); expanded += 1
        if s.key == goal_key:
            return s, expanded
        for _, nxt in s.successors():
            if nxt.key not in visited:
                visited.add(nxt.key)
                queue.append(nxt)
    return None, expanded

def dfs(start, goal_key, limit=50_000):
    stack, visited, expanded = [start], {start.key}, 0
    while stack:
        s = stack.pop(); expanded += 1
        if s.key == goal_key:
            return s, expanded
        if s.g < limit:
            for _, nxt in reversed(list(s.successors())):
                if nxt.key not in visited:
                    visited.add(nxt.key)
                    stack.append(nxt)
    return None, expanded

def best_first(start, goal_key, heuristic):
    pq = [(start.h(heuristic), 0, start)]           # (h, uid, state)
    uid, visited, expanded = 1, {start.key}, 0
    while pq:
        h_val, _, s = heapq.heappop(pq); expanded += 1
        if s.key == goal_key:
            return s, expanded
        for _, nxt in s.successors():
            if nxt.key not in visited:
                visited.add(nxt.key)
                uid += 1
                heapq.heappush(pq, (nxt.h(heuristic), uid, nxt))
    return None, expanded

def astar(start, goal_key, heuristic):
    pq = [(start.h(heuristic), 0, start)]           # (f, uid, state)
    best_g, uid, expanded = {start.key: 0}, 1, 0
    while pq:
        f, _, s = heapq.heappop(pq); expanded += 1
        if s.key == goal_key:
            return s, expanded
        if s.g > best_g.get(s.key, 1e9):
            continue
        for _, nxt in s.successors():
            g = s.g + 1
            if g < best_g.get(nxt.key, 1e9):
                best_g[nxt.key] = g
                uid += 1
                heapq.heappush(pq, (g + nxt.h(heuristic), uid, nxt))
    return None, expanded

# --------------------------------------------------------------------Affichage                                                                  #

def print_board(b):
    w = len(str(len(b) * len(b) - 1))
    for row in b:
        print(" ".join(f"{t:>{w}}" if t else " " * w for t in row))
    print()

def reconstruct(sol):
    path = []
    while sol:
        path.append(sol)
        sol = sol.parent
    return list(reversed(path))

#  ---------------------------------------------------------Programme principal

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=3,
                    help="k pour un puzzle k×k (défaut 3 → 8-puzzle)")
    ap.add_argument("--algo",
                    choices=["bfs", "dfs", "best", "astar"],
                    default="astar")
    ap.add_argument("--heuristic",
                    choices=["manhattan", "misplaced"],
                    default="manhattan",
                    help="ignoré par BFS / DFS")
    ap.add_argument("--state", nargs="+",
                    help="k² entiers (0 = case vide) ; omis → plateau aléatoire")
    ap.add_argument("--random", action="store_true",
                    help="force un plateau aléatoire solvable")
    args = ap.parse_args()

    n = args.size
    if args.random or not args.state:
        board = random_solvable_board(n)
    else:
        flat = [int(x) for x in args.state]
        if len(flat) != n * n:
            ap.error(f"Il faut exactement {n*n} entiers pour --state.")
        if not is_solvable(flat, n):
            print("Plateau insoluble (parité d'inversions)."); return
        board = [flat[i * n:(i + 1) * n] for i in range(n)]

    goal_key = tuple(range(1, n * n)) + (0,)
    start = State(board)

    print(f"Puzzle {n}×{n} → n = {n*n - 1}")
    t0 = time.perf_counter()

    if args.algo == "bfs":
        sol, expanded = bfs(start, goal_key)
    elif args.algo == "dfs":
        sol, expanded = dfs(start, goal_key)
    elif args.algo == "best":
        sol, expanded = best_first(start, goal_key, args.heuristic)
    else:
        sol, expanded = astar(start, goal_key, args.heuristic)

    dt = time.perf_counter() - t0
    if not sol:
        print("Aucun chemin trouvé dans les limites fixées."); return

    path = reconstruct(sol)
    print(f"Solution en {path[-1].g} mouvements | "
          f"{expanded} nœuds explorés | {dt:.3f}s\n")

    for step, st in enumerate(path):
        print(f"Mouvement {step}:")
        print_board(st.board)

if __name__ == "__main__":
    main()