import numpy as np
from itertools import product

def saisir_jeu():

    n = int(input("Entrez le nombre de joueurs : "))
    
    # entrer du nbr d'actions pour chaque joueur
    actions = []
    for i in range(n):
        actions.append(int(input(f"Entrez le nombre d'actions pour Joueur {i+1} : ")))

    # initialise des matrices de gains pour chaque joueur
    gains = []
    for j in range(n):
        print(f"\nEntrez les gains du Joueur {j+1} pour chaque combinaison d'actions :")
        shape = tuple(actions)
        G = np.zeros(shape)
        
        # genere tous les conbi possibles d'actions
        for index in product(*[range(a) for a in actions]):
            G[index] = float(input(f"Gain J{j+1} pour actions {tuple(i+1 for i in index)} : "))

        gains.append(G)
    
    return gains, actions

def est_somme_nulle(gains):
    somme = np.sum(gains, axis=0)
    return np.all(somme == 0)

def trouver_equilibres_nash(gains, actions):
   
    indices_actions = [range(a) for a in actions]
    equilibres = []

    for index in product(*indices_actions):
        est_nash = True
        for j in range(len(gains)):
            meilleur_gain = np.max(gains[j].take(index[j], axis=j))  # Meilleur gain pour Joueur j
            if gains[j][index] < meilleur_gain:
                est_nash = False
                break
        if est_nash:
            equilibres.append(tuple(i+1 for i in index))

    return equilibres

def strategie_dominance(gains, actions):
    n = len(gains)
    dominances = {j: [] for j in range(n)}

    for j in range(n):
        nb_strategies = actions[j]
        autres_joueurs = [i for i in range(n) if i != j]
        autres_actions = [actions[i] for i in autres_joueurs]

        for s1 in range(nb_strategies):
            for s2 in range(nb_strategies):
                if s1 != s2:
                    strictement_dominante = True
                    faiblement_dominante = True

                    for autres in product(*[range(a) for a in autres_actions]):
                        indices1 = list(autres)
                        indices1.insert(j, s1)
                        indices2 = list(autres)
                        indices2.insert(j, s2)

                        if gains[j][tuple(indices1)] <= gains[j][tuple(indices2)]:
                            strictement_dominante = False
                        if gains[j][tuple(indices1)] < gains[j][tuple(indices2)]:
                            faiblement_dominante = False

                    if strictement_dominante:
                        dominances[j].append(f"Action {s1+1} strictement dominante sur {s2+1}")
                    elif faiblement_dominante:
                        dominances[j].append(f"Action {s1+1} faiblement dominante sur {s2+1}")

    return dominances

def analyser_jeu():
    gains, actions = saisir_jeu()

    print("\n--- Résultats ---")
    
    if est_somme_nulle(gains):
        print(" Le jeu est à somme nulle.")
    else:
        print(" Le jeu n'est pas à somme nulle.")

    equilibres = trouver_equilibres_nash(gains, actions)
    if equilibres:
        print("Equilibres de Nash purs : ", equilibres)
    else:
        print("Aucun équilibre de Nash pur trouvé.")

    print("\n-- Strategie  dominantes/dominees --")
    dominances = strategie_dominance(gains, actions)
    for j in range(len(gains)):
        print(f"Joueur {j+1} : {dominances[j] if dominances[j] else 'Aucune stratégie dominante/domine'}")

if __name__ == "__main__":
    analyser_jeu()