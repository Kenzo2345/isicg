package com.example;

import jakarta.inject.Inject;
import jakarta.ws.rs.*;
import jakarta.ws.rs.core.MediaType;
import java.util.List;

/**
 * Ressource REST pour gérer les Utilisateurs
 */
@Path("/api/utilisateurs")
@Produces(MediaType.APPLICATION_JSON)
@Consumes(MediaType.APPLICATION_JSON)
public class UtilisateurRessource {

    @Inject
    UtilisateurService utilisateurService;

    @GET
    public List<Utilisateur> listAll() {
        return utilisateurService.listAll();
    }

    @GET
    @Path("/{id}")
    public Utilisateur findById(@PathParam("id") Long id) {
        return utilisateurService.findById(id);
    }

    @POST
    public Utilisateur createUtilisateur(Utilisateur userInput) {
        return utilisateurService.createUtilisateur(
                userInput.getNom(),
                userInput.getMotDePasse()
        );
    }

    @DELETE
    @Path("/{id}")
    public boolean deleteUtilisateur(@PathParam("id") Long id) {
        return utilisateurService.deleteUtilisateur(id);
    }

    @PUT
    @Path("/{id}/limcoins/{newAmount}")
    public Utilisateur updateLimcoins(@PathParam("id") Long userId, @PathParam("newAmount") double newAmount) {
        return utilisateurService.updateLimcoins(userId, newAmount);
    }

    // ---------------------------
    // 1) Top 5 utilisateurs les plus riches
    // ---------------------------
    @GET
    @Path("/top5")
    public List<Utilisateur> getTop5() {
        return utilisateurService.findTop5Richest();
    }
}
