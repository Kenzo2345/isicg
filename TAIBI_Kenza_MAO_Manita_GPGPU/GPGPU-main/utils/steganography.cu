#include "steganography.hpp"

std::vector<uint8_t> byteArrayToBitArray( const unsigned char * data, int byteSize )
{
    std::vector<uint8_t> bits;
    bits.reserve(byteSize * 8);
    for (int i = 0; i < byteSize; ++i) {
        unsigned char byte = data[i];
        for (int j = 7; j >= 0; --j) {
            bits.push_back((byte >> j) & 0x01);
        }
    }
    return bits;
}

//de bits à octets
std::vector<unsigned char> bitArrayToByteArray( const std::vector<uint8_t> & bits )
{
    std::vector<unsigned char> bytes;
    for (size_t i = 0; i < bits.size(); i += 8) {
        unsigned char byte = 0;
        for (int j = 0; j < 8 && (i + j) < bits.size(); ++j) {
            byte = (byte << 1) | (bits[i + j] ? 1 : 0);
        }
        bytes.push_back(byte);
    }
    return bytes;
}

__global__ void encodeLSBKernel(unsigned char* carrierData, const uint8_t* secretBits, int totalBits)
{
    int idx = blockIdx.x * blockDim.x + threadIdx.x;
    if (idx < totalBits) {
        int pos = idx + 1;
        carrierData[pos] = (carrierData[pos] & 0xFE) | (secretBits[idx] ? 0x01 : 0x00);
    }
}

/*
Réduit les atomic globaux (meilleure scalabilité).

Utilise __shared__ pour réduire la contention mémoire.
*/
__global__ void findSentinelsKernel(const unsigned char* orig, const unsigned char* mod, int size, int* globalStart, int* globalEnd)
{
    __shared__ int localMin;
    __shared__ int localMax;

    int idx = blockIdx.x * blockDim.x + threadIdx.x;
    int tid = threadIdx.x;

    if (tid == 0) {
        localMin = size;
        localMax = -1;
    }
    __syncthreads();

    if (idx < size) {
        if ((orig[idx] & 0x01) != (mod[idx] & 0x01)) {
            atomicMin(&localMin, idx);
            atomicMax(&localMax, idx);
        }
    }

    __syncthreads();

    if (tid == 0) {
        atomicMin(globalStart, localMin);
        atomicMax(globalEnd, localMax);
    }
}


__global__ void extractBitsKernel(const unsigned char* mod, uint8_t* outBits, int start, int end)
{
    int idx = blockIdx.x * blockDim.x + threadIdx.x;
    int realIdx = start + 1 + idx;
    if (realIdx < end) {
        outBits[idx] = mod[realIdx] & 0x01;
    }
}

void encodeLSB_CUDA(Image& carrier, const unsigned char* secretData, int secretSize)
{
    std::vector<uint8_t> secretBits = byteArrayToBitArray(secretData, secretSize);
    int totalBits = secretBits.size();
    unsigned char* carrierData = carrier.data();

    if (totalBits + 2 > carrier.byteSize()) {
        std::cerr << "Erreur : L'image porteuse est trop petite.";
        return;
    }

    carrierData[0] ^= 0x01;

    unsigned char* d_carrier;
    uint8_t* d_secretBits;

    HANDLE_ERROR(cudaMalloc(&d_carrier, carrier.byteSize()));
    HANDLE_ERROR(cudaMalloc(&d_secretBits, totalBits * sizeof(uint8_t)));

    HANDLE_ERROR(cudaMemcpy(d_carrier, carrierData, carrier.byteSize(), cudaMemcpyHostToDevice));
    HANDLE_ERROR(cudaMemcpy(d_secretBits, secretBits.data(), totalBits * sizeof(uint8_t), cudaMemcpyHostToDevice));

    int threadsPerBlock = 256;
    int blocks = (totalBits + threadsPerBlock - 1) / threadsPerBlock;

    encodeLSBKernel<<<blocks, threadsPerBlock>>>(d_carrier, d_secretBits, totalBits);

    HANDLE_ERROR(cudaMemcpy(carrierData, d_carrier, carrier.byteSize(), cudaMemcpyDeviceToHost));
    carrierData[totalBits + 1] ^= 0x01;

    HANDLE_ERROR(cudaFree(d_carrier));
    HANDLE_ERROR(cudaFree(d_secretBits));
}

//void encodeLSB( Image & carrier, const unsigned char * secretData, int secretSize );

PositionSentinelle findSentinels_CUDA(const Image& original, const Image& modified)
{
    const unsigned char* origData = original.data();
    const unsigned char* modData  = modified.data();
    int size = original.byteSize();

    unsigned char* d_orig;
    unsigned char* d_mod;
    int* d_start;
    int* d_end;

    int h_start = size;
    int h_end = -1;

    HANDLE_ERROR(cudaMalloc(&d_orig, size));
    HANDLE_ERROR(cudaMalloc(&d_mod, size));
    HANDLE_ERROR(cudaMalloc(&d_start, sizeof(int)));
    HANDLE_ERROR(cudaMalloc(&d_end, sizeof(int)));

    HANDLE_ERROR(cudaMemcpy(d_orig, origData, size, cudaMemcpyHostToDevice));
    HANDLE_ERROR(cudaMemcpy(d_mod, modData, size, cudaMemcpyHostToDevice));
    HANDLE_ERROR(cudaMemcpy(d_start, &h_start, sizeof(int), cudaMemcpyHostToDevice));
    HANDLE_ERROR(cudaMemcpy(d_end, &h_end, sizeof(int), cudaMemcpyHostToDevice));

    int threadsPerBlock = 256;
    int blocks = (size + threadsPerBlock - 1) / threadsPerBlock;

    findSentinelsKernel<<<blocks, threadsPerBlock>>>(d_orig, d_mod, size, d_start, d_end);

    HANDLE_ERROR(cudaMemcpy(&h_start, d_start, sizeof(int), cudaMemcpyDeviceToHost));
    HANDLE_ERROR(cudaMemcpy(&h_end, d_end, sizeof(int), cudaMemcpyDeviceToHost));

    HANDLE_ERROR(cudaFree(d_orig));
    HANDLE_ERROR(cudaFree(d_mod));
    HANDLE_ERROR(cudaFree(d_start));
    HANDLE_ERROR(cudaFree(d_end));

    return (h_start <= h_end) ? PositionSentinelle{ h_start, h_end } : PositionSentinelle{ -1, -1 };
}

std::vector<uint8_t> extractBits_CUDA(const Image& modified, int start, int end)
{
    int nBits = end - start - 1;
    std::vector<uint8_t> bits(nBits);
    if (nBits <= 0) return bits;

    unsigned char* d_mod;
    uint8_t* d_bits;

    HANDLE_ERROR(cudaMalloc(&d_mod, modified.byteSize()));
    HANDLE_ERROR(cudaMalloc(&d_bits, nBits * sizeof(uint8_t)));
    HANDLE_ERROR(cudaMemcpy(d_mod, modified.data(), modified.byteSize(), cudaMemcpyHostToDevice));

    int threadsPerBlock = 256;
    int blocks = (nBits + threadsPerBlock - 1) / threadsPerBlock;

    extractBitsKernel<<<blocks, threadsPerBlock>>>(d_mod, d_bits, start, end);

    HANDLE_ERROR(cudaMemcpy(bits.data(), d_bits, nBits * sizeof(uint8_t), cudaMemcpyDeviceToHost));
    HANDLE_ERROR(cudaFree(d_mod));
    HANDLE_ERROR(cudaFree(d_bits));
    return bits;
}