#include <iostream>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <limits>
#include <utility>
#include <vector>
#include <cstring>
#include "utils/image.hpp"
#include "utils/raw_image_loader.hpp"
#include "utils/chronoCPU.hpp"


void debugBuffer(const char* title, const uint8_t* buffer, size_t start, size_t count) {
    std::cout << title << " (premiers " << count << " octets):\n";
    for(size_t i=0; i<count; ++i) {
        printf("%02X ", buffer[start + i]);
    }
    std::cout << "\n";
}

void encode_naif(Image& image_modifiee, const unsigned char* donnees_cachees, int taille_donnees) {
    unsigned char* donnees_image = image_modifiee.data();
    int taille_totale = image_modifiee.byteSize();

    const int taille_sentinelle = 64; // 32 octets debut + 32 octets fin
    int espace_disponible = taille_totale - taille_sentinelle;

    std::cout << "\n[INFO] Espace disponible : " << espace_disponible << " octets\n";
    std::cout << "[INFO] Espace requis : " << (taille_donnees * 8 + taille_sentinelle) << " octets\n";

    if (espace_disponible < taille_donnees * 8) {
        std::cerr << "Erreur : capacite insuffisante\n";
        return;
    }

    std::cout << "[cpu] Insertion sentinelle debut (offset 0 a 31)\n";
    for (int i = 0; i < 32; ++i) {
        donnees_image[i] ^= 0x01;
    }

    int position_courante = 32;
    for (int indice_octet = 0; indice_octet < taille_donnees; ++indice_octet) {
        unsigned char octet = donnees_cachees[indice_octet];
        for (int bit = 7; bit >= 0; --bit) {
            unsigned char bit_actuel = (octet >> bit) & 0x01;
            donnees_image[position_courante] = (donnees_image[position_courante] & 0xFE) | bit_actuel;
            position_courante++;
        }
    }

    std::cout << "[cpu] Insertion sentinelle fin (offset " << position_courante << " a " << position_courante + 31 << ")\n";
    for (int i = position_courante; i < position_courante + 32; ++i) {
        if(i >= taille_totale) {
            std::cerr << "Erreur : debordement a " << i << "\n";
            return;
        }
        donnees_image[i] ^= 0x01;
    }
}

struct PositionSentinelle { int debut; int fin; };

PositionSentinelle trouver_sentinelles(const Image& original, const Image& modifiee) {
    PositionSentinelle position = { -1, -1 };
    const uint8_t* d1 = original.data();
    const uint8_t* d2 = modifiee.data();
    const int taille = original.byteSize();

    for(int i = 0; i < taille; ++i) {
        if((d1[i] & 0x01) != (d2[i] & 0x01)) {
            position.debut = i;
            break;
        }
    }

    for(int i = taille - 1; i >= 0; --i) {
        if((d1[i] & 0x01) != (d2[i] & 0x01)) {
            position.fin = i;
            break;
        }
    }

    return position;
}

