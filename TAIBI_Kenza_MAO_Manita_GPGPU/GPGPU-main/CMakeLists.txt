
cmake_minimum_required(VERSION 3.18)
project(ProjetSteganographieBase LANGUAGES CXX CUDA)

# Détection automatique de l'architecture GPU
execute_process(
  COMMAND nvidia-smi --query-gpu=compute_cap --format=csv,noheader
  OUTPUT_VARIABLE CUDA_ARCH
  OUTPUT_STRIP_TRAILING_WHITESPACE
)
string(REGEX REPLACE "\\." "" CUDA_ARCH "${CUDA_ARCH}")
set(CMAKE_CUDA_ARCHITECTURES ${CUDA_ARCH})

# Standard C++
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# === EXE CPU ===
add_executable(stegano_cpu
    main.cpp
    utils/image.cpp
    utils/image.hpp
    utils/raw_image_loader.cpp
    utils/raw_image_loader.hpp
    utils/stb/stb_image.h
    utils/stb/stb_image_write.h
    utils/steganography.hpp
    utils/steganography.cu 
    utils/chronoCPU.cpp 
    utils/chronoCPU.hpp
)

# === EXE GPU ===
add_executable(stegano_gpu
    main.cu
    utils/image.cpp
    utils/image.hpp
    utils/raw_image_loader.cpp
    utils/raw_image_loader.hpp
    utils/stb/stb_image.h
    utils/stb/stb_image_write.h
    utils/steganography.hpp
    utils/steganography.cu 
    utils/commonCUDA.hpp
    utils/chronoGPU.cu
    utils/chronoGPU.hpp
)

# Include et link CUDA
target_include_directories(stegano_cpu PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/utils)
target_include_directories(stegano_gpu PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/utils)

target_link_libraries(stegano_gpu PRIVATE cudart)
target_compile_options(stegano_gpu PRIVATE
    $<$<COMPILE_LANGUAGE:CUDA>:--expt-relaxed-constexpr>
    $<$<COMPILE_LANGUAGE:CUDA>:-Xcompiler=-Wno-deprecated-declarations>
)

# === Copie des images pour les deux exécutables ===
set(IMAGE_SOURCE "${CMAKE_SOURCE_DIR}/images")
set(IMAGE_DEST "${CMAKE_BINARY_DIR}/images")

add_custom_command(TARGET stegano_cpu PRE_BUILD
    COMMAND ${CMAKE_COMMAND} -E make_directory ${IMAGE_DEST}
    COMMAND ${CMAKE_COMMAND} -E copy_directory ${IMAGE_SOURCE} ${IMAGE_DEST}
    COMMENT "Copie des images pour la version CPU..."
)

add_custom_command(TARGET stegano_gpu PRE_BUILD
    COMMAND ${CMAKE_COMMAND} -E make_directory ${IMAGE_DEST}
    COMMAND ${CMAKE_COMMAND} -E copy_directory ${IMAGE_SOURCE} ${IMAGE_DEST}
    COMMENT "Copie des images pour la version GPU..."
)
