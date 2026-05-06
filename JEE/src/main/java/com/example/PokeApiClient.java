package com.example;

import org.eclipse.microprofile.rest.client.inject.RegisterRestClient;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.json.JsonObject;

/**
 * Interface REST pour appeler l’API PokeAPI (https://pokeapi.co/api/v2).
 * On utilise MicroProfile RestClient.
 */
@RegisterRestClient(configKey = "pokeapi") // "pokeapi" fait le lien avec l’URL dans application.properties
@Path("/pokemon")                          // Chemin de base pour l’API PokeAPI
public interface PokeApiClient {

    /**
     * Appelle l’URL : https://pokeapi.co/api/v2/pokemon/{name}
     * Retourne la réponse JSON sous forme de JsonObject.
     */
    @GET
    @Path("/{name}")
    JsonObject getPokemon(@PathParam("name") String name);
}
