#include "image.hpp"
#include <cstring>
#include <iostream>

#define STB_IMAGE_IMPLEMENTATION
#include "stb/stb_image.h"
#define STB_IMAGE_WRITE_IMPLEMENTATION
#include "stb/stb_image_write.h"

Image::Image() : _data( nullptr ), _width( 0 ), _height( 0 ) { std::cout << "[IMAGE] Constructeur - _data: " << static_cast<void *>( _data ) << std::endl; }



bool Image::createFromRawImage( const unsigned char * rawBuffer, const int32_t rawByteSize )
{
    int channels;
    std::cout << "[IMAGE] Création depuis raw data - Taille: " << rawByteSize << " octets" << std::endl;
    _data = stbi_load_from_memory( rawBuffer, rawByteSize, &_width, &_height, &channels, NUM_CHANNELS );
    std::cout << "[IMAGE] Données converties - _data: " << static_cast<void *>( _data ) << std::endl;
    return _data != nullptr;
}

bool Image::load( const std::string & filename )
{
    int channels;
    std::cout << "[IMAGE] Chargement de: " << filename << std::endl;
    _data = stbi_load( filename.c_str(), &_width, &_height, &channels, NUM_CHANNELS );
    std::cout << "[IMAGE] Données chargées - _data: " << static_cast<void *>( _data ) << std::endl;

    return _data != nullptr;



}
Image::Image( const Image & other ) : _data( nullptr ), _width( 0 ), _height( 0 )
{
    if ( other._data )
    {
        createEmpty( other._width, other._height );
        memcpy( _data, other._data, byteSize() );
    }
}
Image & Image::operator=( const Image & other )
{
    if ( this != &other )
    {
        free( _data );
        _data = nullptr;
        if ( other._data )
        {
            createEmpty( other._width, other._height );
            memcpy( _data, other._data, byteSize() );
        }
    }
    return *this;
}

void Image::createEmpty( const int32_t width, const int32_t height )
{
    std::cout << "[IMAGE] createEmpty - Allocation de " << width * height * NUM_CHANNELS << " octets" << std::endl;

    _data = static_cast<unsigned char *>( malloc( width * height * NUM_CHANNELS ) );

    std::cout << "[IMAGE] createEmpty - _data alloué: " << static_cast<void *>( _data ) << std::endl;

    _width  = width;
    _height = height;
}
Image::~Image()
{
    std::cout << "[IMAGE] Destructeur - Libération de _data: " << static_cast<void *>( _data ) << std::endl;
    free( _data );
}

bool Image::save( const std::string & filename ) const { return stbi_write_png( filename.c_str(), _width, _height, NUM_CHANNELS, _data, _width * NUM_CHANNELS ); }


