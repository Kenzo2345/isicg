#!/usr/bin/env python3
import argparse, csv, itertools, math, random, time
from collections import defaultdict
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

def held_karp(dist: np.ndarray) -> float:
    n = len(dist)
    C = {(1 << i, i): dist[0, i] for i in range(1, n)}
    for s in range(2, n):
        for subset in (comb for comb in itertools.combinations(range(1, n), s)):
            bits = sum(1 << k for k in subset)
            for j in subset:
                prev = bits ^ (1 << j)
                C[(bits, j)] = min(C[(prev, k)] + dist[k, j] for k in subset if k != j)
    bits_all = (1 << n) - 2
    return min(C[(bits_all, j)] + dist[j, 0] for j in range(1, n))


# -----------------------------------------------------------------------ACO
class AntColonyTSP:
    def __init__(self, n, dist, ants=20, alpha=1.0, beta=2.0,
                 rho=0.6, iters=200):
        self.n, self.dist, self.m = n, dist, ants
        self.a, self.b, self.rho, self.iters = alpha, beta, rho, iters
        self.pher = np.ones((n, n))
        self.best_path, self.best_len = None, math.inf

    def run(self):
        for _ in range(self.iters):
            paths = [self._build_path() for _ in range(self.m)]
            self._evaporate()
            self._deposit(paths)
        return self.best_path, self.best_len

    def _build_path(self):
        start = random.randrange(self.n)
        path = [start]
        while len(path) < self.n:
            nxt = self._select(path)
            path.append(nxt)
        path.append(start)
        d = self._length(path)
        if d < self.best_len:
            self.best_len, self.best_path = d, path
        return path

    def _select(self, path):
        i = path[-1]
        probs = np.zeros(self.n)
        unseen = [j for j in range(self.n) if j not in path]
        if not unseen:
            return path[0]  
        for j in unseen:
            tau = self.pher[i, j] ** self.a
            eta = (1 / self.dist[i, j]) ** self.b
            probs[j] = tau * eta
        total = probs.sum()
        if total == 0:                       # évite division par 0
            return random.choice(unseen)
        probs /= total
        return np.random.choice(self.n, p=probs)

    # --------------------------- utilitaires 
    def _length(self, path):
        return sum(self.dist[path[k], path[k + 1]] for k in range(len(path) - 1))

    def _evaporate(self):
        self.pher *= (1 - self.rho)

    def _deposit(self, paths):
        for path in paths:
            d = self._length(path)
            delta = 1 / d
            for i in range(len(path) - 1):
                a, b = path[i], path[i + 1]
                self.pher[a, b] += delta
                self.pher[b, a] += delta  # symétrique

class GeneticTSP:
    def __init__(self, n, dist, pop_init,
                 pop_size=100, gens=400, mut=0.05):
        self.n, self.dist = n, dist
        self.pop_size, self.gens, self.mut = pop_size, gens, mut
        self.pop = pop_init[:]  # liste de chemins (sans retour à 0)
        self.best_history = []

    # --------------------------- fitness & length ---------
    def _length(self, path):
        return sum(self.dist[path[i], path[i + 1]] for i in range(self.n - 1)) \
             + self.dist[path[-1], path[0]]

    def _fitness(self, path):
        return 1 / (self._length(path) + 1e-9)

    # --------------------------- opérateurs GA ---------
    def _select(self):
        k = 5
        contenders = random.choices(self.pop, k=k)
        return max(contenders, key=self._fitness)

    def _crossover_OX(self, p1, p2):
        a, b = sorted(random.sample(range(self.n), 2))
        child = [None] * self.n
        child[a:b] = p1[a:b]
        fill = [c for c in p2 if c not in child]
        idx = 0
        for i in range(self.n):
            if child[i] is None:
                child[i] = fill[idx]
                idx += 1
        return child

    def _mutate(self, ind):
        if random.random() < self.mut:
            i, j = sorted(random.sample(range(self.n), 2))
            ind[i:j] = list(reversed(ind[i:j]))

    # --------------------------- boucle GA --------------------------------- 
    def run(self):
        for _ in range(self.gens):
            self.pop.sort(key=self._fitness, reverse=True)
            new_pop = self.pop[:10]  # élitisme
            while len(new_pop) < self.pop_size:
                c = self._crossover_OX(self._select(), self._select())
                self._mutate(c)
                new_pop.append(c)
            self.pop = new_pop
            best = min(self.pop, key=self._length)
            self.best_history.append(self._length(best))
        best = min(self.pop, key=self._length)
        return best, self._length(best)


