import numpy as np

def saisir_matrice():
# ecriture de matrice de gains
    print("Entrez les gains du joueur ligne (J1) :")
    J1 = np.zeros((2,2))
    for i in range(2):
        for j in range(2):
            J1[i,j] = float(input(f"Gain J1 pour actions ({i+1},{j+1}) : "))
    
    print("\nEntrez les gains du joueur colonne (J2) :")
    J2 = np.zeros((2,2))
    for i in range(2):
        for j in range(2):
            J2[i,j] = float(input(f"Gain J2 pour actions ({i+1},{j+1}) : "))
    
    return J1, J2

def equilibre_nash_mixte(J1, J2):
    # Calcul des proba de equilibre de Nash mixte
    denom1 = (J2[0,0] - J2[0,1] - J2[1,0] + J2[1,1])
    denom2 = (J1[0,0] - J1[1,0] - J1[0,1] + J1[1,1])

    if denom1 != 0:
        p = (J2[1,1] - J2[0,1]) / denom1
    else:
        p = None

    if denom2 != 0:
        q = (J1[1,1] - J1[1,0]) / denom2
    else:
        q = None

    if p is not None and 0 <= p <= 1 and q is not None and 0 <= q <= 1:
        return (p, 1 - p), (q, 1 - q)
    return None

def simulation_jeu(J1, J2, p1, p2, n_simulations=1000):
    #n_simulations du jeu avec proba p1 / p2
    gains_J1, gains_J2 = 0, 0

    for _ in range(n_simulations):
        action_J1 = np.random.choice([0, 1], p=[p1, 1 - p1])  # Bernoulli p1
        action_J2 = np.random.choice([0, 1], p=[p2, 1 - p2])  # Bernoulli p2

        gains_J1 += J1[action_J1, action_J2]
        gains_J2 += J2[action_J1, action_J2]

    return gains_J1 / n_simulations, gains_J2 / n_simulations  # moyenne empirique

def main():
 
    J1, J2 = saisir_matrice()
    
    eq_mixte = equilibre_nash_mixte(J1, J2)

    choix_p1 = input("Joueur 1 : Utiliser l'équilibre de Nash mixte ? (O/N) : ").strip().lower()
    choix_p2 = input("Joueur 2 : Utiliser l'équilibre de Nash mixte ? (O/N) : ").strip().lower()
    
    if eq_mixte and choix_p1 == 'o':
        p1 = eq_mixte[0][0]
    else:
        p1 = float(input("Entrez la probabilité p1 de Joueur 1 (entre 0 et 1) : "))

    if eq_mixte and choix_p2 == 'o':
        p2 = eq_mixte[1][0]
    else:
        p2 = float(input("Entrez la probabilité p2 de Joueur 2 (entre 0 et 1) : "))

    gain_moyen_J1, gain_moyen_J2 = simulation_jeu(J1, J2, p1, p2)

    print("\n-- Resultats des simulations --")
    print(f"Probabilite utilises : Joueur 1 (p1={p1:.2f}), Joueur 2 (p2={p2:.2f})")
    print(f"Gain moyen Joueur 1 : {gain_moyen_J1:.3f}")
    print(f"Gain moyen Joueur 2 : {gain_moyen_J2:.3f}")

if __name__ == "__main__":
    main()