package com.example;

import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import org.eclipse.microprofile.rest.client.inject.RestClient;
import jakarta.json.JsonObject;

/**
 * Service dédié aux appels vers PokeAPI
 */
@ApplicationScoped
public class PokeApiService {

    @Inject
    @RestClient
    PokeApiClient pokeApiClient;

    /**
     * Méthode qui récupère les infos d'un Pokémon
     * en appelant la méthode de PokeApiClient.
     */
    public JsonObject fetchPokemonByName(String name) {
        return pokeApiClient.getPokemon(name);
    }
}
