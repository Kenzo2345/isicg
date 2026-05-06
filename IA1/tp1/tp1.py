import numpy as np
import matplotlib.pyplot as plt

# 1. Création des données
def creer_jeu_de_donnees():
    # Générer  points pour  classe 0
    classe_0_x = np.random.uniform(0, 10, 1000)
    classe_0_y = np.random.uniform(0, 10, 1000)
    classe_0 = np.column_stack((classe_0_x, classe_0_y))

    # Générer  points pour  classe 1
    classe_1_x = np.random.uniform(-10, 0, 1000)
    classe_1_y = np.random.uniform(0, 10, 1000)
    classe_1 = np.column_stack((classe_1_x, classe_1_y))

    #   étiquettes
    etiquettes_classe_0 = np.zeros(len(classe_0))
    etiquettes_classe_1 = np.ones(len(classe_1))

    # Combiner  données
    donnees = np.vstack((classe_0, classe_1))
    etiquettes = np.hstack((etiquettes_classe_0, etiquettes_classe_1))

    return donnees, etiquettes

# 2. Entraînement d'un neurone simple
def entrainer_neurone(X_train, y_train, taux_apprentissage=0.01, iterations=1000):
    # Initialisation aléatoire des poids et du biais
    poids = np.random.rand(2)
    biais = np.random.rand()

    for _ in range(iterations):
        for entree, sortie_attendue in zip(X_train, y_train):
            # Calcul de la sortie avec la fonction sigmoïde
            z = np.dot(poids, entree) + biais
            sortie = 1 / (1 + np.exp(-z))

            # Calcul de l'erreur
            erreur = sortie_attendue - sortie

            # Mise à jour des poids et du biais
            poids += taux_apprentissage * erreur * entree
            biais += taux_apprentissage * erreur

    return poids, biais

# 3. Évaluation du modèle
def evaluer_neurone(X_test, y_test, poids, biais):
    nb_correct = 0

    for entree, sortie_attendue in zip(X_test, y_test):
        # Calcul de la sortie
        z = np.dot(poids, entree) + biais
        sortie = 1 / (1 + np.exp(-z))

        # Prédiction binaire
        prediction = 1 if sortie >= 0.5 else 0

        # Comparer la prédiction avec la sortie attendue
        if prediction == sortie_attendue:
            nb_correct += 1

    # Calcul de la précision
    precision = nb_correct / len(y_test)
    return precision

if __name__ == "__main__":
    
    donnees, etiquettes = creer_jeu_de_donnees()

    
    indices = np.arange(len(donnees))
    np.random.shuffle(indices)
    seuil = int(0.8 * len(donnees))
    indices_train, indices_test = indices[:seuil], indices[seuil:]

    X_train, y_train = donnees[indices_train], etiquettes[indices_train]
    X_test, y_test = donnees[indices_test], etiquettes[indices_test]

    # Entraînement du modèle
    poids, biais = entrainer_neurone(X_train, y_train)

    # Évaluation du modèle
    precision = evaluer_neurone(X_test, y_test, poids, biais)

    # Affichage des résultats
    print(f"Poids optimisés : {poids}")
    print(f"Biais optimisé : {biais}")
    print(f"Taux de précision : {precision * 100:.2f}%")

    # Visualisation des données
    plt.scatter(donnees[etiquettes == 0][:, 0], donnees[etiquettes == 0][:, 1], color='blue', label='Classe 0')
    plt.scatter(donnees[etiquettes == 1][:, 0], donnees[etiquettes == 1][:, 1], color='red', label='Classe 1')
    plt.title("Répartition des données générées")
    plt.xlabel("Axe x")
    plt.ylabel("Axe y")
    plt.legend()
    plt.show()
