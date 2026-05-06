
#ifndef STEGANOGRAPHY_HPP__
#define STEGANOGRAPHY_HPP__

#include <vector>
#include <iostream>
#include "image.hpp"
#include "commonCUDA.hpp"

//stocker les positions des sentinelles
struct PositionSentinelle
{
    int debut;
    int fin;
};

//de octets a bits 
std::vector<uint8_t> byteArrayToBitArray( const unsigned char * data, int byteSize );

//de bits à octets
std::vector<unsigned char> bitArrayToByteArray( const std::vector<uint8_t> & bits );

__global__ void encodeLSBKernel(unsigned char* carrierData, const uint8_t* secretBits, int totalBits);

__global__ void findSentinelsKernel(const unsigned char* orig, const unsigned char* mod, int size, int* start, int* end);

__global__ void extractBitsKernel(const unsigned char* mod, uint8_t* outBits, int start, int end);

void encodeLSB_CUDA(Image& carrier, const unsigned char* secretData, int secretSize);

void encodeLSB( Image & carrier, const unsigned char * secretData, int secretSize );

PositionSentinelle findSentinels_CUDA(const Image& original, const Image& modified);

std::vector<uint8_t> extractBits_CUDA(const Image& modified, int start, int end);

// ?
PositionSentinelle findSentinels( const Image & original, const Image & modified );

// ?
//bits cache
std::vector<bool> extractBits( const Image & original, const Image & modified, int start, int end );


#endif // __STEGANOGRAPHY_HPP__