# -----------------------------------------exécution pour une (n, graine)     
def run_one_instance(n, ants, aco_iter,
                     ga_pop, ga_gen, ga_mut,
                     exact=True):
    dist = np.random.randint(10, 100, (n, n))
    dist = (dist + dist.T) // 2
    np.fill_diagonal(dist, 0)

    t0 = time.perf_counter()
    aco_path, aco_len = AntColonyTSP(n, dist, ants, iters=aco_iter).run()
    t_aco = time.perf_counter() - t0

    pop0 = [aco_path[:-1]]  # on enlève le retour pour GA
    while len(pop0) < ga_pop:
        pop0.append(random.sample(range(n), n))
    t0 = time.perf_counter()
    ga_path, ga_len = GeneticTSP(n, dist, pop0,
                                 pop_size=ga_pop,
                                 gens=ga_gen,
                                 mut=ga_mut).run()
    t_ga = time.perf_counter() - t0

    opt_len = held_karp(dist) if exact and n <= 12 else None
    return n, opt_len, aco_len, ga_len, t_aco, t_ga


# ------------------------------------------Boucle  globale  
def main():
    p = argparse.ArgumentParser()
    p.add_argument("--min_n", type=int, default=4)
    p.add_argument("--max_n", type=int, default=12)
    p.add_argument("--runs", type=int, default=10)
    p.add_argument("--ants", type=int, default=20)
    p.add_argument("--aco_iter", type=int, default=200)
    p.add_argument("--ga_pop", type=int, default=100)
    p.add_argument("--ga_gen", type=int, default=400)
    p.add_argument("--ga_mut", type=float, default=0.05)
    p.add_argument("--seed", type=int)
    p.add_argument("--csv", type=Path, default=Path("tsp_metrics.csv"))
    p.add_argument("--plots", action="store_true")
    p.add_argument("--held", type=bool, default=True,
                   help="calcule Held-Karp si n≤12")
    args = p.parse_args()

    if args.seed is not None:
        random.seed(args.seed)
        np.random.seed(args.seed)

    header = ["n", "opt", "aco_len", "ga_len", "t_aco", "t_ga"]
    write_header = not args.csv.exists()
    with args.csv.open("a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(header)
        for n in range(args.min_n, args.max_n + 1):
            for _ in range(args.runs):
                row = run_one_instance(n,
                                       args.ants, args.aco_iter,
                                       args.ga_pop, args.ga_gen, args.ga_mut,
                                       exact=args.held)
                writer.writerow(row)
                print("n =", n, "→", row[1:])  # suivi console

    if args.plots:
        import pandas as pd
        df = pd.read_csv(args.csv)
        fig1 = df.groupby("n")[["t_aco", "t_ga"]].mean().plot(marker="o")
        fig1.set_xlabel("Taille n")
        fig1.set_ylabel("Temps moyen (s)")
        fig1.get_figure().savefig("temps_vs_n.png", dpi=150)

        if "opt" in df.columns:
            df = df.dropna()
            df["err_aco_%"] = 100 * (df["aco_len"] - df["opt"]) / df["opt"]
            df["err_ga_%"] = 100 * (df["ga_len"] - df["opt"]) / df["opt"]
            fig2 = df.boxplot(column=["err_aco_%", "err_ga_%"], by="n",
                              grid=False, figsize=(8, 5))
            plt.suptitle("")
            plt.ylabel("Erreur relative (%)")
            plt.savefig("erreur_vs_n.png", dpi=150)
        print("Graphiques enregistrés (temps_vs_n.png, erreur_vs_n.png)")

if __name__ == "__main__":
    main()