package com.example;

import jakarta.inject.Inject;
import jakarta.ws.rs.*;
import jakarta.ws.rs.core.MediaType;
import java.util.List;

/**
 * Ressource REST pour gérer les Enchères
 */
@Path("/api/encheres")
@Produces(MediaType.APPLICATION_JSON)
@Consumes(MediaType.APPLICATION_JSON)
public class EnchereRessource {

    @Inject
    EnchereService enchereService;

    @GET
    public List<Enchere> listAll() {
        return enchereService.listAll();
    }

    @GET
    @Path("/{id}")
    public Enchere findById(@PathParam("id") Long id) {
        return enchereService.findById(id);
    }

    // Pour créer une enchère : JSON du style {"montant": 500, "pokemonId": 3, "utilisateurId": 10}
    public static class EnchereRequest {
        public double montant;
        public Long pokemonId;
        public Long utilisateurId;
    }

    @POST
    public Enchere createEnchere(EnchereRequest request) {
        return enchereService.createEnchere(request.montant, request.pokemonId, request.utilisateurId);
    }

    @DELETE
    @Path("/{id}")
    public boolean deleteEnchere(@PathParam("id") Long id) {
        return enchereService.deleteEnchere(id);
    }

    @PUT
    @Path("/{id}/finaliser")
    public void finaliser(@PathParam("id") Long id) {
        enchereService.finaliserEnchere(id);
    }
}
