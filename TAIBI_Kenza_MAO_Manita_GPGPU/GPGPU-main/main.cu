#include <iostream>
#include <vector>
#include <cuda_runtime.h>
#include "utils/steganography.hpp"
#include "utils/image.hpp"
#include "utils/raw_image_loader.hpp"
#include "utils/chronoGPU.hpp"


// // Compilation & exécution

// cmake -B build
// cmake --build build
//  nvcc -o Projet main.cu student.cu ./utils/image.cpp ./utils/raw_image_loader.cu steganography.hpp ./utils/ppm.cpp
// ./Projet -f images/agile_stego.png

//----------------------------------------------------------------------------------------------------------
int main(int argc, char* argv[]) {
    /*
     // ====== ode Benckmarks à décommentere ====== //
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

    Image carrier;
    if (!carrier.load("./images/oizo.png")) {
        std::cerr << "[ERREUR GPU] Impossible de charger oizo.png\n";
        return -1;
    }
    std::cout << "[GPU] Image porteuse détectée : " << carrier.width() << "x" << carrier.height() << "\n";

    int hidden_size = 0;
    unsigned char* hidden_data = loadRawImage("./images/malice.png", hidden_size);
    if (!hidden_data) {
        std::cerr << "[ERREUR GPU] Fichier malice.png introuvable ou corrompu\n";
        return -1;
    }
    std::cout << "[GPU] Données à dissimuler : " << hidden_size << " octets\n";

    // Mesure du TEMPS GPU de encodeLSB_CUDA
    ChronoGPU chrono_gpu;
    Image stego = carrier;
    std::cout << "[GPU] Encodage des bits via CUDA...\n";
    chrono_gpu.start();
    encodeLSB_CUDA(stego, hidden_data, hidden_size);
    chrono_gpu.stop();
    std::cerr << "[TIME-GPU] Temps d'encodage (LSB_CUDA) : "<<chrono_gpu.elapsedTime()<<"\n";
    // ----------------------------------------


    std::cout << "[GPU DEBUG] Vérification rapide (LSB offset 33-37)\n";
    for (int i = 33; i < 38; ++i) {
        printf("[DEBUG] Byte[%d] = %02X → %02X\n", i, carrier.data()[i], stego.data()[i]);
    }

    if (!stego.save("./images/stego_agile.png")) {
        std::cerr << "[ERREUR GPU] Sauvegarde échouée pour stego_agile.png\n";
        delete[] hidden_data;
        return -1;
    }

    std::cout << "[GPU] Encodage terminé. Image sauvegardée\n";

    Image loaded_stego;
    if (!loaded_stego.load("./images/stego_agile.png")) {
        std::cerr << "[ERREUR GPU] Chargement de l’image stego échoué\n";
        delete[] hidden_data;
        return -1;
    }

    std::cout << "[GPU] Extraction des données cachées...\n";
    // Mesure du TEMPS GPU de trouver sentinelles
    chrono_gpu.start();
    PositionSentinelle pos = findSentinels_CUDA(carrier, loaded_stego);
   

    if (pos.debut == -1 || pos.fin == -1) {
        std::cerr << "[ERREUR GPU] Marqueurs non détectés dans l’image modifiée\n";
        delete[] hidden_data;
        return -1;
    }

    std::vector<uint8_t> extracted_bits = extractBits_CUDA(loaded_stego, pos.debut, pos.fin);
    chrono_gpu.stop();
    std::cerr << "[TIME-GPU] Temps d'extraction des données : "<<chrono_gpu.elapsedTime()<<"\n";
    // ----------------------------------------

    std::vector<unsigned char> extracted_data = bitArrayToByteArray(extracted_bits);

    if (!extracted_data.empty()) {
        Image hidden_image;
        if (hidden_image.createFromRawImage(extracted_data.data(), extracted_data.size())) {
            hidden_image.save("./images/extracted_hidden.png");
            std::cout << "[GPU] Image reconstruite avec succès !\n";

            if (extracted_data.size() == (size_t)hidden_size) {
                std::cout << "[GPU] Validation OK : taille identique à l’original\n";
            } else {
                std::cerr << "[GPU] ATTENTION : taille différente (" << extracted_data.size() << " vs " << hidden_size << ")\n";
            }
        }
    }

    delete[] hidden_data;
    return 0;
}