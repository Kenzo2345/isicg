package com.example;

import jakarta.inject.Inject;
import jakarta.ws.rs.*;
import jakarta.ws.rs.core.MediaType;
import java.util.List;

/**
 * Ressource REST pour gérer les Pokémon
 */
@Path("/api/pokemons")
@Produces(MediaType.APPLICATION_JSON)
@Consumes(MediaType.APPLICATION_JSON)
public class PokemonRessource {

    @Inject
    PokemonService pokemonService;

    // ---------------------------
    // 1) Lister tous les Pokémon
    // ---------------------------
    @GET
    public List<Pokemon> listAll(@QueryParam("type") String type) {
        // Si un paramètre "type" est fourni, on filtre
        if (type != null && !type.isEmpty()) {
            return pokemonService.findByType(type);
        }
        // Sinon, on retourne la liste complète
        return pokemonService.listAll();
    }

    // ---------------------------
    // 2) Chercher un Pokémon par ID
    // ---------------------------
    @GET
    @Path("/{id}")
    public Pokemon findById(@PathParam("id") Long id) {
        return pokemonService.findById(id);
    }

    // ---------------------------
    // 3) Créer un Pokémon "manuel"
    // ---------------------------
    @POST
    public Pokemon createPokemon(Pokemon pInput) {
        return pokemonService.createPokemon(
                pInput.getNom(),
                pInput.getDescription(),
                pInput.getMiseAPrix(),
                pInput.getApiSource()
        );
    }

    // ---------------------------
    // 4) Supprimer un Pokémon
    // ---------------------------
    @DELETE
    @Path("/{id}")
    public boolean deletePokemon(@PathParam("id") Long id) {
        return pokemonService.deletePokemon(id);
    }

    // ---------------------------
    // 5) Mettre à jour la description
    // ---------------------------
    @PUT
    @Path("/{id}/description")
    public Pokemon updateDescription(@PathParam("id") Long id, String newDescription) {
        return pokemonService.updatePokemonDescription(id, newDescription);
    }

    // ---------------------------
    // 6) Entraîner un Pokémon (augmentation valeur)
    // ---------------------------
    @PUT
    @Path("/{id}/train/{percent}")
    public Pokemon trainPokemon(@PathParam("id") Long id, @PathParam("percent") double percent) {
        return pokemonService.trainPokemon(id, percent);
    }

    // ---------------------------
    // 7) Créer un Pokémon depuis PokeAPI
    // ---------------------------
    @POST
    @Path("/externe/{name}")
    public Pokemon createFromPokeapi(@PathParam("name") String name) {
        return pokemonService.createPokemonFromPokeapi(name);
    }

    // ---------------------------
    // 8) Récupérer un Pokémon aléatoire (entre 1 et 718)
    // ---------------------------
    @GET
    @Path("/random")
    public Pokemon getRandomPokemon() {
        return pokemonService.findRandomPokemon();
    }

    // ---------------------------
    // 9) Récupérer le top 5 des Pokémon les plus chers
    // ---------------------------
    @GET
    @Path("/top5")
    public List<Pokemon> getTop5() {
        return pokemonService.findTop5MostValuable();
    }
}
