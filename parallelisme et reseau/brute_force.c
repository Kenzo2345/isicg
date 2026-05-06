#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#include <mpi.h>
#include "md5.h"

#define NBR_ITER 5
#define MULTI 40000000
#define TAILLE_HASH 33
#define FICHIER_MDP "high_frequency_passwords_list.txt"

void chaine_md5(const char *mdp, int valeur_i, unsigned char *resultat) {
    unsigned char hash_actuel[MD5_HASHBYTES];
    calcul_md5((unsigned char *)mdp, strlen(mdp), hash_actuel);

    for (int i = 1; i < valeur_i / MULTI; i++) {  
        calcul_md5(hash_actuel, MD5_HASHBYTES, hash_actuel);
    }

    memcpy(resultat, hash_actuel, MD5_HASHBYTES);
}

int trouver_i(const char *mdp, const char *fichier, int rang, int *valeur_i_trouvee) {
    FILE *f = fopen(fichier, "r");
    if (!f) {
        perror("Erreur ouverture fichier");
        return -1;
    }

    char hash_stocke[TAILLE_HASH];
    unsigned char hash_calcule[MD5_HASHBYTES];
    char hash_calcule_hex[TAILLE_HASH];
    int trouve = 0;

    #pragma omp parallel for private(hash_stocke, hash_calcule, hash_calcule_hex) shared(trouve)
    for (int i = 1; i <= NBR_ITER; i++) {
        if (trouve) continue; 
        chaine_md5(mdp, i * MULTI, hash_calcule);
        for (int j = 0; j < MD5_HASHBYTES; j++) {
            sprintf(&hash_calcule_hex[j * 2], "%02x", hash_calcule[j]);
        }

        printf("[DEBUG] Mdp : %s, i : %d, Hash calcule : %s\n", mdp, i, hash_calcule_hex);

        FILE *local_f = fopen(fichier, "r");
        if (!local_f) continue;

        while (fgets(hash_stocke, TAILLE_HASH, local_f)) {
            hash_stocke[strcspn(hash_stocke, "\n")] = '\0';

            if (strcmp(hash_calcule_hex, hash_stocke) == 0) {
                #pragma omp critical
                {
                    trouve = 1;
                    *valeur_i_trouvee = i;
                    printf("[Rang %d] Valeur i trouve : %d pour le mdp %s\n", rang, i, mdp);
                }
                break;
            }
        }
        fclose(local_f);
    }

    fclose(f);
    return trouve;
}

int trouver_admin_mdp(const char *fichier, int valeur_i, const char *fichier_mdp, int rang) {
    FILE *f = fopen(fichier, "r");
    if (!f) {
        perror("Erreur ouverture fichier systeme");
        return -1;
    }

    char admin_hash[TAILLE_HASH];
    fgets(admin_hash, TAILLE_HASH, f);
    admin_hash[strcspn(admin_hash, "\n")] = '\0';

    FILE *f_mdp = fopen(fichier_mdp, "r");
    if (!f_mdp) {
        perror("Erreur ouverture fichier mdp");
        fclose(f);
        return -1;
    }

    char mdp[256];
    unsigned char hash_calcule[MD5_HASHBYTES];
    char hash_calcule_hex[TAILLE_HASH];

    while (fgets(mdp, sizeof(mdp), f_mdp)) {
        mdp[strcspn(mdp, "\n")] = '\0';
        chaine_md5(mdp, valeur_i * MULTI, hash_calcule);

        for (int j = 0; j < MD5_HASHBYTES; j++) {
            sprintf(&hash_calcule_hex[j * 2], "%02x", hash_calcule[j]);
        }

        if (strcmp(hash_calcule_hex, admin_hash) == 0) {
            printf("[Rang %d] mdp administrateur trouve : %s\n", rang, mdp);
            fclose(f);
            fclose(f_mdp);
            return 1;
        }
    }

    fclose(f);
    fclose(f_mdp);
    return 0;
}

void traiter_fichier(const char *fichier, int rang, int taille) {
    FILE *fichier_mdp = fopen(FICHIER_MDP, "r");
    if (!fichier_mdp) {
        perror("Erreur ouverture fichier mdp");
        return;
    }

    char mdp[256];
    int valeur_i = 0;

    double debut_phase1 = MPI_Wtime();

    for (int k = 0; k < 3; k++) {
        if (fgets(mdp, sizeof(mdp), fichier_mdp)) {
            mdp[strcspn(mdp, "\n")] = '\0';
            if (trouver_i(mdp, fichier, rang, &valeur_i)) {
                break;
            }
        }
    }

    double fin_phase1 = MPI_Wtime();
    if (rang == 0) {
        printf("Temps pour trouver i : %f secondes\n", fin_phase1 - debut_phase1);
    }

    rewind(fichier_mdp);

    double debut_phase2 = MPI_Wtime();

    
    if (valeur_i > 0) {
        trouver_admin_mdp(fichier, valeur_i, FICHIER_MDP, rang);
    } else {
        printf("[Rang %d] Aucune valeur i trouve pour le fichier %s\n", rang, fichier);
    }

    double fin_phase2 = MPI_Wtime();
    if (rang == 0) {
        printf("Temps pour trouver mdp admin : %f secondes\n", fin_phase2 - debut_phase2);
    }

    fclose(fichier_mdp);
}

int main(int argc, char *argv[]) {
    MPI_Init(&argc, &argv);

    int rang, taille;
    MPI_Comm_rank(MPI_COMM_WORLD, &rang);
    MPI_Comm_size(MPI_COMM_WORLD, &taille);

    double debut = MPI_Wtime();

    if (argc < 2) {
        if (rang == 0) {
            fprintf(stderr, "Utilisation : %s <fichier1> <fichier2> ...\n", argv[0]);
        }
        MPI_Finalize();
        return 1;
    }

    for (int i = 1; i < argc; i++) {
        if ((i - 1) % taille == rang) {
            printf("[Rang %d] Traitement fichier : %s\n", rang, argv[i]);
            traiter_fichier(argv[i], rang, taille);
        }
    }

    double fin = MPI_Wtime();
    if (rang == 0) {
        printf("Temps total : %f secondes\n", fin - debut);
    }

    MPI_Finalize();
    return 0;
}