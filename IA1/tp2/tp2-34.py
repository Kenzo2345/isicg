import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, classification_report
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.utils import to_categorical

# Charger les données sur les maladies cardiovasculaires
def charger_donnees_cardio(fichier_entrainement, fichier_test):
    # Lire les fichiers CSV
    donnees_entrainement = pd.read_csv(fichier_entrainement, sep=';', decimal=',')
    donnees_test = pd.read_csv(fichier_test, sep=',', decimal=',')

    # Encodage des colonnes catégoriques
    colonnes_categoriques = ["Sex", "Chest Pain type", "Fasting blood pressure (>120mg/dl)", 
                             "Resting ECG results", "Exercise induced angina", 
                             "Slope of the ST segment", "Thalassemia"]
    encodeur = LabelEncoder()
    for col in colonnes_categoriques:
        donnees_entrainement[col] = encodeur.fit_transform(donnees_entrainement[col])
        donnees_test[col] = encodeur.transform(donnees_test[col])

    # Identifier la colonne cible
    colonne_cible = "GOAL-Heart Disease"
    donnees_entrainement[colonne_cible] = donnees_entrainement[colonne_cible].map({"Yes": 1, "No": 0})
    donnees_test[colonne_cible] = donnees_test[colonne_cible].map({"Yes": 1, "No": 0})

    # Séparer les caractéristiques et les étiquettes
    X_entrainement = donnees_entrainement.drop(columns=[colonne_cible])
    y_entrainement = donnees_entrainement[colonne_cible]
    X_test = donnees_test.drop(columns=[colonne_cible])
    y_test = donnees_test[colonne_cible]

    return X_entrainement, y_entrainement, X_test, y_test

# Modèle M3 : Bayes Naïf
def modele_bayes_naif(X_entrainement, y_entrainement, X_test, y_test):
    modele = GaussianNB()
    modele.fit(X_entrainement, y_entrainement)
    y_pred = modele.predict(X_test)
    precision = accuracy_score(y_test, y_pred)
    print(f"Précision du Modèle M3 (Bayes Naïf) : {precision * 100:.2f}%")
    print(classification_report(y_test, y_pred))
    return modele

# Modèle M4 : Réseau de neurones
def modele_reseau_neurones(X_entrainement, y_entrainement, X_test, y_test):
    # Conversion des étiquettes en format one-hot
    n_classes = len(np.unique(y_entrainement))
    y_entrainement_onehot = to_categorical(y_entrainement, num_classes=n_classes)
    y_test_onehot = to_categorical(y_test, num_classes=n_classes)

    # Définition du réseau de neurones
    modele = Sequential([
        Dense(64, activation='relu', input_dim=X_entrainement.shape[1]),
        Dense(32, activation='relu'),
        Dense(n_classes, activation='softmax')
    ])
    modele.compile(optimizer=Adam(learning_rate=0.001), loss='categorical_crossentropy', metrics=['accuracy'])

    # Entraînement du modèle
    modele.fit(X_entrainement, y_entrainement_onehot, epochs=50, batch_size=32, validation_data=(X_test, y_test_onehot), verbose=1)
    _, precision = modele.evaluate(X_test, y_test_onehot, verbose=0)
    print(f"Précision du Modèle M4 (Réseau de Neurones) : {precision * 100:.2f}%")
    return modele

# Point d'entrée principal
if __name__ == "__main__":
    # Chemins vers les fichiers de données
    fichier_entrainement = "/home/etudiants/taibi6/Bureau/ia/tp2/Cardiovasculaire/Cardiovascular Disease Prediction - For model creation.csv"
    fichier_test = "/home/etudiants/taibi6/Bureau/ia/tp2/Cardiovasculaire/Cardiovascular Disease Prediction - For prediction.csv"

    # Charger les données
    X_entrainement, y_entrainement, X_test, y_test = charger_donnees_cardio(fichier_entrainement, fichier_test)

    # Normaliser les données
    normaliseur = StandardScaler()
    X_entrainement = normaliseur.fit_transform(X_entrainement)
    X_test = normaliseur.transform(X_test)

    # Entraîner et évaluer le Modèle M3
    print("=== Modèle M3 : Bayes Naïf ===")
    modele_bayes_naif(X_entrainement, y_entrainement, X_test, y_test)

    # Entraîner et évaluer le Modèle M4
    print("\n=== Modèle M4 : Réseau de Neurones ===")
    modele_reseau_neurones(X_entrainement, y_entrainement, X_test, y_test)
