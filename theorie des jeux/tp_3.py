import numpy as np

def saisir_matrices():
    n = int(input("Entrez le nombre d'actions pour J1 : "))
    m = int(input("Entrez le nombre d'actions pour J2 : "))

    print("\nEntrez les gains du J1 :")
    J1 = np.zeros((n, m))
    for i in range(n):
        for j in range(m):
            J1[i, j] = float(input(f"Gain J1 pour actions ({i+1}, {j+1}) : "))

    print("\nEntrez les gains du J2 :")
    J2 = np.zeros((n, m))
    for i in range(n):
        for j in range(m):
            J2[i, j] = float(input(f"Gain J2 pour actions ({i+1}, {j+1}) : "))

    return J1, J2

def est_somme_nulle(J1, J2):

    return np.array_equal(J1 + J2, np.zeros_like(J1))

def trouver_equilibres_nash(J1, J2):

    n, m = J1.shape
    nash_purs = []

    for i in range(n):
        for j in range(m):
            meilleur_J1 = J1[i, j] >= J1[:, j].max()  # J1 choisit la meilleure action en  j
            meilleur_J2 = J2[i, j] >= J2[i, :].max()  # J2 choisit la meilleure action en  i

            if meilleur_J1 and meilleur_J2:
                nash_purs.append((i + 1, j + 1))

    return nash_purs

def strategie_dominance(J):
    #identifie les stratege dominantes/dominees
    n, m = J.shape
    resultat = []

    for i in range(n):
        for k in range(n):
            if i != k:
                if all(J[i, :] > J[k, :]):  # Strateg i > Strateg k strictement
                    resultat.append(f"Action {i+1} strictement dominante sur {k+1}")
                elif all(J[i, :] >= J[k, :]) and any(J[i, :] > J[k, :]):  # Strateg i >= Strateg k faiblement
                    resultat.append(f"Action {i+1} faiblement dominante sur {k+1}")
                elif all(J[i, :] < J[k, :]):  # Strateg i < Strateg k strictement
                    resultat.append(f"Action {i+1} strictement dominee par {k+1}")
                elif all(J[i, :] <= J[k, :]) and any(J[i, :] < J[k, :]):  # Strateg i <= Strateg k faiblement
                    resultat.append(f"Action {i+1} faiblement dominee par {k+1}")

    return resultat if resultat else ["Aucune stratégie dominante ou dominée"]

def analyser_jeu(J1, J2):

    print("\n--- Résultats -")

    if est_somme_nulle(J1, J2):
        print("Le jeu est à somme nulle.")
    else:
        print("Le jeu n'est PAS à somme nulle.")
    
    equilibres = trouver_equilibres_nash(J1, J2)
    if equilibres:
        print("Equilibres de Nash purs : ", equilibres)
    else:
        print("Aucun équilibre de Nash pur trouve.")

    print("\n--- Stratégies Dominantes/Dominées ---")
    print("Joueur 1 : ", strategie_dominance(J1))
    print("Joueur 2 : ", strategie_dominance(J2.T)) 

def main():
    J1, J2 = saisir_matrices()
    analyser_jeu(J1, J2)

if __name__ == "__main__":
    main()