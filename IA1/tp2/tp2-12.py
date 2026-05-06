import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
from sklearn.metrics import accuracy_score, classification_report

# Charger les données pour la détection de spam
def charger_donnees_spam(fichier_entrainement, fichier_test):
    # Lire les fichiers CSV contenant les données
    donnees_entrainement = pd.read_csv(fichier_entrainement, sep=';')
    donnees_test = pd.read_csv(fichier_test)

    print("Colonnes dans le fichier d'entraînement :", donnees_entrainement.columns.tolist())
    print("Colonnes dans le fichier de test :", donnees_test.columns.tolist())

    # Vérifier et définir la colonne cible
    colonne_cible = "GOAL-Spam"  
    if colonne_cible not in donnees_entrainement.columns:
        raise KeyError(f"Colonne cible '{colonne_cible}' introuvable dans le fichier d'entraînement.")
    if "Spam" not in donnees_test.columns:
        raise KeyError(f"Colonne cible 'Spam' introuvable dans le fichier de test.")

    # Séparer les caractéristiques (X) et la cible (y)
    X_entrainement = donnees_entrainement.drop(columns=[colonne_cible])
    y_entrainement = donnees_entrainement[colonne_cible].map({"Yes": 1, "No": 0})  # Convertir en valeurs binaires
    X_test = donnees_test.drop(columns=["Spam"])
    y_test = donnees_test["Spam"]

    return X_entrainement, y_entrainement, X_test, y_test

# Modèle M1 : Réseau de neurones simple (sans couche cachée)
def modele_reseau_simple(X_train, y_train, X_test, y_test):
    modele = Sequential([
        Dense(1, activation='sigmoid', input_dim=X_train.shape[1])  # Une seule couche de sortie avec activation sigmoïde
    ])
    modele.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

    # Entraîner le modèle
    modele.fit(X_train, y_train, epochs=50, batch_size=32, verbose=1)
    
    # Évaluer les performances
    _, precision = modele.evaluate(X_test, y_test, verbose=0)
    print(f"Précision du Modèle M1 : {precision * 100:.2f}%")
    return modele

# Modèle M2 : Réseau de neurones avec une couche cachée
def modele_reseau_avance(X_train, y_train, X_test, y_test):
    modele = Sequential([
        Dense(16, activation='relu', input_dim=X_train.shape[1]),  # Couche cachée avec 16 neurones et activation ReLU
        Dense(1, activation='sigmoid')  # Couche de sortie avec activation sigmoïde
    ])
    modele.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

    # Entraîner le modèle
    modele.fit(X_train, y_train, epochs=50, batch_size=32, verbose=1)
    
    # Évaluer les performances
    _, precision = modele.evaluate(X_test, y_test, verbose=0)
    print(f"Précision du Modèle M2 : {precision * 100:.2f}%")
    return modele

# Point d'entrée principal
if __name__ == "__main__":
    # Chemins vers les fichiers contenant les données
    fichier_entrainement = "/home/etudiants/taibi6/Bureau/ia/tp2/Uses_Cases/Spam/Spam detection - For model creation.csv"
    fichier_test = "/home/etudiants/taibi6/Bureau/ia/tp2/Uses_Cases/Spam/Spam detection - For prediction.csv"

    # Charger les données d'entraînement et de test
    X_train, y_train, X_test, y_test = charger_donnees_spam(fichier_entrainement, fichier_test)

    # Normaliser les données pour éviter les biais dus aux échelles différentes
    normaliseur = StandardScaler()
    X_train = normaliseur.fit_transform(X_train)
    X_test = normaliseur.transform(X_test)

    # Entraîner et évaluer le Modèle M1
    print("=== Modèle M1 : Réseau de Neurones Simple ===")
    modele_reseau_simple(X_train, y_train, X_test, y_test)

    # Entraîner et évaluer le Modèle M2
    print("\n=== Modèle M2 : Réseau de Neurones avec Couche Cachée ===")
    modele_reseau_avance(X_train, y_train, X_test, y_test)
