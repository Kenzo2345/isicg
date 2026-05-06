import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
from tensorflow.keras.utils import to_categorical
import matplotlib.pyplot as plt

# Charger les données KDD
def charger_donnees_kdd(fichier_train, fichier_test):
    # Noms des colonnes des fichiers
    noms_colonnes = [f"feature_{i}" for i in range(41)] + ["classe", "difficulte"]
    donnees_train = pd.read_csv(fichier_train, header=None, names=noms_colonnes)
    donnees_test = pd.read_csv(fichier_test, header=None, names=noms_colonnes)

    # Colonnes catégoriques à encoder
    colonnes_categoriques = ["feature_1", "feature_2", "feature_3"]
    encodeur = LabelEncoder()
    for col in colonnes_categoriques:
        donnees_train[col] = encodeur.fit_transform(donnees_train[col])
        donnees_test[col] = encodeur.transform(donnees_test[col])

    # Encoder la colonne "classe"
    toutes_classes = pd.concat([donnees_train["classe"], donnees_test["classe"]])
    encodeur_classe = LabelEncoder()
    encodeur_classe.fit(toutes_classes)

    donnees_train["classe"] = encodeur_classe.transform(donnees_train["classe"])
    donnees_test["classe"] = encodeur_classe.transform(donnees_test["classe"])

    return donnees_train, donnees_test, encodeur_classe

# Visualiser la distribution des classes
def visualiser_classes(donnees, titre):
    donnees["classe"].value_counts().plot(kind="bar", color="skyblue")
    plt.title(titre)
    plt.xlabel("Classes")
    plt.ylabel("Nombre d'échantillons")
    plt.show()

# Modèle supervisé : Réseau de neurones
def modele_supervise(X_train, y_train, X_test, y_test, n_classes):
    modele = Sequential([
        Dense(64, activation='relu', input_dim=X_train.shape[1]),
        Dense(32, activation='relu'),
        Dense(n_classes, activation='softmax')  # Sortie avec autant de neurones que de classes
    ])
    modele.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    modele.fit(X_train, y_train, epochs=50, batch_size=32, validation_data=(X_test, y_test), verbose=1)
    _, precision = modele.evaluate(X_test, y_test, verbose=0)
    print(f"Précision du modèle supervisé : {precision * 100:.2f}%")
    return modele

# Modèle non supervisé : K-Means
def modele_non_supervise(X, etiquettes_reelles, n_classes):
    kmeans = KMeans(n_clusters=n_classes, random_state=42)
    clusters_predits = kmeans.fit_predict(X)
    score_ari = adjusted_rand_score(etiquettes_reelles, clusters_predits)
    print(f"Score ARI du modèle non supervisé : {score_ari:.2f}")

# Point d'entrée principal
if __name__ == "__main__":
    # Chemins des fichiers
    fichier_train = "KDDTrain+.txt"
    fichier_test = "KDDTest+.txt"

    # Charger les données
    donnees_train, donnees_test, encodeur_classe = charger_donnees_kdd(fichier_train, fichier_test)

    # Visualiser la distribution des classes
    print("-------- Distribution des classes dans le fichier d'entraînement --------")
    visualiser_classes(donnees_train, "Distribution des classes (Entraînement)")

    print("----------- Distribution des classes dans le fichier de test -----------")
    visualiser_classes(donnees_test, "Distribution des classes (Test)")

    # Séparer les caractéristiques et les étiquettes
    X_train = donnees_train.drop(columns=["classe", "difficulte"])
    y_train = donnees_train["classe"]
    X_test = donnees_test.drop(columns=["classe", "difficulte"])
    y_test = donnees_test["classe"]

    # Normaliser les données
    normaliseur = StandardScaler()
    X_train = normaliseur.fit_transform(X_train)
    X_test = normaliseur.transform(X_test)

    # Conversion des étiquettes pour le modèle supervisé
    n_classes = len(encodeur_classe.classes_)
    y_train_onehot = to_categorical(y_train, num_classes=n_classes)
    y_test_onehot = to_categorical(y_test, num_classes=n_classes)

    # Modèle supervisé
    print("\n -------------- Modèle Supervisé --------------")
    modele_supervise(X_train, y_train_onehot, X_test, y_test_onehot, n_classes)

    # Modèle non supervisé
    print("\n ------- Modèle Non Supervisé -------")
    modele_non_supervise(np.vstack((X_train, X_test)), np.hstack((y_train, y_test)), n_classes)