void extraire_donnees(const Image& original, const Image& modifiee, 
                      unsigned char*& donnees_recuperees, int& taille_extraite) {
    PositionSentinelle position = trouver_sentinelles(original, modifiee);

    if(position.debut == -1 || position.fin == -1 || (position.fin - position.debut) < 64) {
        std::cerr << "Erreur : sentinelles invalides [" << position.debut << "-" << position.fin << "]\n";
        return;
    }

    const int taille_sentinelle = 32;
    size_t debut_bits = position.debut + taille_sentinelle;
    size_t fin_bits = position.fin - taille_sentinelle;

    if(fin_bits >= modifiee.byteSize() || debut_bits >= fin_bits) {
        std::cerr << "Erreur : position de donnees invalide [" << debut_bits << "-" << fin_bits << "]\n";
        return;
    }

    const size_t total_bits = fin_bits - debut_bits + 1;
    if(total_bits % 8 != 0) {
        std::cerr << "Erreur : " << total_bits << " bits non divisibles par 8\n";
        return;
    }

    taille_extraite = total_bits / 8;
    donnees_recuperees = new unsigned char[taille_extraite]{};

    const uint8_t* donnees = modifiee.data();
    for(size_t i = 0; i < total_bits; ++i) {
        const size_t idx = debut_bits + i;
        const uint8_t bit = donnees[idx] & 0x01;
        donnees_recuperees[i/8] |= (bit << (7 - (i%8)));
    }

    std::cout << "[INFO] Extraction terminee, taille : " << taille_extraite << " octets\n";
}
//----------------------------------------------------------------------------------------------------------
int main(int argc, char* argv[]) {
    /*
    // ====== Code Benckmarks à décommenter ====== //
    if (argc < 2)
    {
        std::cerr << "Usage: " << argv[0] << " -f <image_path> [--benchmark]\n";
        return -1;
    }

    bool benchmark_mode = (argc >= 3 && std::string(argv[2])== "--benckmark");

    if(benchmark_mode)
    {
        std::cout.setstate(std::ios_base::failbit);
    }
    // ===================================== //
    */


    Image image_source;
    if (!image_source.load("./images/boule.png")) {
        std::cerr << "[ERREUR] Impossible de charger l’image source : boule.png\n";
        return -1;
    }
    std::cout << "[INFO] Image originale détectée - Dimensions : " << image_source.width() << "x" << image_source.height() << "\n";

    int taille_cachee = 0;
    unsigned char* donnees_cachees = loadRawImage("./images/agile.png", taille_cachee);
    if (!donnees_cachees) {
        std::cerr << "[ERREUR] Echec de lecture de l’image à dissimuler : agile.png\n";
        return -1;
    }
    std::cout << "[INFO] Chargement des données secrètes : " << taille_cachee << " octets à dissimuler\n";

    Image image_modifiee = image_source;
    std::cout << "[PHASE 1] Démarrage du processus d’injection...\n";

    // Mesure du TEMPS CPU de encode NAIF
    ChronoCPU chrono_cpu;
    chrono_cpu.start();
    encode_naif(image_modifiee, donnees_cachees, taille_cachee);
    chrono_cpu.stop();
    std::cerr << "[TIME-CPU] Temps d'encodage : " << chrono_cpu.elapsedTime() << "\n";
    // -------------------------------------

    if (!image_modifiee.save("./images/stego_agile.png")) {
        std::cerr << "[ERREUR] Sauvegarde de l’image porteuse modifiée échouée\n";
        delete[] donnees_cachees;
        return -1;
    }
    std::cout << "[INFO] Fichier généré : images/stego_agile.png\n";

    Image image_chargee;
    if (!image_chargee.load("./images/stego_agile.png")) {
        std::cerr << "[ERREUR] Lecture de l’image modifiée impossible\n";
        delete[] donnees_cachees;
        return -1;
    }

    std::cout << "[PHASE 2] Lancement de l’extraction...\n";
    unsigned char* donnees_extraites = nullptr;
    int taille_extraite = 0;
    
    // Mesure du TEMPS CPU d'extraire_donnees
    chrono_cpu.start();
    extraire_donnees(image_source, image_chargee, donnees_extraites, taille_extraite);
    chrono_cpu.stop();
    std::cerr << "[TIME-CPU] Temps d'extraction des données : " << chrono_cpu.elapsedTime() << "\n";
    // -------------------------------------

    if (donnees_extraites && taille_extraite > 0) {
        Image image_cachee;
        if (image_cachee.createFromRawImage(donnees_extraites, taille_extraite)) {
            image_cachee.save("./images/extracted_hidden.png");
            std::cout << "[INFO] Image extraite enregistrée : extracted_hidden.png\n";

            if (taille_extraite == taille_cachee) {
                std::cout << "[SUCCÈS] Les données extraites sont conformes à l’original (taille = " << taille_extraite << " octets)\n";
            }
        }
        delete[] donnees_extraites;
    }

    delete[] donnees_cachees;
    return 0;
}