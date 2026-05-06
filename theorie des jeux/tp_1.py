import numpy as np

#matrice de gains
def saisir_matrice():
    print("Entrez les gains du joueur (J1) :")
    J1 = np.zeros((2,2))
    for i in range(2):
        for j in range(2):
            J1[i,j] = float(input(f"Gain J1 pour actions ({i+1},{j+1}) : "))
    
    print("\nEntrez les gains du joueur (J2) :")
    J2 = np.zeros((2,2))
    for i in range(2):
        for j in range(2):
            J2[i,j] = float(input(f"Gain J2 pour actions ({i+1},{j+1}) : "))
    
    return J1, J2

def est_somme_nulle(J1, J2):
    return np.array_equal(J1, -J2)

# equilibre de Nash pur
def equilibre_nash_pur(J1, J2):
    eq = []
    for i in range(2):
        for j in range(2):
            meilleure_reponse_j1 = J1[i,j] >= J1[:,j].max()
            meilleure_reponse_j2 = J2[i,j] >= J2[i,:].max()
            if meilleure_reponse_j1 and meilleure_reponse_j2:
                eq.append((i+1,j+1))
    return eq

# equilibre de Nash mixte (calcul analytique)
def equilibre_nash_mixte(J1, J2):

    #J1
    denom1 = (J2[0,0] - J2[0,1] - J2[1,0] + J2[1,1])
    if denom1 != 0:
        p = (J2[1,1] - J2[0,1]) / denom1
    else:
        p = None

    #J2
    denom2 = (J1[0,0] - J1[1,0] - J1[0,1] + J1[1,1])
    if denom2 != 0:
        q = (J1[1,1] - J1[1,0]) / denom2
    else:
        q = None

    if p is not None and 0 <= p <=1 and q is not None and 0 <= q <=1:
        return (p, 1-p), (q, 1-q)
    else:
        return None

#dominantes/dominees
def strategie_dominee_dominante(J, joueur):
    resultats = []
    # action 1 par rapport 2
    if all(J[0,:] > J[1,:]):
        resultats.append("Action 1 strictement dominante")
    elif all(J[0,:] >= J[1,:]) and any(J[0,:] > J[1,:]):
        resultats.append("Action 1 faiblement dominante")
    elif all(J[0,:] < J[1,:]):
        resultats.append("Action 1 strictement dominée")
    elif all(J[0,:] <= J[1,:]) and any(J[0,:] < J[1,:]):
        resultats.append("Action 1 faiblement dominée")

    #actoin 2 par rapport 1
    if all(J[1,:] > J[0,:]):
        resultats.append("Action 2 strictement dominante")
    elif all(J[1,:] >= J[0,:]) and any(J[1,:] > J[0,:]):
        resultats.append("Action 2 faiblement dominante")
    elif all(J[1,:] < J[0,:]):
        resultats.append("Action 2 strictement dominee")
    elif all(J[1,:] <= J[0,:]) and any(J[1,:] < J[0,:]):
        resultats.append("Action 2 faiblement dominee")

    if not resultats:
        resultats.append("Pas de strategie dominante/dominee")

    return resultats

def main():
    J1, J2 = saisir_matrice()

    print("\n---------- Résultats --------")

    if est_somme_nulle(J1,J2):
        print("Le jeu est à somme nulle")
    else:
        print("Le jeu n'est pas à somme nulle")

    eq_purs = equilibre_nash_pur(J1,J2)
    if eq_purs:
        print("Equilibres de Nash pur : ", eq_purs)
    else:
        print("Aucun équilibre de Nash pur")

    eq_mixte = equilibre_nash_mixte(J1,J2)
    if eq_mixte:
        print(f"Equilibre de Nash mixte : J1 joue (A1={eq_mixte[0][0]:.2f}, A2={eq_mixte[0][1]:.2f}), "
              f"J2 joue (A1={eq_mixte[1][0]:.2f}, A2={eq_mixte[1][1]:.2f})")
    else:
        print("Pas d'équilibre de Nash mixte valide")

    print("\n- Strategies dominantes/dominees -")
    print("Joueur 1 : ", strategie_dominee_dominante(J1, 1))
    print("Joueur 2 : ", strategie_dominee_dominante(J2.T, 2)) 

if __name__ == "__main__":
    main()